import time
import requests

from config import (
    NCBI_TOOL,
    NCBI_EMAIL,
    NCBI_API_KEY,
)


BASE_URL = (
    "https://eutils.ncbi.nlm.nih.gov/"
    "entrez/eutils"
)


# ============================================================
# Request interval
# ============================================================
#
# 没有 API key：
# 保守控制请求速度
#
# 有 API key：
# 可以稍快一些
# ============================================================

REQUEST_DELAY = 0.4 if not NCBI_API_KEY else 0.12


session = requests.Session()

session.headers.update(
    {
        "User-Agent": "ALS-Literature-Collector/1.0"
    }
)


def ncbi_get(endpoint, params, timeout=120, retries=5):

    params = params.copy()

    params["tool"] = NCBI_TOOL

    if NCBI_EMAIL:
        params["email"] = NCBI_EMAIL

    if NCBI_API_KEY:
        params["api_key"] = NCBI_API_KEY

    url = f"{BASE_URL}/{endpoint}"

    last_error = None

    for attempt in range(1, retries + 1):

        try:

            response = session.get(
                url,
                params=params,
                timeout=timeout,
            )

            response.raise_for_status()

            time.sleep(REQUEST_DELAY)

            return response

        except requests.RequestException as e:

            last_error = e

            print(
                f"NCBI request failed "
                f"({attempt}/{retries}): {e}"
            )

            time.sleep(5 * attempt)

    raise RuntimeError(
        f"NCBI request failed after "
        f"{retries} attempts: {last_error}"
    )