import re
import pandas as pd

from config import DATA_DIR


# ============================================================
# Input / Output
# ============================================================

INPUT_FILE = (
    DATA_DIR
    / "03_filtered"
    / "als_metadata_filtered.csv"
)

OUTPUT_DIR = (
    DATA_DIR
    / "11_high_risk_review"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "high_risk_review.csv"
)


# ============================================================
# Load dataset
# ============================================================

df = pd.read_csv(
    INPUT_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("ALS HIGH-RISK REVIEW")
print("=" * 70)

print(
    f"Total filtered articles: {len(df)}"
)

print()


# ============================================================
# Helpers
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

ALS_TERMS = [
    "amyotrophic lateral sclerosis",
    "lou gehrig disease",
    "lou gehrig's disease",
]


# ============================================================
# Other disease / clinical-context terms
#
# These DO NOT cause deletion.
# They are only used to identify papers worth reviewing.
# ============================================================

OTHER_TOPIC_TERMS = [

    # other neurological diseases
    "parkinson",
    "alzheimer",
    "multiple sclerosis",
    "frontotemporal dementia",
    "huntington",
    "stroke",
    "epilepsy",

    # cancers
    "breast cancer",
    "lung cancer",
    "colorectal cancer",
    "prostate cancer",
    "multiple myeloma",
    "leukemia",
    "lymphoma",

    # metabolic / systemic disease
    "diabetes",
    "obesity",
    "hypertension",
    "cardiovascular",
    "renal disease",
    "kidney disease",

    # pregnancy / procedure
    "pregnancy",
    "pregnant",
    "cesarean",
    "caesarean",
    "anesthesia",
    "anaesthesia",
    "surgery",
    "surgical",
]


# ============================================================
# Comparative / multi-topic title structures
# ============================================================

COMPARISON_TERMS = [
    " versus ",
    " vs ",
    " vs. ",
    " compared with ",
    " compared to ",
    " comparison ",
    " differences between ",
    " association between ",
    " relationship between ",
]


# ============================================================
# Review candidates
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


    # ========================================================
    # ALS title check
    # ========================================================

    als_in_title = any(
        term in title
        for term in ALS_TERMS
    )


    # ========================================================
    # ALS Major MeSH check
    # ========================================================

    major_terms = [
        x.strip()
        for x in major_mesh.split(";")
        if x.strip()
    ]

    als_major_mesh = (
        "amyotrophic lateral sclerosis"
        in major_terms
    )


    # ========================================================
    # Detect other topics
    # ========================================================

    matched_other_topics = [

        term

        for term in OTHER_TOPIC_TERMS

        if term in title
    ]


    # ========================================================
    # Detect explicit comparisons
    # ========================================================

    matched_comparison_terms = [

        term.strip()

        for term in COMPARISON_TERMS

        if term in title
    ]


    # ========================================================
    # Information availability
    # ========================================================

    missing_abstract = (
        abstract == ""
    )

    missing_mesh = (
        mesh == ""
    )


    # ========================================================
    # Reasons
    # ========================================================

    reasons = []


    # --------------------------------------------------------
    # High-risk rule 1:
    #
    # ALS title + another disease/context
    # AND ALS is not Major MeSH
    # --------------------------------------------------------

    if (
        als_in_title
        and
        not als_major_mesh
        and
        len(matched_other_topics) > 0
    ):

        reasons.append(
            "ALS title + other topic + not ALS Major MeSH"
        )


    # --------------------------------------------------------
    # High-risk rule 2:
    #
    # Explicit comparison and ALS not Major MeSH
    # --------------------------------------------------------

    if (
        als_in_title
        and
        not als_major_mesh
        and
        len(matched_comparison_terms) > 0
    ):

        reasons.append(
            "Comparative title + not ALS Major MeSH"
        )


    # --------------------------------------------------------
    # High-risk rule 3:
    #
    # Both abstract AND MeSH missing
    #
    # This is much more meaningful than either one missing alone.
    # --------------------------------------------------------

    if (
        missing_abstract
        and
        missing_mesh
    ):

        reasons.append(
            "Both abstract and MeSH missing"
        )


    # ========================================================
    # Skip if not high-risk
    # ========================================================

    if not reasons:
        continue


    # ========================================================
    # Save candidate
    # ========================================================

    records.append(
        {
            "PMID":
                row["PMID"],

            "Year":
                row["Year"],

            "Title":
                row["Title"],

            "Abstract":
                row["Abstract"],

            "DOI":
                row["DOI"],

            "PMCID":
                row["PMCID"],

            "MeSH":
                row["MeSH"],

            "Major_MeSH":
                row["Major_MeSH"],

            "ALS_In_Title":
                als_in_title,

            "ALS_Major_MeSH":
                als_major_mesh,

            "Other_Topics":
                "; ".join(
                    matched_other_topics
                ),

            "Comparison_Terms":
                "; ".join(
                    matched_comparison_terms
                ),

            "Missing_Abstract":
                missing_abstract,

            "Missing_MeSH":
                missing_mesh,

            "Review_Reasons":
                " | ".join(
                    reasons
                ),

            # manual review columns
            "Manual_Relevant":
                "",

            "Review_Notes":
                "",
        }
    )


# ============================================================
# Build dataframe
# ============================================================

review_df = pd.DataFrame(
    records
)


# ============================================================
# Sort
# ============================================================

if len(review_df) > 0:

    review_df[
        "Year_numeric"
    ] = pd.to_numeric(
        review_df["Year"],
        errors="coerce",
    )

    review_df = (
        review_df
        .sort_values(
            [
                "Year_numeric",
                "PMID",
            ]
        )
    )

    review_df.drop(
        columns=[
            "Year_numeric"
        ],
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
    f"High-risk candidates: "
    f"{len(review_df)}"
)

print()


if len(review_df) > 0:

    # --------------------------------------------------------
    # Count reasons individually
    # --------------------------------------------------------

    reason1 = (
        review_df[
            "Review_Reasons"
        ]
        .str.contains(
            "ALS title + other topic",
            regex=False,
        )
        .sum()
    )

    reason2 = (
        review_df[
            "Review_Reasons"
        ]
        .str.contains(
            "Comparative title",
            regex=False,
        )
        .sum()
    )

    reason3 = (
        review_df[
            "Review_Reasons"
        ]
        .str.contains(
            "Both abstract and MeSH missing",
            regex=False,
        )
        .sum()
    )


    print(
        "Reason counts"
    )

    print("-" * 70)

    print(
        f"ALS + other topic + no ALS Major MeSH : "
        f"{reason1}"
    )

    print(
        f"Comparative title + no ALS Major MeSH : "
        f"{reason2}"
    )

    print(
        f"Both abstract and MeSH missing         : "
        f"{reason3}"
    )

    print()


    # ========================================================
    # Print first 20
    # ========================================================

    print(
        "First 20 candidates"
    )

    print("-" * 70)


    for _, row in (
        review_df
        .head(20)
        .iterrows()
    ):

        print(
            f"PMID: {row['PMID']}"
        )

        print(
            f"Year: {row['Year']}"
        )

        print(
            f"Reason: "
            f"{row['Review_Reasons']}"
        )

        if row[
            "Other_Topics"
        ]:

            print(
                f"Other topics: "
                f"{row['Other_Topics']}"
            )

        print(
            f"Title:"
            f"\n{row['Title']}"
        )

        print(
            "-" * 70
        )


# ============================================================
# Finish
# ============================================================

print()

print("=" * 70)

print(
    "HIGH-RISK REVIEW FILE CREATED"
)

print("=" * 70)

print(
    f"Saved to:"
    f"\n{OUTPUT_FILE}"
)

print("=" * 70)