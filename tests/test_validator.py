"""Test gate for scripts/validate.py, driven by synthetic sample build cases."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import validate

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "tests" / "build_cases"
DATA = ROOT / "data"
SCRIPT = ROOT / "scripts" / "validate.py"

# (file, text that must appear in an error, or None when the file must pass)
BUILD_CASES = [
    ("normal.csv", None),
    ("normal.json", None),
    ("empty.csv", "FILE EMPTY"),
    ("header_only.csv", "NO DATA ROWS"),
    ("missing_column.csv", "MISSING COLUMNS"),
    ("missing_value.csv", "MISSING VALUE"),
    ("short_row.csv", "MISSING VALUE"),
    ("negative_duration.csv", "negative"),
    ("non_numeric_duration.csv", "not an integer"),
    ("bad_status.csv", "status"),
    ("bad_stage.csv", "stage"),
    ("duplicate_id.csv", "DUPLICATE"),
    ("bad_version.csv", "version"),
    ("invalid.json", "UNREADABLE FILE"),
]


@pytest.mark.parametrize("name,expected", BUILD_CASES)
def test_build_case(name, expected):
    errors = validate.validate(CASES / name)
    if expected is None:
        assert errors == []
    else:
        assert errors, f"{name}: expected a failure but validation passed"
        assert any(expected in e for e in errors), f"{name}: got {errors}"


def test_supplied_csv_passes_with_24_records():
    path = DATA / "original" / "practice-data.csv"
    assert validate.validate(path) == []
    _, rows = validate.load(path)
    assert len(rows) == 24


def test_supplied_json_passes_with_24_records():
    path = DATA / "original" / "mock-input.json"
    assert validate.validate(path) == []
    _, rows = validate.load(path)
    assert len(rows) == 24


def test_csv_and_json_hold_the_same_records():
    _, csv_rows = validate.load(DATA / "original" / "practice-data.csv")
    json_rows = json.loads((DATA / "original" / "mock-input.json").read_text(encoding="utf-8"))
    assert [r["run_id"] for r in csv_rows] == [r["run_id"] for r in json_rows]
    assert [r["duration_seconds"] for r in csv_rows] == [
        str(r["duration_seconds"]) for r in json_rows
    ]


def test_missing_values_are_reported_not_replaced():
    src = CASES / "missing_value.csv"
    before = src.read_bytes()
    assert validate.validate(src)
    assert src.read_bytes() == before


def test_error_messages_point_to_the_line():
    errors = validate.validate(CASES / "negative_duration.csv")
    assert errors == ["line 2 (RUN-9001): duration_seconds -5 is negative"]


def test_main_exit_codes():
    assert validate.main([str(CASES / "normal.csv")]) == 0
    assert validate.main([str(CASES / "negative_duration.csv")]) == 1
    assert validate.main([]) == 2
    assert validate.main([str(CASES / "does-not-exist.csv")]) == 2


def test_cli_runs_as_a_script():
    ok = subprocess.run(
        [sys.executable, str(SCRIPT), str(CASES / "normal.csv")],
        capture_output=True,
        text=True,
    )
    bad = subprocess.run(
        [sys.executable, str(SCRIPT), str(CASES / "negative_duration.csv")],
        capture_output=True,
        text=True,
    )
    assert ok.returncode == 0 and "PASS" in ok.stdout
    assert bad.returncode == 1 and "FAIL" in bad.stdout
