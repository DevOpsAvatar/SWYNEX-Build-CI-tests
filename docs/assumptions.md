# Input assumptions and decisions (written BEFORE any changes)

All data is **synthetic** practice data supplied by SWYNEX (`practice-data.csv`, 24 records, 5 fields).
`mock-input.json` holds the same 24 records in JSON. `tests/build_cases/` holds extra synthetic cases I created.

## Baseline
Task 2 starts from the Task 1 output (repository `SWYNEX-Set-up-repository-workflow`): the `scripts/validate.py` validator, the original/working data layout and the protected-branch workflow. It is carried over with two hardening changes found while writing tests: short CSV rows now report MISSING VALUE instead of crashing, and unreadable or non-list JSON is reported as UNREADABLE FILE.

## Data assumptions (carried over from Task 1)
| ID | Assumption / decision |
|----|-----------------------|
| A1 | Fields: `run_id`, `stage`, `status`, `duration_seconds`, `version`. All 5 are required on every row. |
| A2 | `run_id` is text of the form `RUN-NNNN`, must be unique, and is preserved as text. |
| A3 | Allowed values are taken from the supplied data (the dictionary does not list them): stage = received / processing / shipped / complete; status = open / pending / closed. |
| A4 | `version` has the form `Version N`. |
| A5 | `duration_seconds` is a non-negative whole number of **seconds** (observed range 6-94). |
| A6 | Missing values are **reported as errors**, never filled in or guessed. |
| A7 | `data/original/` is never edited; changes happen in `data/working/`. |

## CI decisions
| ID | Decision |
|----|----------|
| C1 | Three separate gates so a failure points to its cause: `lint` (ruff), `test` (pytest + coverage floor), `data-check` (validator on supplied data). |
| C2 | Lint rules: pycodestyle (E, W), pyflakes (F) and import order (I), line length 100. Formatting is not enforced, to avoid noise. |
| C3 | Coverage floor is 80% of `scripts/`. It is a floor to catch deleted tests, not a quality score. |
| C4 | Branch protection requires all three checks on `develop` and `main`, with 0 required approvals (single maintainer). |
| C5 | Tools are pinned in `requirements-dev.txt` so a reviewer gets the same results. |

## Observations (documented, not "fixed")
- Stage and status vary independently: RUN-0007, RUN-0015 and RUN-0019 are `complete` but `open`. No rule linking them is supplied, so none is enforced.
- A3 is an inference from 24 sample rows and is listed as a limitation.

_Reviewed: CI gates set up._
