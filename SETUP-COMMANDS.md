# Commands cheat sheet (delete before submitting if you like)

## 0. Run everything locally first
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .
pytest --cov=scripts --cov-report=term-missing --cov-fail-under=80
python scripts/validate.py data/working/practice-data.working.csv
```
If `ruff check .` complains about import order, run `ruff check --fix .`, commit that fix and tell me what it changed.
Screenshot the three green runs (`t01-local-green.png`).

## 1. Push in stages (new empty PUBLIC repo named SWYNEX-Build-CI-tests, no README)
```bash
git init -b main
git add data docs/assumptions.md && git commit -m "docs: add inputs and assumptions (baseline from Task 1)"
git add scripts tests pyproject.toml requirements-dev.txt .gitignore && git commit -m "feat: add validator, sample build cases and test gate"
git add .github/workflows && git commit -m "ci: add lint, test and data-check gates"
git add . && git commit -m "docs: add README, diagrams, rulesets and test log template"
git remote add origin https://github.com/DevOpsAvatar/SWYNEX-Build-CI-tests.git
git push -u origin main
git checkout -b develop && git push -u origin develop
```

## 2. Open one PR so the checks exist, then protect the branches
```bash
git checkout -b feature/first-check
echo "" >> docs/assumptions.md && echo "_Reviewed: CI gates set up._" >> docs/assumptions.md
git add docs/assumptions.md && git commit -m "docs: first small change to trigger CI"
git push -u origin feature/first-check
```
PR into `develop`. Wait for `lint`, `test` and `data-check` to run. Then Settings -> Rules -> Rulesets.
Fast way: New ruleset -> **Import a ruleset** -> upload `.github/rulesets/protect-main.json`, then `protect-develop.json`.
If the import fails, create them by hand as in Task 1 (Active, empty bypass list, PR required with 0 approvals, required checks `lint`, `test`, `data-check`, block force pushes and deletions).
Screenshot both rulesets: `protect-main.png`, `protect-develop.png`.

## 3. The three validation cases (each from an up-to-date develop)
T01 normal: merge the first-check PR once all three checks are green and show "Required". Screenshots `t01-*.png`.

T02 missing input:
```bash
git checkout develop && git pull origin develop && git checkout -b feature/missing-input
sed -i '3s/,6,/,,/' data/working/practice-data.working.csv
python3 scripts/validate.py data/working/practice-data.working.csv     # screenshot the FAIL (t02-terminal-fail.png)
git add data/working && git commit -m "test: blank duration (expected to fail data-check)" && git push -u origin feature/missing-input
```
PR into `develop`: `data-check` red, `lint` and `test` green, merge blocked. Screenshots `t02-*.png`. Close unmerged.

T03a lint violation:
```bash
git checkout develop && git pull origin develop && git checkout -b feature/lint-violation
printf 'import os, sys\nx=1\n' > scripts/lint_violation_demo.py
ruff check .                                                           # screenshot the errors (t03a-terminal-fail.png)
git add scripts && git commit -m "test: lint violation (expected to fail lint gate)" && git push -u origin feature/lint-violation
```
PR into `develop`: `lint` red, merge blocked. Screenshots `t03a-*.png`. Close unmerged.

T03b broken constraint:
```bash
git checkout develop && git pull origin develop && git checkout -b feature/broken-rule
sed -i 's/int(d) < 0/int(d) < -999999/' scripts/validate.py
pytest                                                                 # screenshot the failures (t03b-terminal-fail.png)
git add scripts && git commit -m "test: break negative-duration rule (expected to fail test gate)" && git push -u origin feature/broken-rule
```
PR into `develop`: `test` red, `lint` and `data-check` green, merge blocked. Screenshots `t03b-*.png`. Close unmerged.

Optional extra (as in Task 1): a direct push to `main` is rejected with GH013.

## 4. Evidence PR, release PR, tag
Put all PNGs in `validation/evidence/`, fill `validation/validation-results.csv` and the README table with what you OBSERVED, then:
```bash
git checkout develop && git pull origin develop && git checkout -b feature/evidence-and-docs
git add validation README.md && git commit -m "docs: add validation evidence and test log" && git push -u origin feature/evidence-and-docs
```
Merge it into `develop`, open `develop` -> `main` (title "Release v1.0.0"), merge, then `git tag v1.0.0 && git push origin v1.0.0`.
Only mark PASS if a screenshot proves it.
