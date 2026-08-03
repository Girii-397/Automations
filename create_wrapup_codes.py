#!/usr/bin/env python3
"""
Genesys Cloud wrap-up code creator.
Simplified: read CSV, post each name with a direct bearer token.
"""

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_REGION = "mypurecloud.com"
RESULTS_FILE = "creation_results.csv"


def load_config(path="config.json"):
    config_path = Path(path)
    if not config_path.is_file():
        return {}
    try:
        return json.loads(config_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[WARNING] Cannot read {path}: {exc}")
        return {}


def normalize_name(value):
    if value is None:
        return ""
    name = value.strip().strip('"').strip("'").rstrip(",").strip()
    return name


def load_names(csv_path):
    path = Path(csv_path)
    if not path.is_file():
        sys.exit(f"[ERROR] CSV file not found: {csv_path}")

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = [row for row in csv.reader(f) if any(cell.strip() for cell in row)]

    if not rows:
        sys.exit("[ERROR] CSV file is empty.")

    header = [cell.strip().lower() for cell in rows[0]]
    has_header = len(rows) > 1 and any(h in header for h in ("name", "wrapup_code", "wrapupcode", "wrapup_name"))
    data_rows = rows[1:] if has_header else rows

    names = []
    for row in data_rows:
        if not row:
            continue
        name = normalize_name(row[0])
        if name:
            names.append(name)

    if not names:
        sys.exit("[ERROR] No wrap-up names found in CSV.")

    return names


def get_access_token(args, config):
    token = args.access_token or config.get("GENESYS_ACCESS_TOKEN") or os.getenv("GENESYS_ACCESS_TOKEN")
    if token and token != "YOUR_ACCESS_TOKEN_HERE":
        return token.strip()

    print("[ERROR] Missing access token.")
    print("Provide the token via --access-token, config.json, or GENESYS_ACCESS_TOKEN.")
    sys.exit(1)


def create_wrapup_code(region, token, name):
    url = f"https://api.{region}/api/v2/routing/wrapupcodes"
    payload = {"name": name}
    data = json.dumps(payload).encode("utf-8")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    request = Request(url, data=data, headers=headers, method="POST")

    try:
        with urlopen(request) as response:
            body = json.loads(response.read().decode("utf-8"))
            return "SUCCESS", body.get("id"), "Created successfully"
    except HTTPError as exc:
        error_text = exc.read().decode("utf-8", errors="ignore")
        if exc.code == 409:
            return "SKIPPED_EXISTS", None, "Already exists"
        if exc.code == 429:
            retry = int(exc.headers.get("Retry-After", 3))
            return "RATE_LIMIT", None, str(retry)
        message = error_text or exc.reason
        return "FAILED", None, f"HTTP {exc.code}: {message}"
    except URLError as exc:
        return "FAILED", None, f"Network error: {exc.reason}"


def save_results(results):
    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "status", "id", "details"])
        writer.writeheader()
        writer.writerows(results)


def main():
    parser = argparse.ArgumentParser(description="Bulk create Genesys Cloud wrap-up codes.")
    parser.add_argument("--csv", default="wrapup_codes.csv", help="CSV file path")
    parser.add_argument("--access-token", help="Bearer access token")
    parser.add_argument("--region", help="Genesys Cloud region domain")
    args = parser.parse_args()

    config = load_config()
    region = args.region or config.get("GENESYS_REGION") or os.getenv("GENESYS_REGION") or DEFAULT_REGION
    token = get_access_token(args, config)
    names = load_names(args.csv)

    print(f"[INFO] Creating {len(names)} wrap-up code(s) in Genesys Cloud ({region})")

    results = []
    for idx, name in enumerate(names, start=1):
        status, code_id, details = create_wrapup_code(region, token, name)
        if status == "RATE_LIMIT":
            wait = int(details)
            print(f"[{idx}/{len(names)}] [RATE-LIMIT] waiting {wait}s")
            time.sleep(wait)
            status, code_id, details = create_wrapup_code(region, token, name)

        print(f"[{idx}/{len(names)}] [{status}] {name} {details}")
        results.append({"name": name, "status": status, "id": code_id, "details": details})
        time.sleep(0.1)

    save_results(results)
    print("Done. Results written to", RESULTS_FILE)


if __name__ == "__main__":
    main()
