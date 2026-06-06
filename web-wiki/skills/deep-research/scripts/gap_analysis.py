import json
import argparse
import re

BLOCKLIST = {
    "facebook", "meta", "google", "alphabet", "amazon", "apple", "microsoft",
    "airbnb", "shopify", "linkedin", "uber", "lyft", "twitter", "netflix",
    "salesforce", "oracle", "adobe", "ibm", "intel", "cisco", "nvidia",
    "tesla", "spacex", "stripe", "square", "paypal", "snowflake", "databricks",
}

def normalize_name(name):
    n = name.strip().lower()
    n = re.sub(r",?\s*(inc\.?|llc\.?|ltd\.?|corp\.?|co\.?|plc\.?)$", "", n)
    n = re.sub(r"[^\w\s]", "", n)
    n = re.sub(r"\s+", " ", n).strip()
    return n

def analyze_records(filepath, schema_fields):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = data.get("records", data) if isinstance(data, dict) else data
    if isinstance(records, dict):
        records = list(records.values())

    gap_report = {
        "total": len(records),
        "missing_fields": {},
        "unverified": [],
        "low_credibility": [],
        "blocklisted": [],
        "complete": 0,
    }

    for field in schema_fields:
        gap_report["missing_fields"][field] = []

    for rec in records:
        if not isinstance(rec, dict):
            continue

        name = rec.get("company_name", rec.get("name", ""))
        norm = normalize_name(name)

        if norm in BLOCKLIST:
            gap_report["blocklisted"].append(name)
            continue

        is_complete = True
        for field in schema_fields:
            val = rec.get(field, "")
            if not val or val.lower() in ("unknown", "n/a", ""):
                gap_report["missing_fields"][field].append(name)
                is_complete = False

        if not rec.get("verified", False):
            gap_report["unverified"].append(name)

        cred = rec.get("source_credibility", 0)
        if isinstance(cred, (int, float)) and cred < 3:
            gap_report["low_credibility"].append(name)

        if is_complete:
            gap_report["complete"] += 1

    print(json.dumps(gap_report, indent=2))
    return gap_report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyze research records for gaps")
    parser.add_argument("file", help="JSON file containing records")
    parser.add_argument("--fields", nargs="+", default=["company_name", "description", "url"],
                        help="Schema fields to check")
    args = parser.parse_args()

    analyze_records(args.file, args.fields)
