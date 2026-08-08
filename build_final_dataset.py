import csv
import pandas as pd
from tqdm import tqdm

from config import DATA_DIR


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

FINAL_DIR = (
    DATA_DIR
    / "05_final"
)

FINAL_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

FINAL_DATASET = (
    FINAL_DIR
    / "als_articles_2000_2026.csv"
)


# ============================================================
# Load filtered metadata
# ============================================================

df = pd.read_csv(
    FILTERED_FILE,
    dtype=str,
).fillna("")


print("=" * 70)
print("BUILDING FINAL ALS DATASET")
print("=" * 70)

print(
    f"Filtered articles: {len(df)}"
)

print()


# ============================================================
# Load PMC XML
# ============================================================

pmc_xml_list = []


for _, row in tqdm(
    df.iterrows(),
    total=len(df),
    desc="Loading PMC XML",
):

    pmcid = (
        row["PMCID"]
        .strip()
    )


    # ========================================================
    # No PMCID
    # ========================================================

    if not pmcid:

        pmc_xml_list.append(
            ""
        )

        continue


    # ========================================================
    # XML file path
    # ========================================================

    xml_file = (
        PMC_XML_DIR
        / f"{pmcid}.xml"
    )


    # ========================================================
    # XML file missing
    # ========================================================

    if not xml_file.exists():

        pmc_xml_list.append(
            ""
        )

        continue


    # ========================================================
    # Read XML
    # ========================================================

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


# ============================================================
# Add PMC XML column
# ============================================================

df["PMC_XML"] = (
    pmc_xml_list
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
]


final_df = (
    df[
        final_columns
    ]
    .copy()
)


# ============================================================
# Remove duplicate PMID
# ============================================================

final_df = (
    final_df
    .drop_duplicates(
        subset=["PMID"],
        keep="first",
    )
)


# ============================================================
# Convert year for sorting
# ============================================================

final_df[
    "Year_numeric"
] = pd.to_numeric(
    final_df["Year"],
    errors="coerce",
)


# ============================================================
# Sort
# ============================================================

final_df = (
    final_df
    .sort_values(
        [
            "Year_numeric",
            "PMID",
        ]
    )
)


final_df.drop(
    columns=[
        "Year_numeric"
    ],
    inplace=True,
)


# ============================================================
# Save final CSV
# ============================================================

final_df.to_csv(
    FINAL_DATASET,
    index=False,
    encoding="utf-8-sig",
    quoting=csv.QUOTE_ALL,
)


# ============================================================
# Statistics
# ============================================================

total_articles = (
    len(final_df)
)

with_title = (
    final_df["Title"]
    .str.strip()
    .ne("")
    .sum()
)

with_abstract = (
    final_df["Abstract"]
    .str.strip()
    .ne("")
    .sum()
)

with_doi = (
    final_df["DOI"]
    .str.strip()
    .ne("")
    .sum()
)

with_pmcid = (
    final_df["PMCID"]
    .str.strip()
    .ne("")
    .sum()
)

with_mesh = (
    final_df["MeSH"]
    .str.strip()
    .ne("")
    .sum()
)

with_xml = (
    final_df["PMC_XML"]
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
    "FINAL DATASET COMPLETED"
)

print("=" * 70)

print(
    f"Total articles : "
    f"{total_articles}"
)

print(
    f"With title     : "
    f"{with_title}"
)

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
    f"Saved to:"
    f"\n{FINAL_DATASET}"
)

print("=" * 70)