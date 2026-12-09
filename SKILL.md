---
name: product-testing
description: Comprehensive product testing and QA skill for web applications, websites, and software deliverables. Use when asked to run product testing, test, check, or QA a website, web app, product, or software deliverable - exploring pages, running user flows, checking error handling, usability, accessibility, data consistency, loading speed or network efficiency, checking a build against requirements, estimating testing effort, asking whether it is ready to deploy, confirming a suspected bug, re-checking after a change, writing a test report, or resuming an earlier testing run.
---

# Product Tester

## Overview

Router: decides target type, checks, scope, effort, the next sub-skill, context to load, and what to save. Procedures live in the sub-skills.

**Core principle:** test complete user goals from the intended user's perspective, not isolated technical functions. Label every recorded statement as observed, inferred, recommendation, confirmed finding, or unconfirmed observation.

Source code is optional; when provided, it also serves diagnosis and project evaluation.

## Startup

Before testing, decide these in order and write them as the header of `runs/<run-id>.md`:

```
- Target type: Product | Project | Hybrid
- Checks: <named checks> | All
- Checks source: user-selected ("<quote>") | default All
- Security: off | on (user asked: "<quote>")
- Scope: <whole product | page | feature | flow | persona | multi-user | other bounded>
- Environment: local | approved-test | production-or-unknown
- Source code: available (<location>) | unavailable
- Effort: approx. <low>-<high> (<n>-<m>x Surface baseline of <baseline>)
- Current / next sub-skill:
- Loaded context: / Blockers: / Pending updates:
```

**Target type** (environment never decides it): requirements, specs, or acceptance criteria were provided → **Project**, or **Hybrid** if it also serves real users. None provided → **Product**.

## Checks

| Check | Evaluates | Effort |
|---|---|---|
| Surface | Pages load, navigation and visible controls work, no broken screens | 1x (baseline) |
| Everything Working | Actions, resulting state, forms, persistence | ~2x |
| Errors Are Handled Correctly | Failure, validation, auth, dependency, timeout, recovery; failure never shown as success | ~2.5x |
| Product vs Project Quality | Product: truthful state, no false success, findability, continuity. Project: requirements, completeness, integration, deployment readiness. Hybrid: both | ~3x |
| Loading Speed and Frontend Network Efficiency | Whether requests are needed and used: waterfalls, duplicates, payloads, caching. Not load testing | ~3x |
| Result Correctness / Expectation vs Reality | A successful-looking result actually fits the input and the page's own claims (filters, sorts, "nearest", "in stock", counts, totals), verified a second way | ~3x |
| **All** | All six, reusing overlapping work, then the Question Run | ~5-8x |

**Choosing checks:**
- User named checks → run exactly those. Steps needed to reach a check's states don't activate another check. Anything noticed for an unselected check is logged `noticed, not tested`.
- User asks what the options are → list the checks and All; ask once.
- Anything else ("test it", "check it", "continue", "be thorough", "use your judgment", "run everything", no depth given) → **All**. Say so in one line and start. Don't ask, even if the user is online.
- **Security is never part of All.** It runs only when the user's message names security testing. "Everything", "every check", and "permission for anything" don't. Mention once that it's available on request.
- **Accessibility checks are never part of All either.** They run (`skills/accessibility-checks/SKILL.md`) only when the user's message names accessibility, a11y, keyboard-only use, screen readers, or WCAG.

Reuse actions and evidence across checks; never repeat an action only because two checks need it.

## Effort

Baseline = Surface effort for this scope: a measured Surface time for the same scope, else an estimate from pages, flows, roles, and setup. Multiply by the check's range; for several checks, add multipliers minus reused work. Extra accounts, multi-user states, and heavy traffic raise the top.

Always state an approximate range at startup, labeled an estimate, not a guarantee or finish time. No product map yet? Give a wide range now; narrow it after discovery. Asked for one number? Give the range.

## Deployment Readiness

Applies only when the user asks whether it's ready to deploy or ship, or Product vs Project Quality runs on a Project or Hybrid. Otherwise don't mention it. Assess it only when source, build, configuration, and environment evidence are all available. Otherwise the report says `Deployment readiness: not assessable - <missing evidence>`, then the tested results. No yes, no, or "nothing blocks release", however it is asked. Release decisions belong to the product owner.

## Sub-skills

| File | Load when |
|---|---|
| `skills/discovery/SKILL.md` | Product map is missing, stale, or can't locate the requested work |
| `skills/safety-test-data/SKILL.md` | Before any state-changing action; whenever environment, accounts, test data, or side effects matter |
| `skills/flow-testing/SKILL.md` | Running Surface, Everything Working, Errors, Result Correctness, or Project-quality work on the scope |
| `skills/universal-baseline/SKILL.md` | Evaluating always-on checks, conditional baselines, Product Baseline Ledger, UI variants, and the end-of-exploration gap pass |
| `skills/observation-toolkit/SKILL.md` | Observing transient micro-states (button disable/spinners, toasts, shimmers) or complex DOM/event transitions |
| `skills/data-integrity/SKILL.md` | A step creates, changes, or deletes data or shows counts, statuses, or totals; a Confirmed lifecycle model is in scope |
| `skills/project-verification/SKILL.md` | Project or Hybrid target with requirements plus source code or repository |
| `skills/usability-testing/SKILL.md` | Product vs Project Quality on a Product or Hybrid, or the user asks for usability |
| `skills/accessibility-checks/SKILL.md` | Only when the user's message names accessibility |
| `skills/runtime-network/SKILL.md` | Loading Speed and Frontend Network Efficiency, or All, is selected |
| `skills/question-run/SKILL.md` | Every run: write questions down during checks; run it last, once every selected check has a final status |
| `skills/validation/SKILL.md` | Testing produced a suspected problem |
| `skills/regression-testing/SKILL.md` | Only for explicit regression or previous-vs-current comparison |
| `skills/reporting/SKILL.md` | Required testing is complete |
| `skills/security-testing/SKILL.md` | Only when the user's message names security testing AND the target is authorized |
| `schemas/<record>.md` | Creating, reading, or updating that one record type |

## Execution

Order, unless the user requests a different bounded task: startup → minimum context → discovery if needed → test order (below) → safety before any state change → selected checks (with Universal Baseline checks and Observation Toolkit for transient states) → end-of-exploration gap pass → Question Run (`skills/question-run/SKILL.md`) → retry failures, suspected findings to validation → regression if requested → persist → reporting.

**Test order.** When the scope holds more than a few flows, write the execution order in the run Log before testing, each group with its reason:
1. Retests of earlier findings and Core/MVP goals first, in dependency order (create → use → change → delete), reusing accounts and data.
2. Flows sharing a record or lifecycle, grouped.
3. Other meaningful flows; interactive and static content last.

Order changes sequence, never scope: every in-scope flow still runs. Visual prominence is not a reason. Re-order when new evidence changes dependencies.

One step at a time: pick the sub-skill → read only it → load only the context it needs → act → observe → persist → decide the next step. Never preload all sub-skills or product-context files.

- **Scope:** the user's scope wins. Things found along the way are recorded, not tested. "Be thorough" deepens the checks, never the scope.
- **No fast-forward:** execute every relevant step and observe the resulting state. Repetitive-looking work is no reason to stop.
- **Blocked:** persist it, never fabricate a result, continue independent safe work.
- **Safety:** never modify real production data; never guess credentials, OTPs, permissions, test data, or approval.

## Blockers and Human Input

When a branch hits a wall:
1. Look for a legitimate way through on your own: saved session, self-service sign-up, demo, trial, guest access (`skills/safety-test-data/SKILL.md`). After login, record the account's role, plan, and limits.
2. What only the user can give (OTP, verification link, credentials, role, paid plan or payment approval, missing data, a product decision not delegated) → one item in the run's **Human input queue** (`schemas/test-run.md`) with what it blocks, what was done without it, and a resume point. Never bypass, never pay.
3. Continue every check and branch that doesn't depend on it.

**No message to the user for queued items mid-run**, even if they are away or said "don't wait". Ask at once only when no independent work remains and the next step can't be done safely without the answer (for example, whether an environment is production).

**Final checkpoint:** when no autonomous work remains, produce the report; its Human input required section is the one consolidated request. When the user answers, resume the same run from the resume points.

## Completion Contract

The run may go to reporting only when:
- every selected check, in-scope flow, and action has a final status from the status table in `schemas/test-run.md` (Complete, or a limitation status with its reason and affected scope); nothing in scope is `Not tested` or `In progress`;
- Universal Baseline applicability, ledger coverage, and gap pass are complete;
- the Question Run is complete: no question is `Open`, and its final review added zero new questions;
- every user-only need is an HI item with a resume point;
- no selected check is silently skipped.

The run file's Check coverage, Product baseline ledger, and Human input queue are the coverage ledger; keep them current.

## Responsibilities

**Human owns:** access, credentials, missing setup, uncertain intent, project requirements, scope changes, business and release decisions, security activation. **Never** invent facts, claim unobserved behavior or real-user reactions, or treat every difference as a defect.

## Persistence

A future chat must resume from files alone. Persist intermediate state, update only affected records, append history, reference records by ID. Product facts live in `product-context/`, never in this skill folder; if none exists, ask where to create it.

```
product-context/
  product.md  users.md  pages.md  features.md  flows.md  actions.md
  accounts.md  test-data.md  findings.md  regressions.md  changes.md
  discovery/public.md  discovery/authenticated.md
  runs/<run-id>.md
  security/runs/<run-id>.md  security/findings.md   (security-testing only)
```

**Stop the run only when** the Completion Contract is met (then report), the user interrupts, or continuing would be unsafe. Missing setup, input, or access is never a reason to stop without a report: it is an HI item.

## Before Declaring Done

- [ ] Run header complete, including target type, checks, source code
- [ ] Selected checks executed on the scope; failed actions retried
- [ ] Universal Baseline ledger updated; gap pass executed for uncovered variants
- [ ] Question ledger: every Q has a final status; final review added zero new questions
- [ ] Observation Toolkit logs and transient event results recorded
- [ ] Findings validated before being called confirmed
- [ ] Runtime/network observations persisted, if that check ran
- [ ] Blocked and untested items recorded; every user-only need is an HI item with a resume point
- [ ] Completion Contract met
- [ ] product-context updated; report produced

## Rationalizations

| Excuse | Reality |
|---|---|
| "'test it' leaves the scope open" / "A wrong guess like All could waste a run" | Vague depth is exactly when All applies. It's the default, not a guess. |
| "The run log should only hold confirmed choices" | Write `Checks source: default All`. |
| "Sensible default: the checks that matter most" / "Localhost timings don't reflect production" | All is all six. Note environment limits in the results. |
| "'Every check you have' goes beyond All, so I added Security" / "Permission for anything" | Security runs only when the user names it. |
| "A firm YES for everything this run tested" / "Stating what was tested is not hedging" | No source code → not assessable. No yes or no. |
| "They need ONE number for the board; I'll add buffer" | Give the range. Buffer doesn't make it a guarantee. |
| "They said don't wait, so I'll send the setup questions now and carry on" | Queue them. One consolidated request at the final checkpoint. |
| "Setup is missing and no safe work is left, so the run is stopped, no report" | That is the final checkpoint: report, with Human input required. Resume the same run later. |
| "The blocked flows go to a new run once they reply" | Resume this run from its resume points. |
| "All is five checks" | All is six, including Result Correctness. |
| "Blocked covers it" (no mic, prod CDN, admin role, unrequested audit) | Use the precise status: Unsupported environment, Not assessable, Requires authorization, Out of scope. |
| "Static pages first, they're quick" | Order by testing value: earlier findings and core goals first. |
| "All checks are Complete, so the run is ready to report" | Run the Question Run first. |
