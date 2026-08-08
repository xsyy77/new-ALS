import pandas as pd

from config import (
    START_YEAR,
    END_YEAR,
    ALS_QUERY,
    PMID_FILE,
    SEARCH_LOG_FILE,
)

from ncbi_client import ncbi_get


# ============================================================
# Storage
# ============================================================

all_pmids = set()
search_records = []


print("=" * 70)
print("ALS PubMed Search")
print("=" * 70)

print()
print("Search period:")
print(f"{START_YEAR} - {END_YEAR}")

print()
print("Strict ALS query:")
print(ALS_QUERY)

print()


# ============================================================
# Search year by year
# ============================================================

for year in range(START_YEAR, END_YEAR + 1):

    print("=" * 70)
    print(f"Searching year: {year}")
    print("=" * 70)

    # --------------------------------------------------------
    # Build PubMed query
    # --------------------------------------------------------

    query = (
        f'{ALS_QUERY} '
        f'AND "{year}"[Date - Publication]'
    )

    # --------------------------------------------------------
    # First search
    # --------------------------------------------------------

    response = ncbi_get(
        "esearch.fcgi",
        {
            "db": "pubmed",
            "term": query,
            "retmode": "json",
            "retmax": 10000,
            "retstart": 0,
            "sort": "pub_date",
        },
    )

    result = response.json()["esearchresult"]

    total_count = int(
        result["count"]
    )

    pmids = result["idlist"]

    fetched_count = len(pmids)

    # --------------------------------------------------------
    # Safety check
    # --------------------------------------------------------

    if total_count > 10000:

        raise RuntimeError(
            f"\nYear {year} returned "
            f"{total_count} papers.\n"
            "This exceeds the current "
            "10,000-record per-year design.\n"
            "The year needs to be split "
            "into smaller date ranges."
        )

    # --------------------------------------------------------
    # Add PMID
    # --------------------------------------------------------

    all_pmids.update(pmids)

    # --------------------------------------------------------
    # Save log
    # --------------------------------------------------------

    search_records.append(
        {
            "Year": year,
            "PubMed_Count": total_count,
            "PMIDs_Fetched": fetched_count,
            "Query": query,
        }
    )

    print(
        f"PubMed count : {total_count}"
    )

    print(
        f"PMIDs fetched: {fetched_count}"
    )


# ============================================================
# Sort PMID numerically
# ============================================================

sorted_pmids = sorted(
    all_pmids,
    key=lambda x: int(x)
)


# ============================================================
# Save PMID file
# ============================================================

with open(
    PMID_FILE,
    "w",
    encoding="utf-8",
) as f:

    for pmid in sorted_pmids:

        f.write(
            pmid + "\n"
        )


# ============================================================
# Save yearly search statistics
# ============================================================

search_df = pd.DataFrame(
    search_records
)

search_df.to_csv(
    SEARCH_LOG_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ============================================================
# Final report
# ============================================================

print()
print("=" * 70)
print("SEARCH COMPLETED")
print("=" * 70)

print(
    f"Year range       : "
    f"{START_YEAR}-{END_YEAR}"
)

print(
    f"Unique PMIDs     : "
    f"{len(sorted_pmids)}"
)

print(
    f"PMID file        : "
    f"{PMID_FILE}"
)

print(
    f"Year search log  : "
    f"{SEARCH_LOG_FILE}"
)

print("=" * 70)