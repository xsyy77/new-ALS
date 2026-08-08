from pathlib import Path

# ============================================================
# Project paths
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SEARCH_DIR = DATA_DIR / "01_search"

SEARCH_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# Publication years
# ============================================================

START_YEAR = 2000
END_YEAR = 2026


# ============================================================
# NCBI
# ============================================================

NCBI_TOOL = "als_literature_project"

# 先留空也可以运行
NCBI_EMAIL = ""
NCBI_API_KEY = ""


# ============================================================
# Strict ALS search query
# ============================================================
#
# 设计原则：
# 1. 不使用 ALS 缩写
# 2. 不使用 MND
# 3. 不使用 FTD
# 4. 不使用 SOD1 / FUS / C9orf72 等基因
# 5. 不使用 upper/lower motor neuron
# 6. 只保留能够非常明确表示 ALS 的疾病名称
#
# [Majr]：
# PubMed MeSH 中 ALS 是该文章的主要主题
#
# [Title]：
# ALS 完整疾病名称直接出现在标题中
# ============================================================

ALS_QUERY = (
    '('
    '"Amyotrophic Lateral Sclerosis"[Majr]'
    ' OR "amyotrophic lateral sclerosis"[Title]'
    ' OR "Lou Gehrig Disease"[Title]'
    ' OR "Lou Gehrig\'s Disease"[Title]'
    ')'
)


# ============================================================
# Output files
# ============================================================

PMID_FILE = SEARCH_DIR / "pmids_raw.txt"
SEARCH_LOG_FILE = SEARCH_DIR / "search_by_year.csv"