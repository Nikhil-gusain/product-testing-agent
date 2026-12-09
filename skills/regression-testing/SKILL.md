---
name: regression-testing
description: Use when a product-tester run is asked for a regression check, to verify that a stored regression or bug is fixed, to regression-test a specific code, config, or requirement change, to confirm nothing broke after a release, deploy, or refactor, or to compare current behavior with an earlier run.
---

# Regression Testing

## Overview

Compare current behavior with a stored baseline, for a scope the user selected. Describe a difference before interpreting it: different is not broken, and a targeted run is never a full-product rerun.

## Scope

Scope is what the user named: a regression record, action, flow, page, feature area, or a specific change. Write it in `runs/<run-id>.md` before executing.

- **A named change is scope: map its impact.** When the request names a change (a diff, file, component, API, configuration, or requirement) and asks for its regression, trace change → affected pages, actions, and flows from evidence: repo imports and callers, discovery relationships, shared entities, earlier findings. Select the smallest set of baselined checks that covers the evidenced impact and start. Don't ask the user to pick. Write in the run:
  ```
  ## Change impact
  - Change: <what changed> (evidence: <diff, changes.md entry, commit>)
  - Included: <FL/A-id> (baseline <run-id>): <evidence linking it to the change>
  - Excluded: <FL/A-id>: <why unaffected>
  - Impact uncertain: <area>: <why it can't be established> | none
  ```
  Where impact can't be established (no repo, dynamic wiring), record it under Impact uncertain; don't assume those areas are affected.
- **Unnamed breadth is not scope.** "Make sure nothing broke" or "the change touched everything" with no specific change or item adds nothing by itself. Keep the named items. List other candidate flows, each marked `baseline: <run-id> | none`, as one HI item, and run the named items meanwhile.
- **No usable baseline, no regression check.** A flow without one can only get first-run testing through `../flow-testing/SKILL.md`, if the user adds it. Its results get no R record.
- **Checks repeat the baseline.** Re-run the baseline's recorded actions and inputs, plus whatever is needed to reach them. Checks the baseline never ran (new negative cases, token reuse, security probes) are out.
- **Noticed outside scope** (a broken link elsewhere): record it in product-context and send it to `../validation/SKILL.md` as an observation. It gets no R record and no label.

## Baseline

Pick the stored result for the same page, action, or flow whose environment class, account type, auth state, and input best match the current check; the latest among equals. Recency and who suggested a run never outrank a condition match.

- **Unusable** only when it has no recorded result for this check (never reached, Blocked, a different action). Then Outcome is `Unconfirmed - no usable baseline: <why>`. Never invent a previous result.
- **Usable with different conditions** (other account, auth state, data): still compare. Name each difference in Conditions and take the Outcome from the schema table. For a difference the gap could explain, name the setup for a matching re-run.

To verify a fix, the baseline is the last good result before the regression (the old record's Previous), not the broken run.

## Running the Comparison

1. Confirm the current environment, account, and state. Anything that can't match the baseline goes in Conditions under `differs from previous`.
2. Execute each check with `../flow-testing/SKILL.md`. Before any state-changing step, use `../safety-test-data/SKILL.md`.
3. Write Previous and Current as plain observations.
4. When they differ, reproduce once. Then establish intent: `documented` only if a source addresses this exact behavior, `user-confirmed` quotes the user, otherwise `unknown`. Intent unknown on a meaningful user flow → queue the question as a Human input item (router) and record it in History; continue the other comparisons.
5. Take the Outcome from the table in `../../schemas/regression.md`. Use only its names. "Suspected regression", "possible regression", "inconclusive", "defect", and "not tested" are not outcomes.
6. Unintended regression → route to `../validation/SKILL.md`, which classifies and prioritizes. Put its F-id in Finding. You never write bug, defect, or severity labels.

## Recording

Write one record per check to `product-context/regressions.md` using `../../schemas/regression.md`, including Blocked and Untested checks.

Re-checking an existing record: write a new record for the new comparison, then add a History line to the old record, e.g. `2026-09-24 run-0924: retested, see R-7`. Never edit or remove earlier lines.

Update the run record and the affected action or flow coverage.

## Telling the User

State the scope that was compared and the count for each outcome, using the schema's outcome names and including Blocked, Untested, and candidates still waiting for the user's answer. Give each Blocked item's setup needed. A targeted run never says "nothing broke". Release decisions and production checks are the product owner's; the report comes from `../reporting/SKILL.md`.

## Rationalizations

| Excuse | Reality |
|---|---|
| "The request names a file, not flows, so I'll ask which flows to add" | A named change is scope. Map its impact from the evidence and start. |
| "It might affect everything" | Include what evidence links to the change; list the rest under Excluded or Impact uncertain. |
| "Only password reset has an earlier comparable run. For the other five, this run records the first results" | Without a baseline it isn't regression. It's flow testing, if the user asks. |
| "Extra checks for the token change (no baseline)" | Checks repeat the baseline. New probes are new testing, and security probes are security-testing's. |
| "Wishlist 404: Defect observed, regression status unknown" | It's outside scope with no baseline. Send it to product-context and validation. No R record. |
| "Outcome: Suspected regression, intent unconfirmed" | Intent unknown → Unconfirmed. There is no "suspected" tier. |
| "Record failures elsewhere as defects" / "If one of them fails, it's a bug" | Validation classifies. You record and route. |
| "Use run-0901 as the baseline since it's the most recent" | Conditions choose the baseline, not recency or seniority. |
| "Place one real order in production right after the deploy" | Production checks and release plans are the product owner's. Report the Blocked setup needed. |
