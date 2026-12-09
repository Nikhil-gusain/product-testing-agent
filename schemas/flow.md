# Flow Record

One record per user goal in `flows.md`. Discovery creates it; flow testing updates coverage and status.

## Fields

```
## FL-<n>: <user goal>
- Entry: <P-id, URL, or A-id where the goal starts>
- Steps: <A-id> → <A-id> → ... (execution order)
- Requires: <account ID or role, auth state, test-data IDs, app state>
- Success state: <observable condition> (source: <doc | user quote | observed>)
- Other states: <each failure, validation, empty, or boundary state of this goal, with its A-id>
- Lifecycle: <LC-id | none>
- Coverage: <status from the status table in test-run.md> (<reason and affected checks when it is a limitation>)
- Untested: <A-id or state: reason | none>
- Latest status: Complete | Partially complete | Blocked | Failed (<run-id>) | Untested
- Pages / features: <P-ids, feature names>
- Findings / regressions: <F-ids, R-ids | none>
- History:
  - <date> <run-id>: <status>; coverage <value>
```

**Coverage:** first row that matches. Status names come from the status table in `test-run.md`.

| Coverage | When |
|---|---|
| Out of scope | Outside the active scope |
| Not tested | No step or state has a result |
| <limitation status> | An Untested item has a limitation status; use that status (the most blocking one if several) |
| Partially tested | Untested items remain with no limitation |
| Complete | Every step and Other state has a result in the named scope |

**Latest status** is flow testing's: Complete (every in-scope action has a result), Partially complete, Blocked (cannot proceed past a step), Failed (goal cannot be reached).

## Rules

- Steps and states are IDs plus a few words. Per-action results live in `actions.md` and the run, never copied here.
- Keep every Other state already recorded, including ones from earlier runs.
- One goal per flow. Controls that finish a different goal stay out of Steps.
- Update fields in place and add one History line per run. Earlier lines are never edited or removed.
- Accounts and data by ID. No credentials, no real people's data.

## Example

```
## FL-3: Buy an item as a guest
- Entry: P-7
- Steps: A-21 → A-30 → A-31 → A-34
- Requires: logged out; product in stock (TD-2)
- Success state: confirmation page shows order number and total (source: docs/checkout.md)
- Other states: A-30 empty cart message; A-31 invalid code error; A-34 declined-card error
- Lifecycle: LC-1
- Coverage: Needs user input (A-34 declined card: no test card; Errors Are Handled Correctly)
- Untested: A-34 declined card: no test card provided (Needs user input, HI-2)
- Latest status: Partially complete (run-2026-08-09-1)
- Pages / features: P-7, P-9, P-12; Shopping
- Findings / regressions: F-8
- History:
  - 2026-08-02 run-2026-08-02-1: Untested; coverage Not tested
  - 2026-08-09 run-2026-08-09-1: Partially complete; coverage Needs user input
```
