import re
import pandas as pd

from config import DATA_DIR


# ============================================================
# Input
# ============================================================

INPUT_FILE = (
    DATA_DIR
    / "03_filtered"
    / "als_metadata_filtered.csv"
)

PMC_XML_DIR = (
    DATA_DIR
    / "04_pmc_xml"
)


# ============================================================
# Output
# ============================================================

OUTPUT_DIR = (
    DATA_DIR
    / "12_verified_final"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


FINAL_FILE = (
    OUTPUT_DIR
    / "als_articles_2000_2026_verified.csv"
)


SUMMARY_FILE = (
    OUTPUT_DIR
    / "dataset_summary.csv"
)


YEAR_FILE = (
    OUTPUT_DIR
    / "articles_by_year.csv"
)


# ============================================================
# Load
# ============================================================

df = pd.read_csv(
    INPUT_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("FINALIZING VERIFIED ALS DATASET")
print("=" * 70)

print(
    f"Input articles: {len(df)}"
)

print()


# ============================================================
# Normalize helper
# ============================================================

def normalize(text):

    text = str(text).lower()

    text = text.replace(
        "’",
        "'"
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


# ============================================================
# ALS terms
# ============================================================

ALS_TITLE_TERMS = [
    "amyotrophic lateral sclerosis",
    "lou gehrig disease",
    "lou gehrig's disease",
]


ALS_MESH_TERM = (
    "amyotrophic lateral sclerosis"
)


# ============================================================
# Determine inclusion reason
# ============================================================

def get_inclusion_reason(row):

    title = normalize(
        row["Title"]
    )

    major_mesh = normalize(
        row["Major_MeSH"]
    )

    major_terms = [
        x.strip()
        for x in major_mesh.split(";")
        if x.strip()
    ]


    title_match = any(
        term in title
        for term in ALS_TITLE_TERMS
    )


    mesh_match = (
        ALS_MESH_TERM
        in major_terms
    )


    if title_match and mesh_match:

        return (
            "ALS full name in title "
            "+ ALS Major MeSH"
        )


    elif mesh_match:

        return (
            "ALS Major MeSH"
        )


    elif title_match:

        return (
            "ALS full name in title"
        )


    return (
        "Unexpected"
    )


df[
    "Inclusion_Reason"
] = df.apply(
    get_inclusion_reason,
    axis=1,
)


# ============================================================
# Data completeness flags
# ============================================================

df[
    "Has_Abstract"
] = (
    df["Abstract"]
    .str.strip()
    .ne("")
)


df[
    "Has_DOI"
] = (
    df["DOI"]
    .str.strip()
    .ne("")
)


df[
    "Has_PMCID"
] = (
    df["PMCID"]
    .str.strip()
    .ne("")
)


df[
    "Has_MeSH"
] = (
    df["MeSH"]
    .str.strip()
    .ne("")
)


# ============================================================
# Load PMC XML
# ============================================================

pmc_xml_list = []

has_xml_list = []


for _, row in df.iterrows():

    pmcid = (
        row["PMCID"]
        .strip()
    )


    if not pmcid:

        pmc_xml_list.append(
            ""
        )

        has_xml_list.append(
            False
        )

        continue


    xml_file = (
        PMC_XML_DIR
        / f"{pmcid}.xml"
    )


    if not xml_file.exists():

        pmc_xml_list.append(
            ""
        )

        has_xml_list.append(
            False
        )

        continue


    try:

        xml_text = (
            xml_file.read_text(
                encoding="utf-8"
            )
        )

    except UnicodeDecodeError:

        xml_text = (
            xml_file.read_text(
                encoding="utf-8",
                errors="replace",
            )
        )


    pmc_xml_list.append(
        xml_text
    )

    has_xml_list.append(
        True
    )


df[
    "PMC_XML"
] = pmc_xml_list


df[
    "Has_PMC_XML"
] = has_xml_list


# ============================================================
# Verify inclusion rule
# ============================================================

unexpected = df[
    df["Inclusion_Reason"]
    == "Unexpected"
]


if len(unexpected) > 0:

    print(
        "WARNING:"
    )

    print(
        f"{len(unexpected)} articles "
        f"do not satisfy expected inclusion rule."
    )

else:

    print(
        "Inclusion-rule verification: PASS"
    )


# ============================================================
# Remove duplicates
# ============================================================

before_duplicates = len(df)


df = df.drop_duplicates(
    subset=["PMID"],
    keep="first",
)


duplicates_removed = (
    before_duplicates
    - len(df)
)


# ============================================================
# Sort
# ============================================================

df[
    "Year_numeric"
] = pd.to_numeric(
    df["Year"],
    errors="coerce",
)


df = df.sort_values(
    [
        "Year_numeric",
        "PMID",
    ]
)


df.drop(
    columns=[
        "Year_numeric"
    ],
    inplace=True,
)


# ============================================================
# Final columns
# ============================================================

final_columns = [

    "PMID",

    "Title",

    "Abstract",

    "DOI",

    "PMCID",

    "MeSH",

    "Year",

    "PMC_XML",

    # provenance / verification
    "Inclusion_Reason",

    # completeness flags
    "Has_Abstract",

    "Has_DOI",

    "Has_PMCID",

    "Has_MeSH",

    "Has_PMC_XML",
]


final_df = df[
    final_columns
].copy()


# ============================================================
# Save verified dataset
# ============================================================

final_df.to_csv(
    FINAL_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Statistics
# ============================================================

total = len(final_df)


with_abstract = (
    final_df[
        "Has_Abstract"
    ].sum()
)


with_doi = (
    final_df[
        "Has_DOI"
    ].sum()
)


with_pmcid = (
    final_df[
        "Has_PMCID"
    ].sum()
)


with_mesh = (
    final_df[
        "Has_MeSH"
    ].sum()
)


with_xml = (
    final_df[
        "Has_PMC_XML"
    ].sum()
)


# ============================================================
# Inclusion reason statistics
# ============================================================

reason_counts = (
    final_df[
        "Inclusion_Reason"
    ]
    .value_counts()
)


# ============================================================
# Summary CSV
# ============================================================

summary_df = pd.DataFrame(
    [
        {
            "Total_Articles":
                total,

            "Duplicates_Removed":
                duplicates_removed,

            "With_Abstract":
                with_abstract,

            "With_DOI":
                with_doi,

            "With_PMCID":
                with_pmcid,

            "With_MeSH":
                with_mesh,

            "With_PMC_XML":
                with_xml,

            "Abstract_Coverage_Percent":
                with_abstract / total * 100,

            "DOI_Coverage_Percent":
                with_doi / total * 100,

            "PMCID_Coverage_Percent":
                with_pmcid / total * 100,

            "MeSH_Coverage_Percent":
                with_mesh / total * 100,

            "PMC_XML_Coverage_Percent":
                with_xml / total * 100,
        }
    ]
)


summary_df.to_csv(
    SUMMARY_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Year distribution
# ============================================================

year_df = (
    final_df
    .groupby(
        "Year"
    )
    .size()
    .reset_index(
        name="Article_Count"
    )
)


year_df[
    "Year_numeric"
] = pd.to_numeric(
    year_df["Year"],
    errors="coerce",
)


year_df = (
    year_df
    .sort_values(
        "Year_numeric"
    )
    .drop(
        columns=[
            "Year_numeric"
        ]
    )
)


year_df.to_csv(
    YEAR_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Print report
# ============================================================

print()

print("=" * 70)

print(
    "VERIFIED ALS DATASET COMPLETED"
)

print("=" * 70)


print(
    f"Total articles : "
    f"{total}"
)

print(
    f"Duplicates     : "
    f"{duplicates_removed}"
)

print()


print(
    f"With abstract  : "
    f"{with_abstract}"
)

print(
    f"With DOI       : "
    f"{with_doi}"
)

print(
    f"With PMCID     : "
    f"{with_pmcid}"
)

print(
    f"With MeSH      : "
    f"{with_mesh}"
)

print(
    f"With PMC XML   : "
    f"{with_xml}"
)

print()


print(
    "Inclusion reasons"
)

print("-" * 70)

print(
    reason_counts.to_string()
)

print()


print(
    "Year coverage"
)

print("-" * 70)

print(
    year_df.to_string(
        index=False
    )
)

print()


print(
    f"Verified dataset:"
    f"\n{FINAL_FILE}"
)

print()

print(
    f"Summary:"
    f"\n{SUMMARY_FILE}"
)

print()

print(
    f"Year distribution:"
    f"\n{YEAR_FILE}"
)

print("=" * 70)