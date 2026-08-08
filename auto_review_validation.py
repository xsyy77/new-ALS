import pandas as pd

from config import DATA_DIR


# ============================================================
# Input / Output
# ============================================================

INPUT_FILE = (
    DATA_DIR
    / "08_validation"
    / "manual_validation_sample.csv"
)

OUTPUT_FILE = (
    DATA_DIR
    / "08_validation"
    / "manual_validation_sample_auto_review.csv"
)


# ============================================================
# Load
# ============================================================

df = pd.read_csv(
    INPUT_FILE,
    dtype=str,
).fillna("")


# ============================================================
# ALS terms
# ============================================================

ALS_STRONG_TERMS = [
    "amyotrophic lateral sclerosis",
    "lou gehrig disease",
    "lou gehrig's disease",
]


def normalize(text):
    return str(text).lower().strip()


# ============================================================
# Automatic relevance classification
# ============================================================

def classify(row):

    title = normalize(
        row["Title"]
    )

    abstract = normalize(
        row["Abstract"]
    )

    mesh = normalize(
        row["MeSH"]
    )

    combined = (
        title
        + " "
        + abstract
        + " "
        + mesh
    )

    # --------------------------------------------------------
    # Strong evidence:
    # ALS full name directly in title
    # --------------------------------------------------------

    for term in ALS_STRONG_TERMS:

        if term in title:
            return "Yes"


    # --------------------------------------------------------
    # Strong evidence:
    # ALS appears in MeSH
    # --------------------------------------------------------

    if (
        "amyotrophic lateral sclerosis"
        in mesh
    ):
        return "Yes"


    # --------------------------------------------------------
    # Moderate evidence:
    # ALS full name only in abstract
    # --------------------------------------------------------

    for term in ALS_STRONG_TERMS:

        if term in abstract:
            return "Uncertain"


    # --------------------------------------------------------
    # Otherwise
    # --------------------------------------------------------

    return "No"


# ============================================================
# Apply
# ============================================================

df["Auto_Relevant"] = df.apply(
    classify,
    axis=1,
)


# ============================================================
# Add manual columns if not present
# ============================================================

if "Manual_Relevant" not in df.columns:
    df["Manual_Relevant"] = ""

if "Review_Notes" not in df.columns:
    df["Review_Notes"] = ""


# ============================================================
# Save
# ============================================================

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Summary
# ============================================================

print("=" * 70)
print("AUTO REVIEW COMPLETED")
print("=" * 70)

print(
    df["Auto_Relevant"]
    .value_counts()
)

print()

print(
    f"Saved to:"
    f"\n{OUTPUT_FILE}"
)

print("=" * 70)