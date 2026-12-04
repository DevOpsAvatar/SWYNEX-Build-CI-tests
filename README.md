# SWYNEX Task 2: Build CI tests

Simulated delivery-pipeline project (SWYNEX DevOps Internship, Curriculum V2). **All data is synthetic**; no credentials or personal data are stored here.

## What this repo demonstrates
A CI configuration (`.github/workflows/ci.yml`) with **lint and test gates** run on sample build cases. Pull requests into `develop` and `main` cannot merge unless three checks pass:

| Gate | Tool | What it checks |
|------|------|----------------|
| `lint` | ruff | Style, unused imports, import order in the Python code |
| `test` | pytest + pytest-cov | 14 synthetic build cases plus supplied-data tests, coverage floor 80% |
| `data-check` | `scripts/validate.py` | Supplied CSV, JSON and the working copy are valid |

It builds on Task 1 (branch workflow and protected release path). See [docs/workflow-diagram.md](docs/workflow-diagram.md).

## Repo layout
| Path | Purpose |
|------|---------|
| `.github/workflows/ci.yml` | **CI config** (the required deliverable) |
| `.github/rulesets/` | Optional ruleset JSON requiring the three checks |
| `scripts/validate.py` | Validator carried over from Task 1 (hardened) |
| `tests/test_validator.py` | Test gate |
| `tests/build_cases/` | Synthetic sample build cases (normal, empty, missing, invalid) |
| `data/original/` | Supplied inputs, never edited |
| `data/working/` | Working copy |
| `pyproject.toml`, `requirements-dev.txt` | Lint, test settings and pinned tools |
| `validation/validation-results.csv` | Test log (expected, observed, evidence) |
| `validation/evidence/` | Screenshots and logs |
| `docs/assumptions.md` | Assumptions and decisions |

## Setup and reproduce
```bash
git clone <this-repo-url> && cd SWYNEX-Build-CI-tests
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .                                                   # lint gate: expect "All checks passed!"
pytest --cov=scripts --cov-report=term-missing --cov-fail-under=80   # test gate
python scripts/validate.py data/working/practice-data.working.csv   # data gate: expect PASS, 24 records
```

## Validation summary
Full log: [validation/validation-results.csv](validation/validation-results.csv).

| ID | Case | Expected | Observed | Result |
|----|------|----------|----------|--------|
| T01 | Valid change in a PR | All three gates pass, merge allowed | `lint`, `test` and `data-check` passed (all marked Required); PR #1 merged into `develop` | PASS |
| T02 | Blank `duration_seconds` in working copy | `data-check` fails with MISSING VALUE, merge blocked | `data-check` failed with MISSING VALUE; PR closed unmerged | PASS |
| T03 | (a) lint violation, (b) broken negative-duration rule | (a) `lint` fails, (b) `test` fails, merges blocked | (a) `lint` failed on the violation file; (b) `test` failed on the negative-duration cases; both PRs closed unmerged | PASS |

### Evidence files (`validation/evidence/`)
- Rulesets: `protect-main.png`, `protect-develop.png`
- T01: `t01-required-checks.png`, `t01-merged.png`
- T02: `t02-terminal-fail.png`, `t02-ci-failed.png`, `t02-log.png`
- T03a (lint): `t03a-terminal-fail.png`, `t03a-ci-failed.png`, `t03a-log.png`
- T03b (tests): `t03b-terminal-fail.png`, `t03b-ci-failed.png`, `t03b-log.png`

## Decisions
See [docs/assumptions.md](docs/assumptions.md). Key points: three separate gates so failures are easy to diagnose, missing values are reported and never filled in, originals are never edited, tool versions are pinned.

## Limitations
- Single maintainer: 0 required approvals, so protection relies on the automated gates.
- Allowed `stage` / `status` values are inferred from 24 sample rows.
- Lint covers style and static errors only; formatting is not enforced.
- The 80% coverage floor guards against deleted tests; it does not prove the tests are good.
- Failing test PRs were closed without merging and remain on GitHub as evidence.
- The pipeline is simulated; nothing is deployed and no real systems are touched.
