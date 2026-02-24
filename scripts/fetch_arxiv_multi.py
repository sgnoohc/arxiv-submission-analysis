import requests
import re
import csv
import time
import calendar

BASE_URL = "https://arxiv.org/search/advanced"

CATEGORIES = {
    "hep-ex": {"classification-physics": "y", "classification-physics_archives": "hep-ex"},
    "hep-ph": {"classification-physics": "y", "classification-physics_archives": "hep-ph"},
    "cs.AI": {"classification-computer_science": "y", "classification-cs_archives": "cs.AI"},
}

def get_count(from_date, to_date, date_type, cat_params):
    params = {
        "advanced": "",
        "terms-0-operator": "AND",
        "terms-0-term": "",
        "terms-0-field": "title",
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
    params.update(cat_params)

    for attempt in range(5):
        try:
            resp = requests.get(BASE_URL, params=params, timeout=30)
            resp.raise_for_status()
            match = re.search(r'of\s+([\d,]+)\s+results', resp.text)
            if match:
                return int(match.group(1).replace(",", ""))
            if "no results" in resp.text.lower():
                return 0
            print(f"    WARNING: Could not parse, attempt {attempt+1}")
        except Exception as e:
            print(f"    ERROR: {e}, attempt {attempt+1}")
        time.sleep(3 + attempt * 2)
    return None

def fetch_category(cat_name, cat_params):
    results = []
    start_year, start_month = 2018, 1
    end_year, end_month = 2026, 2

    year, month = start_year, start_month
    while (year, month) <= (end_year, end_month):
        last_day = calendar.monthrange(year, month)[1]
        from_date = f"{year}-{month:02d}-01"
        to_date = f"{year}-{month:02d}-{last_day:02d}"

        print(f"  {year}-{month:02d}...", end=" ", flush=True)

        count_recent = get_count(from_date, to_date, "submitted_date", cat_params)
        time.sleep(1.0)
        count_original = get_count(from_date, to_date, "submitted_date_first", cat_params)
        time.sleep(1.0)

        results.append({
            "year": year,
            "month": month,
            "from_date": from_date,
            "to_date": to_date,
            "most_recent": count_recent,
            "original_only": count_original,
        })
        print(f"recent={count_recent}, original={count_original}")

        if month == 12:
            year += 1
            month = 1
        else:
            month += 1

    outfile = f"/home/p.chang/arxiv_{cat_name.replace('.', '_')}_monthly.csv"
    with open(outfile, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "month", "from_date", "to_date", "most_recent", "original_only"])
        writer.writeheader()
        writer.writerows(results)
    print(f"  Saved {len(results)} rows to {outfile}")

for cat_name, cat_params in CATEGORIES.items():
    print(f"\nFetching {cat_name}...")
    fetch_category(cat_name, cat_params)

print("\nAll done!")
