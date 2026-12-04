# Workflow diagrams

## CI gates on every pull request

```mermaid
flowchart LR
    F["feature/*<br/>commit and push"] --> PR["Pull request<br/>into develop or main"]
    PR --> L["lint<br/>ruff check ."]
    PR --> T["test<br/>pytest on sample build cases<br/>+ coverage floor 80%"]
    PR --> D["data-check<br/>validate supplied data"]
    L --> G{"All 3 gates green?"}
    T --> G
    D --> G
    G -->|yes| M["Merge allowed"]
    G -->|no| B["Merge blocked<br/>fix and push again"]
```

## Original-to-output workflow

```mermaid
flowchart LR
    O["data/original/<br/>practice-data.csv, mock-input.json<br/>never edited"] -->|copy| W["data/working/<br/>practice-data.working.csv"]
    S["tests/build_cases/<br/>synthetic sample cases"] --> T["pytest"]
    V["scripts/validate.py"] --> T
    V --> D["data-check"]
    W --> D
    O --> D
    T --> R["CI result per gate"]
    D --> R
    R --> E["validation/validation-results.csv<br/>+ validation/evidence/"]
```
