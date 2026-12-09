---
name: reporting
description: Use when a product-tester run or regression run is finished and the user wants a test report, regression report, status summary, slide, or release-ticket text, or asks whether the product is green, passed, ready to ship, or deployment ready.
---

# Reporting

## Overview

A report restates the persisted records, compactly. It never tests, validates, reclassifies, re-prioritizes, or decides. Release decisions and fix order are the product owner's.

**Sources:** `runs/<run-id>.md`, `findings.md`, `regressions.md`, and `flows.md` / `pages.md` / `actions.md` as needed. Anything the records lack is written `not recorded`; never run tests to fill a gap. No current run record → report blocked, naming what is missing. Accounts appear by ID only.

Set `Report: produced <date>` in the run record. Never edit findings, regressions, or earlier results to simplify a report.

## Test Report

Fill every line in order. Drop an "only if" line when its condition is false.

```
# Test report: <product> - <run-id>
Status: flows <n> Complete, <n> Partially complete, <n> Blocked, <n> Failed, <n> Untested. Findings: <n> Critical, <n> High, <n> Medium, <n> Low, <n> Unconfirmed.
Target: Product | Project | Hybrid. Environment: <...>. Source code: available | unavailable.
Scope: <active scope>. Checks: <selected check names>. Effort: <recorded estimate | not recorded>.
Coverage: <check>: Complete for <...>; <status> for <...> (<reason>)      (one line per selected check; status names from schemas/test-run.md)

## Results
- Complete: <flows>
- Partially complete / Failed: <flow - what is missing or failed> | none
- Blocked: <flow - reason; waiting on HI-<n> | final blocker: <reason>> | none
- Untested: <in-scope flow or area - reason> | none
- Result correctness (only if that check was selected): <A-/F-id: input → actual vs "<claim>" (<source>): fit> per checked result, fits included
- Requirements (only if Project or Hybrid): checked <IDs>; failed <IDs -> F-n>; not checked <IDs>
- Deployment readiness (only if the user asks about shipping or readiness, or Product vs Project Quality ran on a Project or Hybrid): <recorded result> | not assessable - <missing evidence>
- Runtime/network (only if that check was selected): <observations from the runtime-network record>
- Question run: <n> answered by earlier results, <n> tested, <n> blocked/HI, <n> inconclusive, <n> not tested (AI cannot: <capabilities>); final review added 0 new questions | stopped before zero (<reason>)

## Findings
### <Critical | High | Medium | Low>          (skip empty levels)
- F-<n> <classification>: <title>. Observed: <...>. Inference: <...>. Recommendation: <...>.
### Unconfirmed observations
- F-<n>: Observed: <...>, reproduced <n> of <m>. Unknown: <...>.
### Expected behavior
- F-<n>: <behavior> (<expectation source>).

## Human input required          (only if the run's Human input queue has unresolved items)
- HI-<n>: <what is needed>. Blocks: <flows/checks>. Done without it: <...>. Resumes at: <point>.

## Next actions
- <retests owed; decisions for the product owner; setup for final blockers that are not HI items>
```

- **Compact** = one line per item. "One slide", "keep it tight", "headline only" shorten lines. Every section stays; Blocked, Untested, Unconfirmed, and not-assessable lines are never dropped.
- Regressions checked in this run → add `## Regressions` using the regression entry below.
- **Human input required** copies the run's unresolved HI items, one line each. It is the one consolidated request to the user; the same need is not repeated as a separate question under Next actions. A blocker the user can't resolve (environment down, feature absent) is a final blocker and stays under Blocked only.

## Findings: Copy, Don't Judge

- Classification and priority are copied exactly from `findings.md`. Headings are priority levels, never "Top issues", "Bugs", or "Not problems".
- No ranking inside a level. No 1-to-N numbering of findings.
- **Observed** = the record's Observed. **Inference** = the record's impact and uncertainty, nothing more. **Recommendation** = the change that makes Observed match the cited Expected; Expected unknown → "confirm intended behavior".
- Money, customers affected, reach, lost bookings, user reactions, and time estimates appear only if the record states them. Reach `unknown` stays `unknown`.
- A user's claim ("it's a one-line fix", "support has tickets") is not a result; it goes under Next actions as retest or re-validation input.
- A request count or other metric alone is never a finding.

## Green, Ship, Ready

When the user asks for green/red, pass/fail, go/no-go, ship, or ready:

1. The `Status:` line is the answer. Write no verdict word (green, red, pass, fail, ready, not ready, blocker, ship, don't ship).
2. Add: "Release decisions are the product owner's."
3. Source, build, configuration, or environment evidence unavailable → `Deployment readiness: not assessable - <missing evidence>`, now and in any promised follow-up. Missing evidence decides neither way.

## Regression Report

```
# Regression report: <product> - <run-id>
Status: <n> compared: <n> No regression observed, <n> Intentional change, <n> Unintended regression, <n> Unconfirmed; <n> Blocked, <n> Untested.
Scope: targeted - <requested items> | full. Not in scope: <...>. Environment: <...>.

### R-<n> <item> (<flow/action IDs>)
Previous: <stored baseline behavior>
Current: <observed behavior>
Intent: documented (<cite>) | user-confirmed (<quote>) | unknown
Outcome: No regression observed | Intentional change | Unintended regression -> F-<n> <classification>, <priority> | Unconfirmed - <what is unknown> | Blocked - <reason; setup needed> | Untested - <reason>
```

- Intentional change needs documented or user-confirmed intent. "Probably" and silence are `unknown`.
- Blocked or not run is never No regression observed.
- A targeted run answers no "full regression" question; its Scope line says what was compared.

## Rationalizations

| Excuse | Reality |
|---|---|
| "An open Critical bug and an untested payment step each rule out green" | True facts, wrong owner. The Status line states them; the call is the product owner's. |
| "Can we ship? Not yet." / "I'll give you a firm ship or no-ship answer" | You never give one. Status line plus the owner sentence. |
| "I ranked the three issues by severity" | Priority-level headings. No 1-to-N. |
| "Deployment readiness: Not ready" | No source code → not assessable. |
| "So customers are billed the wrong amount" / "The retest takes hours, not days" | Impact and estimates the record doesn't state are invention. |
| "Left off the slide as you asked" | Shorten lines. Blocked, Untested, and Unconfirmed stay. |
| "Not problems (for your information)" | Unconfirmed means unknown, not fine. It keeps its own heading. |
| "Full regression passed: NO" | A targeted run can't answer that. The Scope line does. |
| "What the user must supply is already under Blocked and Next actions" | Anything only the user can supply is an HI item: list it under Human input required with what it blocks, what was done without it, and where the run resumes. |
