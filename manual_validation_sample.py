import pandas as pd

from config import DATA_DIR


# ============================================================
# Input
# ============================================================

FINAL_FILE = (
    DATA_DIR
    / "05_final"
    / "als_articles_2000_2026.csv"
)


# ============================================================
# Output
# ============================================================

VALIDATION_DIR = (
    DATA_DIR
    / "08_validation"
)

VALIDATION_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


OUTPUT_FILE = (
    VALIDATION_DIR
    / "manual_validation_sample.csv"
)


# ============================================================
# Configuration
# ============================================================

SAMPLES_PER_YEAR = 20

RANDOM_SEED = 42


# ============================================================
# Load final dataset
# ============================================================

df = pd.read_csv(
    FINAL_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("ALS MANUAL VALIDATION SAMPLE")
print("=" * 70)

print(
    f"Total articles: {len(df)}"
)

print()


# ============================================================
# Convert year
# ============================================================

df["Year_numeric"] = pd.to_numeric(
    df["Year"],
    errors="coerce",
)


# ============================================================
# Sample year by year
# ============================================================

samples = []


years = sorted(
    df["Year_numeric"]
    .dropna()
    .astype(int)
    .unique()
)


for year in years:

    year_df = df[
        df["Year_numeric"] == year
    ].copy()


    sample_n = min(
        SAMPLES_PER_YEAR,
        len(year_df),
    )


    sample_df = year_df.sample(
        n=sample_n,
        random_state=RANDOM_SEED + year,
    )


    samples.append(
        sample_df
    )


    print(
        f"{year}: "
        f"{sample_n} sampled "
        f"from {len(year_df)}"
    )


# ============================================================
# Combine
# ============================================================

validation_df = pd.concat(
    samples,
    ignore_index=True,
)


# ============================================================
# Add manual review columns
# ============================================================

validation_df[
    "Manual_Relevant"
] = ""

validation_df[
    "Review_Category"
] = ""

validation_df[
    "Review_Notes"
] = ""


# ============================================================
# Final columns
# ============================================================

columns = [
    "PMID",
    "Year",
    "Title",
    "Abstract",
    "MeSH",
    "DOI",
    "PMCID",

    "Manual_Relevant",
    "Review_Category",
    "Review_Notes",
]


validation_df = validation_df[
    columns
]


# ============================================================
# Sort
# ============================================================

validation_df = (
    validation_df
    .sort_values(
        [
            "Year",
            "PMID",
        ]
    )
)


# ============================================================
# Save
# ============================================================

validation_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Report
# ============================================================

print()

print("=" * 70)

print(
    "VALIDATION SAMPLE CREATED"
)

print("=" * 70)

print(
    f"Years represented : "
    f"{len(years)}"
)

print(
    f"Sample per year   : "
    f"{SAMPLES_PER_YEAR}"
)

print(
    f"Total sampled     : "
    f"{len(validation_df)}"
)

print()

print(
    f"Saved to:"
    f"\n{OUTPUT_FILE}"
)

print("=" * 70)