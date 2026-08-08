import pandas as pd

from config import DATA_DIR


# ============================================================
# Input / Output
# ============================================================

FILTERED_FILE = (
    DATA_DIR
    / "03_filtered"
    / "als_metadata_filtered.csv"
)

OUTPUT_DIR = (
    DATA_DIR
    / "10_targeted_review"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "targeted_review_candidates.csv"
)


# ============================================================
# Load
# ============================================================

df = pd.read_csv(
    FILTERED_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("TARGETED REVIEW CANDIDATES")
print("=" * 70)

print(
    f"Filtered articles: {len(df)}"
)

print()


# ============================================================
# Helpers
# ============================================================

def normalize(text):
    return (
        str(text)
        .lower()
        .replace("’", "'")
        .strip()
    )


ALS_TITLE_TERMS = [
    "amyotrophic lateral sclerosis",
    "lou gehrig disease",
    "lou gehrig's disease",
]

SUSPICIOUS_TERMS = [
    "diabetes",
    "multiple myeloma",
    "breast cancer",
    "lung cancer",
    "colorectal cancer",
    "cesarean",
    "caesarean",
    "pregnancy",
    "pregnant",
    "anesthesia",
    "anaesthesia",
    "surgery",
    "surgical",
]


# ============================================================
# Build targeted review set
# ============================================================

records = []


for _, row in df.iterrows():

    title = normalize(
        row["Title"]
    )

    abstract = normalize(
        row["Abstract"]
    )

    mesh = normalize(
        row["MeSH"]
    )

    major_mesh = normalize(
        row["Major_MeSH"]
    )

    reasons = []

    # --------------------------------------------------------
    # ALS full name in title?
    # --------------------------------------------------------

    als_name_in_title = any(
        term in title
        for term in ALS_TITLE_TERMS
    )

    # --------------------------------------------------------
    # ALS Major MeSH?
    # --------------------------------------------------------

    major_mesh_terms = [
        x.strip()
        for x in major_mesh.split(";")
        if x.strip()
    ]

    als_major_mesh = (
        "amyotrophic lateral sclerosis"
        in major_mesh_terms
    )

    # --------------------------------------------------------
    # suspicious title terms
    # --------------------------------------------------------

    matched_terms = [
        term
        for term in SUSPICIOUS_TERMS
        if term in title
    ]


    # ========================================================
    # Rule 1:
    # ALS in title but not ALS Major MeSH
    # ========================================================

    if (
        als_name_in_title
        and not als_major_mesh
    ):
        reasons.append(
            "ALS name in title but not ALS Major MeSH"
        )


    # ========================================================
    # Rule 2:
    # Missing MeSH
    # ========================================================

    if mesh == "":
        reasons.append(
            "Missing MeSH"
        )


    # ========================================================
    # Rule 3:
    # Missing abstract
    # ========================================================

    if abstract == "":
        reasons.append(
            "Missing abstract"
        )


    # ========================================================
    # Rule 4:
    # suspicious title terms
    # ========================================================

    if matched_terms:
        reasons.append(
            "Suspicious title term(s): "
            + "; ".join(matched_terms)
        )


    # ========================================================
    # Keep only targeted review candidates
    # ========================================================

    if not reasons:
        continue


    records.append(
        {
            "PMID": row["PMID"],
            "Year": row["Year"],
            "Title": row["Title"],
            "Abstract": row["Abstract"],
            "MeSH": row["MeSH"],
            "Major_MeSH": row["Major_MeSH"],
            "DOI": row["DOI"],
            "PMCID": row["PMCID"],

            "ALS_Name_In_Title":
                als_name_in_title,

            "ALS_Major_MeSH":
                als_major_mesh,

            "Matched_Suspicious_Terms":
                "; ".join(matched_terms),

            "Review_Reasons":
                " | ".join(reasons),

            "Manual_Relevant":
                "",

            "Review_Notes":
                "",
        }
    )


# ============================================================
# DataFrame
# ============================================================

review_df = pd.DataFrame(
    records
)


# ============================================================
# Sort
# ============================================================

if len(review_df) > 0:

    review_df["Year_numeric"] = pd.to_numeric(
        review_df["Year"],
        errors="coerce",
    )

    review_df = review_df.sort_values(
        [
            "Year_numeric",
            "PMID",
        ]
    )

    review_df.drop(
        columns=["Year_numeric"],
        inplace=True,
    )


# ============================================================
# Save
# ============================================================

review_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Summary
# ============================================================

print(
    f"Targeted review candidates: "
    f"{len(review_df)}"
)

print()


if len(review_df) > 0:

    print("Top review reasons")
    print("-" * 70)

    reason_counts = (
        review_df["Review_Reasons"]
        .value_counts()
        .head(20)
    )

    print(
        reason_counts.to_string()
    )

    print()

    print("Examples")
    print("-" * 70)

    for _, row in review_df.head(15).iterrows():

        print(
            f"[{row['Year']}] PMID {row['PMID']}"
        )
        print(
            f"Reason: {row['Review_Reasons']}"
        )
        print(
            f"Title: {row['Title']}"
        )
        print()


print("=" * 70)
print("TARGETED REVIEW FILE CREATED")
print("=" * 70)

print(
    f"Saved to:"
    f"\n{OUTPUT_FILE}"
)

print("=" * 70)