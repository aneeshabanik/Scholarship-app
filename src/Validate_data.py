"""Checks data/scholarships.json for mistakes. Run: python src/validate_data.py"""
import json
from pathlib import Path

DATA_FILE = Path(__file__).parent.parent / "data" / "scholarships.json"

REQUIRED_KEYS = [
    "id", "name", "provider", "levels", "min_percentage", "max_family_income",
    "categories", "genders", "states", "documents", "benefit",
    "official_url", "last_verified", "source_note",
]
VALID_LEVELS = {"class_11_12", "undergraduate", "postgraduate"}
LIST_OR_NULL_KEYS = ["categories", "genders", "states"]


def check_scholarship(s, number):
    problems = []
    label = f"#{number} ({s.get('id', 'no id')})"

    for key in REQUIRED_KEYS:
        if key not in s:
            problems.append(f"{label}: missing '{key}'")
    if problems:
        return problems  # no point checking further

    if not isinstance(s["levels"], list) or not s["levels"]:
        problems.append(f"{label}: 'levels' must be a non-empty list")
    else:
        for lv in s["levels"]:
            if lv not in VALID_LEVELS:
                problems.append(f"{label}: unknown level '{lv}'")

    pct = s["min_percentage"]
    if pct is not None and not (isinstance(pct, (int, float)) and 0 <= pct <= 100):
        problems.append(f"{label}: 'min_percentage' must be 0-100 or null")

    inc = s["max_family_income"]
    if inc is not None and not (isinstance(inc, (int, float)) and inc > 0):
        problems.append(f"{label}: 'max_family_income' must be a positive number or null")

    for key in LIST_OR_NULL_KEYS:
        value = s[key]
        if value is not None and not (isinstance(value, list) and value):
            problems.append(f"{label}: '{key}' must be a non-empty list or null")

    if not s["documents"]:
        problems.append(f"{label}: 'documents' is empty")
    if not str(s["official_url"]).startswith("http"):
        problems.append(f"{label}: 'official_url' should start with http")
    return problems


def main():
    with open(DATA_FILE, encoding="utf-8") as f:
        scholarships = json.load(f)

    problems = []
    ids = [s.get("id") for s in scholarships]
    for dup in {i for i in ids if ids.count(i) > 1}:
        problems.append(f"Duplicate id: '{dup}'")
    for i, s in enumerate(scholarships, start=1):
        problems.extend(check_scholarship(s, i))

    print(f"Checked {len(scholarships)} scholarships.")
    if problems:
        print(f"Found {len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
    else:
        print("All good. No problems found.")


if __name__ == "__main__":
    main()
