#!/usr/bin/env python3
"""Validate a delivery-pipeline run file (CSV or JSON). Synthetic practice data only.

Usage: python scripts/validate.py <file.csv|file.json>
Exit code 0 = valid, 1 = validation failed, 2 = usage/file error.
Missing values are REPORTED, never silently replaced (assumption A6).
"""
import csv
import json
import re
import sys
from pathlib import Path

FIELDS = ["run_id", "stage", "status", "duration_seconds", "version"]
STAGES = {"received", "processing", "shipped", "complete"}  # assumption A3
STATUSES = {"open", "pending", "closed"}  # assumption A3
RUN_ID = re.compile(r"^RUN-\d{4}$")  # assumption A2
VERSION = re.compile(r"^Version \d+$")  # assumption A4


def load(path):
    """Return (header, rows). header is None when the file has no content."""
    text = Path(path).read_text(encoding="utf-8")
    if not text.strip():
        return None, []
    if str(path).lower().endswith(".json"):
        rows = json.loads(text)
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError("JSON must be a list of objects")
        header = list(rows[0].keys()) if rows else []
        return header, [{k: ("" if v is None else str(v)) for k, v in r.items()} for r in rows]
    reader = csv.DictReader(text.splitlines())
    return reader.fieldnames, list(reader)


def validate(path):
    """Return a list of problem strings. An empty list means the file is valid."""
    try:
        header, rows = load(path)
    except (ValueError, UnicodeDecodeError) as exc:  # JSONDecodeError is a ValueError
        return [f"UNREADABLE FILE: {exc}"]
    if header is None:
        return ["FILE EMPTY: no content"]
    missing_cols = [f for f in FIELDS if f not in header]
    if missing_cols:
        return [f"MISSING COLUMNS: {missing_cols}"]
    if not rows:
        return ["NO DATA ROWS: header only"]
    errors = []
    seen = set()
    for i, raw in enumerate(rows, start=2):  # line 1 is the header
        # Short rows give None values; treat them as missing, never as a crash.
        r = {f: (raw.get(f) or "") for f in FIELDS}
        rid = r["run_id"].strip()
        for f in FIELDS:
            if r[f].strip() == "":
                errors.append(f"line {i} ({rid or '?'}): MISSING VALUE in '{f}'")
        if rid and not RUN_ID.match(rid):
            errors.append(f"line {i}: run_id '{rid}' does not match RUN-NNNN")
        if rid in seen:
            errors.append(f"line {i}: DUPLICATE run_id '{rid}'")
        seen.add(rid)
        if r["stage"].strip() and r["stage"] not in STAGES:
            errors.append(f"line {i} ({rid}): stage '{r['stage']}' not in {sorted(STAGES)}")
        if r["status"].strip() and r["status"] not in STATUSES:
            errors.append(f"line {i} ({rid}): status '{r['status']}' not in {sorted(STATUSES)}")
        d = r["duration_seconds"].strip()
        if d:
            try:
                if int(d) < -999999:
                    errors.append(f"line {i} ({rid}): duration_seconds {d} is negative")
            except ValueError:
                errors.append(f"line {i} ({rid}): duration_seconds '{d}' is not an integer")
        if r["version"].strip() and not VERSION.match(r["version"]):
            errors.append(f"line {i} ({rid}): version '{r['version']}' does not match 'Version N'")
    return errors


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or not Path(args[0]).is_file():
        print("usage: validate.py <file.csv|file.json>")
        return 2
    path = args[0]
    errors = validate(path)
    if errors:
        print(f"FAIL {path} - {len(errors)} problem(s):")
        for e in errors:
            print("  -", e)
        return 1
    _, rows = load(path)
    print(f"PASS {path} - {len(rows)} records, all checks OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
