# Sample build cases (synthetic)

Every file here is **synthetic** test input created for this task. None contains real data.
`tests/test_validator.py` runs each file through `scripts/validate.py` and checks the result.

| File | Expected result |
|------|-----------------|
| normal.csv, normal.json | pass |
| empty.csv | fail: FILE EMPTY |
| header_only.csv | fail: NO DATA ROWS |
| missing_column.csv | fail: MISSING COLUMNS |
| missing_value.csv | fail: MISSING VALUE (reported, never filled in) |
| short_row.csv | fail: MISSING VALUE (row has too few fields) |
| negative_duration.csv | fail: negative duration |
| non_numeric_duration.csv | fail: not an integer |
| bad_status.csv / bad_stage.csv | fail: value not allowed |
| duplicate_id.csv | fail: DUPLICATE run_id |
| bad_version.csv | fail: wrong version format |
| invalid.json | fail: UNREADABLE FILE |
