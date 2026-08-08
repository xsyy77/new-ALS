import re
import pandas as pd

from config import (
    DATA_DIR,
    START_YEAR,
    END_YEAR,
)


# ============================================================
# Input / Output
# ============================================================

METADATA_FILE = (
    DATA_DIR
    / "02_metadata"
    / "metadata_raw.csv"
)

FILTERED_DIR = (
    DATA_DIR
    / "03_filtered"
)

FILTERED_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

FILTERED_FILE = (
    FILTERED_DIR
    / "als_metadata_filtered.csv"
)


# ============================================================
# Load metadata
# ============================================================

df = pd.read_csv(
    METADATA_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("STRICT ALS RELEVANCE FILTER")
print("=" * 70)

print(
    f"Input records: {len(df)}"
)

print()


# ============================================================
# Normalize text
# ============================================================

def normalize(text):

    text = str(text).lower()

    text = text.replace(
        "’",
        "'",
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


# ============================================================
# Strict ALS terms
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
# Relevance test
# ============================================================

def is_relevant(row):

    title = normalize(
        row["Title"]
    )

    major_mesh = normalize(
        row["Major_MeSH"]
    )


    # --------------------------------------------------------
    # Rule 1:
    # ALS must be explicitly marked as Major MeSH topic
    # --------------------------------------------------------

    major_mesh_terms = [
        normalize(term)
        for term in major_mesh.split(";")
        if term.strip()
    ]

    if (
        ALS_MESH_TERM
        in major_mesh_terms
    ):
        return True


    # --------------------------------------------------------
    # Rule 2:
    # ALS full disease name must appear directly in title
    # --------------------------------------------------------

    for term in ALS_TITLE_TERMS:

        if term in title:
            return True


    return False


# ============================================================
# Apply strict filter
# ============================================================

relevance_mask = df.apply(
    is_relevant,
    axis=1,
)

filtered_df = df[
    relevance_mask
].copy()


# ============================================================
# Check publication year
# ============================================================

filtered_df[
    "Year_numeric"
] = pd.to_numeric(
    filtered_df["Year"],
    errors="coerce",
)


filtered_df = filtered_df[
    (
        filtered_df[
            "Year_numeric"
        ] >= START_YEAR
    )
    &
    (
        filtered_df[
            "Year_numeric"
        ] <= END_YEAR
    )
].copy()


# ============================================================
# Remove duplicate PMID
# ============================================================

filtered_df = (
    filtered_df
    .drop_duplicates(
        subset=["PMID"],
        keep="first",
    )
)


# ============================================================
# Sort
# ============================================================

filtered_df = (
    filtered_df
    .sort_values(
        [
            "Year_numeric",
            "PMID",
        ]
    )
)


filtered_df.drop(
    columns=[
        "Year_numeric"
    ],
    inplace=True,
)


# ============================================================
# Save
# ============================================================

filtered_df.to_csv(
    FILTERED_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Statistics
# ============================================================

removed_count = (
    len(df)
    - len(filtered_df)
)

with_abstract = (
    filtered_df["Abstract"]
    .str.strip()
    .ne("")
    .sum()
)

with_doi = (
    filtered_df["DOI"]
    .str.strip()
    .ne("")
    .sum()
)

with_pmcid = (
    filtered_df["PMCID"]
    .str.strip()
    .ne("")
    .sum()
)

with_mesh = (
    filtered_df["MeSH"]
    .str.strip()
    .ne("")
    .sum()
)


# ============================================================
# Final report
# ============================================================

print("=" * 70)
print("FILTER COMPLETED")
print("=" * 70)

print(
    f"Input records     : "
    f"{len(df)}"
)

print(
    f"Records kept      : "
    f"{len(filtered_df)}"
)

print(
    f"Records removed   : "
    f"{removed_count}"
)

print(
    f"With abstract     : "
    f"{with_abstract}"
)

print(
    f"With DOI          : "
    f"{with_doi}"
)

print(
    f"With PMCID        : "
    f"{with_pmcid}"
)

print(
    f"With MeSH         : "
    f"{with_mesh}"
)

print()

print(
    f"Saved to:"
    f"\n{FILTERED_FILE}"
)

print("=" * 70)