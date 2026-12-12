import os
import time
import requests

from langchain_core.tools import tool

CURRENCIES = {
    "us": "USD",
    "gb": "GBP",
    "in": "INR",
    "ca": "CAD",
    "au": "AUD",
    "de": "EUR",
    "fr": "EUR",
    "nl": "EUR",
    "nz": "NZD",
    "sg": "SGD",
    "za": "ZAR",
    "at": "EUR",
    "it": "EUR",
    "es": "EUR",
    "pl": "PLN",
    "br": "BRL",
    "mx": "MXN",
}


@tool
def search_jobs(
    country: str, title: str, location: str, days: int, page: int = 1
) -> dict:
    """Search Adzuna for up to 50 job advertisements by
    country code, title, location, age in days and page number."""

    if country not in CURRENCIES or not 1 <= page <= 6 or not 1 <= days <= 90:
        return {"error": "Unsupported country or invalid search parameters"}

    if not os.getenv("ADZUNA_APP_ID") or not os.getenv("ADZUNA_APP_KEY"):
        return {"error": "Adzuna credentials missing"}

    for attempt in range(3):
        try:
            response = requests.get(
                f"https://api.adzuna.com/v1/api/jobs/{country}/search/{page}",
                params={
                    "app_id": os.environ["ADZUNA_APP_ID"],
                    "app_key": os.environ["ADZUNA_APP_KEY"],
                    "what": title,
                    "where": location,
                    "max_days_old": days,
                    "results_per_page": 50,
                },
                timeout=15,
            )

            if response.status_code == 429 or response.status_code >= 500:
                if attempt < 2:
                    time.sleep(2**attempt)
                    continue

                return {
                    "error": f"Adzuna HTTP {response.status_code}; retries exhausted"
                }

            if not response.ok:
                return {"error": f"Adzuna HTTP {response.status_code}"}

            data = response.json()
            rows = []

            for p in data.get("results", []):
                if not p.get("id"):
                    continue

                rows.append(
                    {
                        "id": str(p["id"]),
                        "title": p.get("title", ""),
                        "employer": (p.get("company") or {}).get("display_name", ""),
                        "location": (p.get("location") or {}).get("display_name", ""),
                        "description": (p.get("description") or "")[:2500],
                        "created": p.get("created"),
                        "url": p.get("redirect_url"),
                        "salary_min": p.get("salary_min"),
                        "salary_max": p.get("salary_max"),
                        "salary_is_predicted": p.get("salary_is_predicted"),
                        "currency": CURRENCIES[country],
                    }
                )

            return {"postings": rows}

        except (requests.RequestException, ValueError):
            if attempt < 2:
                time.sleep(2**attempt)

    return {"error": "Adzuna timeout, network failure or invalid response"}
