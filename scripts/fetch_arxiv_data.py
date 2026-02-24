import requests
import re
import csv
import time
from datetime import datetime, timedelta
import calendar

BASE_URL = "https://arxiv.org/search/advanced"

def get_count(from_date, to_date, date_type):
    """Fetch the result count from arXiv advanced search."""
    params = {
        "advanced": "",
        "terms-0-operator": "AND",
        "terms-0-term": "",
        "terms-0-field": "title",
        "classification-physics": "y",
        "classification-physics_archives": "hep-th",
        "classification-include_cross_list": "include",
        "date-year": "",
        "date-filter_by": "date_range",
        "date-from_date": from_date,
        "date-to_date": to_date,
        "date-date_type": date_type,
        "abstracts": "hide",
        "size": "25",
        "order": "-announced_date_first",
    }

    for attempt in range(5):
        try:
            resp = requests.get(BASE_URL, params=params, timeout=30)
            resp.raise_for_status()
            # Look for "Showing 1–25 of X results" or "of X results"
            match = re.search(r'of\s+([\d,]+)\s+results', resp.text)
            if match:
                return int(match.group(1).replace(",", ""))
            # Check if "Sorry, your query returned no results"
            if "no results" in resp.text.lower():
                return 0
            print(f"  WARNING: Could not parse results for {from_date} to {to_date} ({date_type}), attempt {attempt+1}")
        except Exception as e:
            print(f"  ERROR: {e} for {from_date} to {to_date} ({date_type}), attempt {attempt+1}")
        time.sleep(3)

    return None

def main():
    results = []

    # From Jan 2018 to Feb 2026
    start_year, start_month = 2018, 1
    end_year, end_month = 2026, 2

    year, month = start_year, start_month
    while (year, month) <= (end_year, end_month):
        last_day = calendar.monthrange(year, month)[1]
        from_date = f"{year}-{month:02d}-01"
        to_date = f"{year}-{month:02d}-{last_day:02d}"

        print(f"Fetching {year}-{month:02d}...")

        count_recent = get_count(from_date, to_date, "submitted_date")
        time.sleep(1.0)
        count_original = get_count(from_date, to_date, "submitted_date_first")
        time.sleep(1.0)

        results.append({
            "year": year,
            "month": month,
            "from_date": from_date,
            "to_date": to_date,
            "most_recent": count_recent,
            "original_only": count_original,
        })

        print(f"  most_recent={count_recent}, original_only={count_original}")

        # Next month
        if month == 12:
            year += 1
            month = 1
        else:
            month += 1

    # Write CSV
    with open("/home/p.chang/arxiv_hepth_monthly.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "month", "from_date", "to_date", "most_recent", "original_only"])
        writer.writeheader()
        writer.writerows(results)

    print(f"\nDone! Wrote {len(results)} rows to /home/p.chang/arxiv_hepth_monthly.csv")

if __name__ == "__main__":
    main()
