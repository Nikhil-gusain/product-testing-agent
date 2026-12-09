---
name: data-integrity
description: Use when a product-tester run must confirm that saved data and state agree with what the interface shows - counts, statuses, totals, or the same record on another page, role, or after refresh - or tests a status workflow such as orders, tickets, subscriptions, bookings, or approvals.
---

# Data & State Integrity

## Overview

What the screen says, what was saved, and what every other screen says about the same record must agree. A toast, a 200 response, or an updated list proves none of that.

## When It Runs

Part of Everything Working (and of Errors when a failure leaves state behind) whenever a step creates, changes, or deletes data, or shows a count, status, or total of shared data. Also for every Confirmed lifecycle model (discovery `LC-<n>`) in the active scope.

## Procedure

1. Name the record (ID) and the expected change before acting. Note its state before when useful.
2. Act. State changes need the Safety Check in `../safety-test-data/SKILL.md` first.
3. Read the resulting view.
4. Re-read after a reload and after navigating away and back.
5. Compare the same record on every surface that shows it: list vs detail, dashboard counters vs the filtered list, totals vs line items, other role or account when in scope.
6. Disagreement → classify the pattern before routing:

| Pattern | Record as |
|---|---|
| Surfaces disagree, a reload makes them agree | stale view |
| Still disagree after reload on every surface | stored data wrong or contradictory |
| Agree on a re-check about 60 s later | eventual consistency (record the delay) |

7. Route every disagreement to `../validation/SKILL.md` with: record, transition or action, the two comparison points and their values, evidence.

Add to the action record in the run:
```
- Integrity: <record ID> <surface A> "<value>" vs <surface B> "<value>" after <reload | navigation | wait>: agree | stale view | stored wrong | eventual (<delay>)
```

## Lifecycle Transitions

For each Confirmed model in scope, using its source (doc or UI claim) as the expectation:
- Each allowed transition: resulting status on every surface, after reload.
- Skipped transitions (Open → Resolved without In progress), backward moves, and what reopen or undo leads to.
- Duplicate transitions (double submit, repeated clicks).
- Actions the model limits to certain states (cancel only while Placed): try them in an allowed and a disallowed state.

"Accepted" is not "allowed": a transition the UI accepts but the model's source does not list is routed to validation. Candidate models: record observed transitions; validation decides with its expectation rules.

## Rationalizations

| Excuse | Reality |
|---|---|
| "Toast said 'Ticket updated', list shows the new status" | Reload, open the detail, check the counters. One surface is not the record. |
| "Counter is off by one, cosmetic" | A count that contradicts the list is contradictory state. Route it. |
| "It accepted the skip, so the workflow allows it" | Compare with the model's source. Accepted ≠ allowed. |
| "Probably caching" | Reload and wait once, then classify. Causes stay out of Observed. |
