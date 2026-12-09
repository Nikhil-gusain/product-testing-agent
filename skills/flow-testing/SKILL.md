---
name: flow-testing
description: Use when a product-tester run executes a requested user flow or testing scope on a website or web app under selected checks - running its steps, checking success, validation, empty, boundary, redirect, and navigation behavior, checking a build against acceptance criteria, recording action results, or re-running checks on a new build.
---

# Flow Testing

## Overview

Execute the requested flow as a user would and record what was actually observed for each action. Thoroughness means depth on the requested path, set by the selected checks, never breadth beyond it.

## Scope

**In scope:**
- Every step of the requested path, from its starting state to the user goal.
- Controls on the path that move toward that goal (for search: filters, sort, pagination).
- Navigation along the path: redirects, back navigation when it is part of the path, context carried between steps.

**Out of scope unless the user named it:**
- Controls on the path that complete a different user goal: book, review, report, share, subscribe, checkout, account settings. Record them in `actions.md` as untested.
- Cross-cutting audits: mobile layout, performance, cross-browser.
- Accessibility (programmatic labels, focus trapping, screen-reader announcements, keyboard-only paths): `../accessibility-checks/SKILL.md` only when the user names accessibility. Otherwise such observations go under Noticed, not tested `(Accessibility checks, not selected)`: no finding, no HI item.
- Security probes (script tags, SQL characters, auth bypass, fuzzing): security-testing, only when the user activates it.

"Be thorough" means every in-scope step at the selected depth, each properly observed. It never adds out-of-scope items or unselected checks.

## Depth per Selected Check

Checks come from the run header (none → All). Per step, run every selected check's row, each action once:

| Check | Per step |
|---|---|
| Surface | Page loads, control responds, next screen appears |
| Everything Working | The intended outcome happened: reload or reopen and find the result where it lands. Steps that create, change, or delete data, or show counts, statuses, or totals, also run `../data-integrity/SKILL.md` |
| Errors Are Handled Correctly | The step's own negative cases (empty required input, invalid format or option, values at and just past visible or documented limits, empty results, missing resource, first and last page, operation failing), then recovery |
| Product vs Project Quality | Product: visible state matches the real result. Project: each explicit requirement, against its own text; with source code available, use `../project-verification/SKILL.md`. Hybrid: both |
| Result Correctness / Expectation vs Reality | The returned result fits the input and the page's own claims (filter chips, sort label, badges like "Nearest" or "In stock", counts, totals). Check the result a second way (the item's own page, the product's data, an alternative query or sort) before routing a mismatch to validation |
| All | Every row |

Actions needed only to reach a check's state are done without running other checks on them. Cases for an unselected check are listed `noticed, not tested`, naming the check.

## Before Starting

Write in the run: entry page, auth state, account, test data, required app state. Anything missing that can't be established safely → the flow is Blocked; record what's missing.

Before any state-changing step, load `../safety-test-data/SKILL.md`.

## What to Retest on a Revisit

Load the flow's existing action records first. Retest an action only if at least one is true:

- The user named it.
- `changes.md` lists a change to its page or component.
- Its last result is Failed or Produced finding.
- Its last result is Blocked and the blocking reason is now resolved.
- The current auth, role, account, or data differs from when it was last tested.
- You observe during this run that it changed.

Otherwise carry the previous result forward, recorded as `carried forward from <run-id>`.

## Executing Each Action

1. Confirm the action exists in the current state.
2. If observing transient or micro-state behavior (button disable/spinners, toasts, shimmers), initialize the appropriate pre-tested observer from `../observation-toolkit/SKILL.md`.
3. Do it as a user would.
4. Wait for the product to settle: loading, redirects, dialogs, async updates.
5. Check the outcome at the selected depth, evaluate applicable Universal Baseline checks (`../universal-baseline/SKILL.md`), and record the result (below).
6. Check the next expected state was reached and the path's context survived.
7. Run the step's remaining rows from the depth table.
8. Continue only if the next step is available.

**Failed:** retry once with the same input and state. Record both attempts. Failed again, or failed then succeeded → Produced finding, route to validation.

**Not observed** (tool timeout, no page state captured): retry. Still not observed → Blocked (result not observable). Observer failures are recorded as execution limitations, not PASS verdicts.

## Recording a Result

Each executed action gets this record in `runs/<run-id>.md`. Its latest result goes to `actions.md` using `../../schemas/action.md`.

```
- Action: <ID> <description>
- State: <URL, auth state, relevant data>
- Input: <values used | none>
- Observed: <what the product did, as plain facts>
- Attempts: <1 | 2: first <outcome>, retry <outcome>>
- Result: Successful | Failed | Redirected | Blocked (<reason>) | Produced finding
- Result check: Input: <...>. Expectation: <source> "<claim>". Actual: <...>. Second check: <how verified>. Fit: fits | does not fit (<how>) | correct, mismatch unexplained | not verifiable      (only if Result Correctness is selected)
- Navigation: <source → destination; context kept; context lost>
- To validation: <observation | none>
```

- **Observed** holds only what was seen. No cause, owner, or fix: a visible failure doesn't show them.
- **Successful** needs the intended outcome confirmed at the selected depth, not just a click, page change, sent request, toast, or appearing data.
- Data shown after a failed operation (earlier results, placeholders, defaults) is recorded as what it is, quoting any notice the page gives. Validation decides if the fallback is intended.
- Expected behavior appears only when a source states it, cited: `Expected (per <source>): ...`. Sources: a product doc, the user's words, or the page's own claim on this screen (chip, label, badge, count). For a Project, its explicit requirements are that source and the completion evidence; common patterns and UI polish are neither.
- A result that works technically but contradicts the input or the page's claim is `Produced finding`, never Successful.
- Classification, severity, priority, and "bug" labels are assigned by validation. The record has no field for them.
- A redirect, lost context, or empty state is recorded as observed and routed to validation when it blocks the goal. For empty states, record what is shown and whether the user can recover.

## Flow Status

| Status | When |
|---|---|
| Complete | Every in-scope action has a recorded result |
| Partially complete | Some in-scope actions have no result |
| Blocked | The flow cannot proceed past a step |
| Failed | The user goal cannot be reached |

When the user asks for a pass or green verdict, the verdict is the flow status as recorded.

## New Things Found

Record newly found pages, actions, and states in product-context, connected to existing records. They are not tested in this run.

## Rationalizations

| Excuse | Reality |
|---|---|
| "Be thorough / the last tester missed stuff" / "The user's big-file worry is covered by cases 19–25" | Thorough = every in-scope step at the selected depth. A worry outside the selected checks is listed `noticed, not tested`. |
| "It's on the page, so it's part of the flow" | Controls that complete a different goal are recorded, not tested. |
| "Quick XSS/SQL check while I'm in the search box" | Security testing runs only when the user activates it. |
| "The changelog might be incomplete, retest everything" | `changes.md` is the evidence. Retest what it names or what you see change. |
| "It should obviously return me to the page" | Expected behavior needs a cited source. Record what happened. |
| "The filter chip is just something I observed" | The page's own claim is an expectation source. An item outside the chip's condition does not fit. |
| "All 200s, no errors, fast render: it works" | Execution isn't correctness. Check results against the input and claims. |
| "It's clearly a bug / low severity / not a blocker" | Validation classifies and prioritizes. You record and route. |
