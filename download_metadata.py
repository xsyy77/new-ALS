import re
import xml.etree.ElementTree as ET

import pandas as pd
from tqdm import tqdm

from config import (
    DATA_DIR,
    PMID_FILE,
)

from ncbi_client import ncbi_get


# ============================================================
# Output directory
# ============================================================

METADATA_DIR = DATA_DIR / "02_metadata"

METADATA_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

RAW_METADATA_FILE = (
    METADATA_DIR / "metadata_raw.csv"
)


# ============================================================
# Read PMID list
# ============================================================

with open(
    PMID_FILE,
    "r",
    encoding="utf-8",
) as f:

    pmids = [
        line.strip()
        for line in f
        if line.strip()
    ]


print("=" * 70)
print("PUBMED METADATA DOWNLOAD")
print("=" * 70)

print(
    f"Total PMIDs: {len(pmids)}"
)

print()


# ============================================================
# Helper: split list into batches
# ============================================================

def chunks(items, size):

    for i in range(
        0,
        len(items),
        size,
    ):

        yield items[
            i:i + size
        ]


# ============================================================
# Helper: safely extract XML text
# ============================================================

def get_text(node):

    if node is None:
        return ""

    return "".join(
        node.itertext()
    ).strip()


# ============================================================
# Helper: extract publication year
# ============================================================

def extract_year(article):

    # --------------------------------------------------------
    # 1. ArticleDate
    # --------------------------------------------------------

    year_node = article.find(
        ".//ArticleDate/Year"
    )

    if (
        year_node is not None
        and year_node.text
    ):
        return year_node.text.strip()


    # --------------------------------------------------------
    # 2. Journal PubDate Year
    # --------------------------------------------------------

    year_node = article.find(
        ".//JournalIssue/PubDate/Year"
    )

    if (
        year_node is not None
        and year_node.text
    ):
        return year_node.text.strip()


    # --------------------------------------------------------
    # 3. PubMedPubDate
    # Prefer publication status
    # --------------------------------------------------------

    for pubdate in article.findall(
        ".//PubMedPubDate"
    ):

        status = pubdate.attrib.get(
            "PubStatus",
            "",
        )

        if status in [
            "pubmed",
            "epublish",
            "ppublish",
        ]:

            year_node = pubdate.find(
                "Year"
            )

            if (
                year_node is not None
                and year_node.text
            ):
                return year_node.text.strip()


    # --------------------------------------------------------
    # 4. MedlineDate
    #
    # Example:
    # 2004 Jan-Feb
    # --------------------------------------------------------

    medline_node = article.find(
        ".//JournalIssue/PubDate/MedlineDate"
    )

    if (
        medline_node is not None
        and medline_node.text
    ):

        match = re.search(
            r"\b(19|20)\d{2}\b",
            medline_node.text,
        )

        if match:
            return match.group(0)


    return ""


# ============================================================
# Helper: extract abstract
# ============================================================

def extract_abstract(article):

    abstract_nodes = article.findall(
        ".//Article/Abstract/AbstractText"
    )

    parts = []

    for node in abstract_nodes:

        text = get_text(node)

        if not text:
            continue

        label = node.attrib.get(
            "Label",
            "",
        ).strip()

        if label:

            parts.append(
                f"{label}: {text}"
            )

        else:

            parts.append(text)

    return " ".join(parts).strip()


# ============================================================
# Helper: extract DOI and PMCID
# ============================================================

def extract_article_ids(article):

    doi = ""
    pmcid = ""

    for node in article.findall(
        ".//PubmedData/ArticleIdList/ArticleId"
    ):

        id_type = node.attrib.get(
            "IdType",
            "",
        ).lower()

        value = (
            node.text.strip()
            if node.text
            else ""
        )

        if id_type == "doi":
            doi = value

        elif id_type == "pmc":
            pmcid = value


    # --------------------------------------------------------
    # DOI fallback
    # --------------------------------------------------------

    if not doi:

        for node in article.findall(
            ".//Article/ELocationID"
        ):

            eid_type = node.attrib.get(
                "EIdType",
                "",
            ).lower()

            if eid_type == "doi":

                doi = get_text(node)

                break


    return doi, pmcid


# ============================================================
# Helper: MeSH
# ============================================================

def extract_mesh(article):

    mesh_terms = []
    major_mesh_terms = []

    mesh_nodes = article.findall(
        ".//MeshHeadingList/MeshHeading"
    )

    for mesh_heading in mesh_nodes:

        descriptor = mesh_heading.find(
            "DescriptorName"
        )

        if (
            descriptor is None
            or not descriptor.text
        ):
            continue

        term = descriptor.text.strip()

        mesh_terms.append(term)

        major_topic = (
            descriptor.attrib.get(
                "MajorTopicYN",
                "N",
            )
        )

        if major_topic == "Y":

            major_mesh_terms.append(
                term
            )


    mesh = "; ".join(
        mesh_terms
    )

    major_mesh = "; ".join(
        major_mesh_terms
    )

    return mesh, major_mesh


# ============================================================
# Download metadata
# ============================================================

records = []

BATCH_SIZE = 200


batches = list(
    chunks(
        pmids,
        BATCH_SIZE,
    )
)


print(
    f"Batch size : {BATCH_SIZE}"
)

print(
    f"Total batches : {len(batches)}"
)

print()


for batch in tqdm(
    batches,
    desc="Downloading metadata",
):

    # --------------------------------------------------------
    # PubMed EFetch
    # --------------------------------------------------------

    response = ncbi_get(
        "efetch.fcgi",
        {
            "db": "pubmed",
            "id": ",".join(batch),
            "retmode": "xml",
        },
        timeout=180,
    )


    # --------------------------------------------------------
    # Parse XML
    # --------------------------------------------------------

    root = ET.fromstring(
        response.content
    )


    articles = root.findall(
        ".//PubmedArticle"
    )


    # --------------------------------------------------------
    # Parse every article
    # --------------------------------------------------------

    for article in articles:

        # ====================================================
        # PMID
        # ====================================================

        pmid = get_text(
            article.find(
                ".//MedlineCitation/PMID"
            )
        )


        # ====================================================
        # Title
        # ====================================================

        title = get_text(
            article.find(
                ".//Article/ArticleTitle"
            )
        )


        # ====================================================
        # Abstract
        # ====================================================

        abstract = extract_abstract(
            article
        )


        # ====================================================
        # DOI + PMCID
        # ====================================================

        doi, pmcid = (
            extract_article_ids(
                article
            )
        )


        # ====================================================
        # MeSH
        # ====================================================

        mesh, major_mesh = (
            extract_mesh(
                article
            )
        )


        # ====================================================
        # Year
        # ====================================================

        year = extract_year(
            article
        )


        # ====================================================
        # Save record
        # ====================================================

        records.append(
            {
                "PMID": pmid,
                "Title": title,
                "Abstract": abstract,
                "DOI": doi,
                "PMCID": pmcid,
                "MeSH": mesh,
                "Major_MeSH": major_mesh,
                "Year": year,
            }
        )


# ============================================================
# Build DataFrame
# ============================================================

df = pd.DataFrame(
    records
)


# ============================================================
# Remove empty PMID
# ============================================================

df = df[
    df["PMID"].str.strip() != ""
].copy()


# ============================================================
# Remove duplicates
# ============================================================

df = df.drop_duplicates(
    subset=["PMID"],
    keep="first",
)


# ============================================================
# Sort
# ============================================================

df["Year_numeric"] = pd.to_numeric(
    df["Year"],
    errors="coerce",
)


df = df.sort_values(
    [
        "Year_numeric",
        "PMID",
    ]
)


df = df.drop(
    columns=[
        "Year_numeric"
    ]
)


# ============================================================
# Save CSV
# ============================================================

df.to_csv(
    RAW_METADATA_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Statistics
# ============================================================

with_title = (
    df["Title"]
    .str.strip()
    .ne("")
    .sum()
)

with_abstract = (
    df["Abstract"]
    .str.strip()
    .ne("")
    .sum()
)

with_doi = (
    df["DOI"]
    .str.strip()
    .ne("")
    .sum()
)

with_pmcid = (
    df["PMCID"]
    .str.strip()
    .ne("")
    .sum()
)

with_mesh = (
    df["MeSH"]
    .str.strip()
    .ne("")
    .sum()
)

with_year = (
    df["Year"]
    .str.strip()
    .ne("")
    .sum()
)


# ============================================================
# Final report
# ============================================================

print()

print("=" * 70)

print(
    "METADATA DOWNLOAD COMPLETED"
)

print("=" * 70)


print(
    f"Input PMIDs      : "
    f"{len(pmids)}"
)

print(
    f"Records obtained : "
    f"{len(df)}"
)

print(
    f"With title       : "
    f"{with_title}"
)

print(
    f"With abstract    : "
    f"{with_abstract}"
)

print(
    f"With DOI         : "
    f"{with_doi}"
)

print(
    f"With PMCID       : "
    f"{with_pmcid}"
)

print(
    f"With MeSH        : "
    f"{with_mesh}"
)

print(
    f"With year        : "
    f"{with_year}"
)

print()

print(
    f"Saved to:"
    f"\n{RAW_METADATA_FILE}"
)

print("=" * 70)