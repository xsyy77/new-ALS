import pandas as pd

from config import DATA_DIR


# ============================================================
# Input / Output
# ============================================================

FINAL_FILE = (
    DATA_DIR
    / "05_final"
    / "als_articles_2000_2026.csv"
)

QC_DIR = (
    DATA_DIR
    / "06_quality_check"
)

QC_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

YEAR_COUNT_FILE = (
    QC_DIR
    / "year_counts.csv"
)

RANDOM_SAMPLE_FILE = (
    QC_DIR
    / "random_sample_200.csv"
)

NO_ABSTRACT_FILE = (
    QC_DIR
    / "missing_abstract.csv"
)

NO_MESH_FILE = (
    QC_DIR
    / "missing_mesh.csv"
)


# ============================================================
# Load dataset
# ============================================================

df = pd.read_csv(
    FINAL_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("ALS DATASET QUALITY CHECK")
print("=" * 70)

print(
    f"Total articles: {len(df)}"
)

print()


# ============================================================
# Basic duplicate checks
# ============================================================

duplicate_pmid = (
    df["PMID"]
    .duplicated()
    .sum()
)

duplicate_doi = (
    df.loc[
        df["DOI"].str.strip() != "",
        "DOI"
    ]
    .duplicated()
    .sum()
)


print("Duplicate check")
print("-" * 70)

print(
    f"Duplicate PMID : "
    f"{duplicate_pmid}"
)

print(
    f"Duplicate DOI  : "
    f"{duplicate_doi}"
)

print()


# ============================================================
# Missing data
# ============================================================

missing_title = (
    df["Title"]
    .str.strip()
    .eq("")
    .sum()
)

missing_abstract = (
    df["Abstract"]
    .str.strip()
    .eq("")
    .sum()
)

missing_doi = (
    df["DOI"]
    .str.strip()
    .eq("")
    .sum()
)

missing_pmcid = (
    df["PMCID"]
    .str.strip()
    .eq("")
    .sum()
)

missing_mesh = (
    df["MeSH"]
    .str.strip()
    .eq("")
    .sum()
)

missing_xml = (
    df["PMC_XML"]
    .str.strip()
    .eq("")
    .sum()
)


print("Missing fields")
print("-" * 70)

print(
    f"Missing title    : "
    f"{missing_title}"
)

print(
    f"Missing abstract : "
    f"{missing_abstract}"
)

print(
    f"Missing DOI      : "
    f"{missing_doi}"
)

print(
    f"Missing PMCID    : "
    f"{missing_pmcid}"
)

print(
    f"Missing MeSH     : "
    f"{missing_mesh}"
)

print(
    f"Missing PMC XML  : "
    f"{missing_xml}"
)

print()


# ============================================================
# Coverage percentages
# ============================================================

total = len(df)


def pct(count):

    if total == 0:
        return 0

    return (
        count
        / total
        * 100
    )


print("Coverage")
print("-" * 70)

print(
    f"Abstract coverage : "
    f"{pct(total - missing_abstract):.2f}%"
)

print(
    f"DOI coverage      : "
    f"{pct(total - missing_doi):.2f}%"
)

print(
    f"PMCID coverage    : "
    f"{pct(total - missing_pmcid):.2f}%"
)

print(
    f"MeSH coverage     : "
    f"{pct(total - missing_mesh):.2f}%"
)

print(
    f"PMC XML coverage  : "
    f"{pct(total - missing_xml):.2f}%"
)

print()


# ============================================================
# Year distribution
# ============================================================

df["Year_numeric"] = pd.to_numeric(
    df["Year"],
    errors="coerce",
)


year_counts = (
    df
    .groupby(
        "Year_numeric"
    )
    .size()
    .reset_index(
        name="Article_Count"
    )
    .sort_values(
        "Year_numeric"
    )
)


year_counts.rename(
    columns={
        "Year_numeric": "Year"
    },
    inplace=True,
)


year_counts.to_csv(
    YEAR_COUNT_FILE,
    index=False,
    encoding="utf-8-sig",
)


print("Articles by year")
print("-" * 70)

print(
    year_counts.to_string(
        index=False
    )
)

print()


# ============================================================
# Missing abstract list
# ============================================================

missing_abstract_df = df[
    df["Abstract"]
    .str.strip()
    .eq("")
].copy()


missing_abstract_df[
    [
        "PMID",
        "Title",
        "DOI",
        "PMCID",
        "MeSH",
        "Year",
    ]
].to_csv(
    NO_ABSTRACT_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Missing MeSH list
# ============================================================

missing_mesh_df = df[
    df["MeSH"]
    .str.strip()
    .eq("")
].copy()


missing_mesh_df[
    [
        "PMID",
        "Title",
        "Abstract",
        "DOI",
        "PMCID",
        "Year",
    ]
].to_csv(
    NO_MESH_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Random sample for manual relevance review
# ============================================================

sample_size = min(
    200,
    len(df),
)


random_sample = (
    df.sample(
        n=sample_size,
        random_state=42,
    )
    [
        [
            "PMID",
            "Title",
            "Abstract",
            "DOI",
            "PMCID",
            "MeSH",
            "Year",
        ]
    ]
    .sort_values(
        [
            "Year",
            "PMID",
        ]
    )
)


random_sample.to_csv(
    RANDOM_SAMPLE_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Check suspicious title terms
# ============================================================

suspicious_terms = [
    "diabetes",
    "multiple myeloma",
    "cesarean",
    "caesarean",
    "cafeteria",
    "breast cancer",
    "lung cancer",
    "colorectal cancer",
]


print("Potentially suspicious title matches")
print("-" * 70)


for term in suspicious_terms:

    mask = (
        df["Title"]
        .str.lower()
        .str.contains(
            term,
            regex=False,
        )
    )

    count = mask.sum()

    print(
        f"{term:<20}: {count}"
    )


print()


# ============================================================
# Save suspicious records
# ============================================================

pattern = "|".join(
    suspicious_terms
)


suspicious_df = df[
    df["Title"]
    .str.lower()
    .str.contains(
        pattern,
        regex=True,
        na=False,
    )
].copy()


SUSPICIOUS_FILE = (
    QC_DIR
    / "suspicious_titles.csv"
)


suspicious_df[
    [
        "PMID",
        "Title",
        "Abstract",
        "DOI",
        "PMCID",
        "MeSH",
        "Year",
    ]
].to_csv(
    SUSPICIOUS_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Final report
# ============================================================

print("=" * 70)
print("QUALITY CHECK COMPLETED")
print("=" * 70)

print(
    f"Year counts:"
    f"\n{YEAR_COUNT_FILE}"
)

print()

print(
    f"Random sample:"
    f"\n{RANDOM_SAMPLE_FILE}"
)

print()

print(
    f"Missing abstract list:"
    f"\n{NO_ABSTRACT_FILE}"
)

print()

print(
    f"Missing MeSH list:"
    f"\n{NO_MESH_FILE}"
)

print()

print(
    f"Suspicious title list:"
    f"\n{SUSPICIOUS_FILE}"
)

print("=" * 70)