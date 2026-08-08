import xml.etree.ElementTree as ET

import pandas as pd
from tqdm import tqdm

from config import DATA_DIR
from ncbi_client import ncbi_get


# ============================================================
# Input / Output
# ============================================================

FILTERED_FILE = (
    DATA_DIR
    / "03_filtered"
    / "als_metadata_filtered.csv"
)

PMC_XML_DIR = (
    DATA_DIR
    / "04_pmc_xml"
)

PMC_XML_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

PMC_DOWNLOAD_LOG = (
    PMC_XML_DIR
    / "pmc_download_log.csv"
)


# ============================================================
# Load filtered metadata
# ============================================================

df = pd.read_csv(
    FILTERED_FILE,
    dtype=str,
).fillna("")


# ============================================================
# Keep articles with PMCID only
# ============================================================

pmc_df = df[
    df["PMCID"].str.strip() != ""
].copy()


print("=" * 70)
print("PMC XML FULL-TEXT DOWNLOAD")
print("=" * 70)

print(
    f"Filtered articles : {len(df)}"
)

print(
    f"Articles with PMCID: {len(pmc_df)}"
)

print()


# ============================================================
# Download log
# ============================================================

download_records = []


# ============================================================
# Download one article at a time
# ============================================================

for _, row in tqdm(
    pmc_df.iterrows(),
    total=len(pmc_df),
    desc="Downloading PMC XML",
):

    pmid = row["PMID"].strip()
    pmcid = row["PMCID"].strip()

    output_file = (
        PMC_XML_DIR
        / f"{pmcid}.xml"
    )


    # ========================================================
    # Skip if already downloaded
    # ========================================================

    if output_file.exists():

        download_records.append(
            {
                "PMID": pmid,
                "PMCID": pmcid,
                "Status": "already_exists",
                "XML_File": str(output_file),
            }
        )

        continue


    # ========================================================
    # Download XML
    # ========================================================

    try:

        response = ncbi_get(
            "efetch.fcgi",
            {
                "db": "pmc",
                "id": pmcid,
                "retmode": "xml",
            },
            timeout=180,
        )


        xml_content = response.content


        # ====================================================
        # Check whether returned content is valid XML
        # ====================================================

        root = ET.fromstring(
            xml_content
        )


        # ====================================================
        # Check whether actual article XML exists
        # ====================================================

        article_found = False


        # Sometimes root itself is <article>
        if root.tag.endswith(
            "article"
        ):

            article_found = True


        # Otherwise search inside
        if not article_found:

            for node in root.iter():

                tag = node.tag

                if isinstance(tag, str):

                    if tag.endswith(
                        "article"
                    ):

                        article_found = True
                        break


        # ====================================================
        # No article XML
        # ====================================================

        if not article_found:

            download_records.append(
                {
                    "PMID": pmid,
                    "PMCID": pmcid,
                    "Status": "no_article_xml",
                    "XML_File": "",
                }
            )

            continue


        # ====================================================
        # Save raw PMC XML
        # ====================================================

        with open(
            output_file,
            "wb",
        ) as f:

            f.write(
                xml_content
            )


        # ====================================================
        # Log success
        # ====================================================

        download_records.append(
            {
                "PMID": pmid,
                "PMCID": pmcid,
                "Status": "downloaded",
                "XML_File": str(output_file),
            }
        )


    # ========================================================
    # Failed download
    # ========================================================

    except Exception as e:

        print(
            f"\nFailed: "
            f"{pmcid} | {e}"
        )

        download_records.append(
            {
                "PMID": pmid,
                "PMCID": pmcid,
                "Status": f"failed: {e}",
                "XML_File": "",
            }
        )


# ============================================================
# Save download log
# ============================================================

log_df = pd.DataFrame(
    download_records
)

log_df.to_csv(
    PMC_DOWNLOAD_LOG,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Statistics
# ============================================================

downloaded_count = (
    log_df["Status"]
    .eq("downloaded")
    .sum()
)

already_exists_count = (
    log_df["Status"]
    .eq("already_exists")
    .sum()
)

no_xml_count = (
    log_df["Status"]
    .eq("no_article_xml")
    .sum()
)

failed_count = (
    log_df["Status"]
    .str.startswith(
        "failed:"
    )
    .sum()
)


# ============================================================
# Final report
# ============================================================

print()

print("=" * 70)

print(
    "PMC XML DOWNLOAD COMPLETED"
)

print("=" * 70)

print(
    f"Articles with PMCID : "
    f"{len(pmc_df)}"
)

print(
    f"Downloaded          : "
    f"{downloaded_count}"
)

print(
    f"Already existed     : "
    f"{already_exists_count}"
)

print(
    f"No article XML      : "
    f"{no_xml_count}"
)

print(
    f"Failed              : "
    f"{failed_count}"
)

print()

print(
    f"XML directory:"
    f"\n{PMC_XML_DIR}"
)

print()

print(
    f"Download log:"
    f"\n{PMC_DOWNLOAD_LOG}"
)

print("=" * 70)