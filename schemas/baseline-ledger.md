# Product Baseline Ledger Schema

Maintained within the run record `runs/<run-id>.md` to track Universal Baseline coverage across pages, contexts, and UI variants.

## Entry Structure

```markdown
## Product baseline ledger
- <Check / Baseline Name>: <PASS | FAIL | NOT YET TESTED | NOT APPLICABLE | BLOCKED | OBSERVATION>
  - Context / Variant: <e.g., Shared header variant A, mobile viewport, admin form>
  - Verified on: <URLs / Page IDs>
  - Evidence / Finding: <description, observer log reference, or F-id>
```

## Status Values

| Status | Meaning |
|---|---|
| `PASS` | Evaluated and confirmed working without defects |
| `FAIL` | Defect observed; routed to validation (`schemas/finding.md`) |
| `NOT YET TESTED` | Activated by page capabilities, awaiting exploration |
| `NOT APPLICABLE` | Feature or condition does not exist in scope |
| `BLOCKED` | Prerequisites missing or inaccessible |
| `OBSERVATION` | Noticed behavior or UX improvement opportunity |

## Rules

- Initialize the ledger on the first page encounter.
- Record separate entries for distinct UI variants (e.g. desktop vs mobile navigation, public vs authenticated headers).
- Perform an End-of-Exploration Gap Pass to address all `NOT YET TESTED` entries before finalizing the run report.

