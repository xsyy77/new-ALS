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

REVIEW_DIR = (
    DATA_DIR
    / "07_manual_review"
)

REVIEW_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

OUTPUT_FILE = (
    REVIEW_DIR
    / "suspicious_articles_review.csv"
)


# ============================================================
# Load filtered metadata
# ============================================================

df = pd.read_csv(
    FILTERED_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("SUSPICIOUS ARTICLE REVIEW")
print("=" * 70)

print(
    f"Total filtered articles: {len(df)}"
)

print()


# ============================================================
# Suspicious terms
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


# ============================================================
# ALS title terms
# ============================================================

als_title_terms = [
    "amyotrophic lateral sclerosis",
    "lou gehrig disease",
    "lou gehrig's disease",
]


# ============================================================
# Helper
# ============================================================

def normalize(text):

    return (
        str(text)
        .lower()
        .replace("’", "'")
        .strip()
    )


# ============================================================
# Find suspicious title matches
# ============================================================

review_records = []


for _, row in df.iterrows():

    title = normalize(
        row["Title"]
    )

    matched_terms = []

    for term in suspicious_terms:

        if term in title:
            matched_terms.append(term)

    if not matched_terms:
        continue


    # ========================================================
    # Check why article passed ALS filter
    # ========================================================

    title_has_als = False

    for term in als_title_terms:

        if term in title:

            title_has_als = True
            break


    major_mesh = normalize(
        row["Major_MeSH"]
    )

    major_mesh_terms = [
        x.strip()
        for x in major_mesh.split(";")
        if x.strip()
    ]

    major_mesh_has_als = (
        "amyotrophic lateral sclerosis"
        in major_mesh_terms
    )


    # ========================================================
    # Determine inclusion reason
    # ========================================================

    reasons = []

    if title_has_als:

        reasons.append(
            "ALS full name in title"
        )

    if major_mesh_has_als:

        reasons.append(
            "ALS is Major MeSH topic"
        )

    inclusion_reason = (
        "; ".join(reasons)
    )


    # ========================================================
    # Save
    # ========================================================

    review_records.append(
        {
            "PMID": row["PMID"],
            "Title": row["Title"],
            "Matched_Suspicious_Terms":
                "; ".join(matched_terms),
            "ALS_Name_In_Title":
                title_has_als,
            "ALS_Major_MeSH":
                major_mesh_has_als,
            "Inclusion_Reason":
                inclusion_reason,
            "Abstract":
                row["Abstract"],
            "MeSH":
                row["MeSH"],
            "Major_MeSH":
                row["Major_MeSH"],
            "DOI":
                row["DOI"],
            "PMCID":
                row["PMCID"],
            "Year":
                row["Year"],
        }
    )


# ============================================================
# DataFrame
# ============================================================

review_df = pd.DataFrame(
    review_records
)


if len(review_df) > 0:

    review_df = (
        review_df
        .sort_values(
            [
                "Matched_Suspicious_Terms",
                "Year",
                "PMID",
            ]
        )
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
# Print all suspicious titles
# ============================================================

print(
    f"Suspicious records found: "
    f"{len(review_df)}"
)

print()


if len(review_df) > 0:

    for _, row in review_df.iterrows():

        print("-" * 70)

        print(
            f"PMID: "
            f"{row['PMID']}"
        )

        print(
            f"Year: "
            f"{row['Year']}"
        )

        print(
            f"Matched: "
            f"{row['Matched_Suspicious_Terms']}"
        )

        print(
            f"ALS name in title: "
            f"{row['ALS_Name_In_Title']}"
        )

        print(
            f"ALS Major MeSH: "
            f"{row['ALS_Major_MeSH']}"
        )

        print(
            f"Reason: "
            f"{row['Inclusion_Reason']}"
        )

        print()

        print(
            f"Title:"
            f"\n{row['Title']}"
        )

        print()


# ============================================================
# Summary by suspicious term
# ============================================================

print()
print("=" * 70)
print("SUMMARY")
print("=" * 70)


for term in suspicious_terms:

    if len(review_df) == 0:

        count = 0

    else:

        count = (
            review_df[
                "Matched_Suspicious_Terms"
            ]
            .str.contains(
                term,
                regex=False,
            )
            .sum()
        )

    print(
        f"{term:<20}: {count}"
    )


print()

print(
    f"Saved review file:"
    f"\n{OUTPUT_FILE}"
)

print("=" * 70)