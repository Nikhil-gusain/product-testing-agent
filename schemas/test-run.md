# Test Run Record

One file per run: `runs/<run-id>.md`, run ID `run-<YYYY-MM-DD>-<n>`. Resuming a run appends to its file. Another run's file is never edited.

## Fields

```
# <run-id>
- Request: "<user's words>" (<date time>)
- Target type: Product | Project | Hybrid
- Checks: <named checks> | All | Custom (<definition>)
- Checks source: user-selected ("<quote>") | default All
- Security: off | on (user asked: "<quote>")
- Scope: <active scope as interpreted, with IDs>
- Environment: <product, URL>; local | approved-test | production-or-unknown
- Source code: available (<location>) | unavailable
- Accounts: <account IDs>
- Effort: approx. <low>-<high> (<n>-<m>x Surface baseline of <baseline>)
- Actual effort: <start-end, duration> | not recorded
- State: in progress | complete | stopped (<user interrupted | unsafe to continue>)
- Current / next sub-skill: <running now | none> / <next | none>
- Loaded context: <files and IDs>
- Blockers: <what stops the run now | none>
- Pending updates: <record changes not yet persisted | none>
- Report: produced <date> | not yet

## Check coverage
- <selected check>: Complete for <...>; <status> for <...> (<reason>; <HI-n | resume point>)

## Product baseline ledger
- <baseline check name>: PASS | FAIL | NOT YET TESTED | NOT APPLICABLE | BLOCKED | OBSERVATION (<variant / context>; verified on <pages/IDs>; evidence: <notes or F-id>)

## Question ledger
<per schemas/question.md, grouped by page>

## Results
- <FL-id>: Complete | Partially complete | Blocked | Failed | Untested (<reason>)
- <A-id>: <action result> (<F-id>)

## Findings and regressions
- Created: <F-ids, R-ids>; updated: <IDs>

## Blocked / untested
- <item>: <reason>; setup needed: <...> | queued as HI-<n>

## Human input queue
- HI-<n>: <input or authorization needed> | Why: <...> | Blocks: <flow/check IDs> | Done without it: <...> | Resume: <flow, step, account> | Status: queued | presented <date> | resolved <date> (<what the user gave>)

## Deployment readiness
- not requested | not assessable - <missing evidence> | assessed (<evidence used>): <what was checked; F-ids>

## Context updated
- <file>: <IDs>

## Noticed, not tested
- <observation> (<check or scope it belongs to>)

## Log
<append-only: safety checks, action records, baseline checks, observation toolkit outputs, usability and network observations, in their sub-skills' formats>
```

## Status Values

Shared by Check coverage, flow Coverage, and action Run status. Use only these names.

| Status | Use when | Final? |
|---|---|---|
| Not tested | Nothing executed yet | no |
| In progress | Execution underway | no |
| Complete | The requested coverage was executed and concluded | yes |
| Blocked | A prerequisite failed or is missing and the tester may still obtain it (page errors, environment down, data not yet created) | yes, with reason |
| Needs user input | Only the user can supply it (OTP, verification link, credentials, test data) | yes, HI item |
| Requires authorization | Explicit approval or permission is needed (payment, paid plan, admin role, production access) | yes, HI item |
| Unsupported environment | The test environment lacks a capability (no microphone, camera, or geolocation grant) | yes, with what would support it |
| Not assessable | The assessment can't be supported by the available evidence or environment (production CDN from local; readiness without build or config) | yes, with the missing evidence |
| Insufficient evidence | Executed, but the evidence doesn't reach a conclusion (the second check was impossible) | yes, with what is missing |
| Out of scope | Outside the active scope (an unrequested mobile audit) | yes |

Every final status except Complete names its reason, the affected checks, and a resume point when one exists. Only Needs user input and Requires authorization become HI items; Unsupported environment and Not assessable name the setup that would change them but are not queued.

## Rules

- **Completion:** reporting starts only when no selected check, flow, or action in scope is `Not tested` or `In progress`, and no question is `Open`. A limitation status is never reported as Complete.
- Check coverage: one line per selected check. Anything seen for an unselected check goes under Noticed, not tested and never counts as coverage.
- Deployment readiness is assessed only when source, build, configuration, and environment evidence are all available, otherwise `not assessable - <missing evidence>`, however decisive the findings look. Never a verdict word (ready, not ready, pass, fail): release decisions are the product owner's.
- Results: IDs with action-result or flow-status words. Finding details, impact, and causes stay in the finding.
- State: `in progress` until Report is produced, then `complete`. `stopped` only when the user interrupts or continuing is unsafe; missing setup or input is never `stopped`, it is a queued HI item.
- **Human input queue:** every need only the user can meet (OTP, verification link, credentials, role, paid plan, payment approval, missing data, product decision) gets one HI item, even when a Blocked line also names it. Resume names the exact point to continue from. When the user answers, set `resolved`, resume at that point, and append to this same run file; never start a new run for it.
- Header and summary are updated in place; the Log is append-only. Accounts by ID; no credentials or real people's data.

## Example (header)

```
# run-2026-08-09-1
- Request: "Run Everything Working on guest checkout on staging, it's our test env" (2026-08-09 14:00)
- Target type: Product
- Checks: Everything Working
- Checks source: user-selected ("Run Everything Working")
- Security: off
- Scope: FL-3 guest checkout
- Environment: Shoply, https://staging.shoply.test; approved-test
- Source code: unavailable
- Effort: approx. 20-30 min (2x Surface baseline of 10-15 min)
- State: in progress
- Current / next sub-skill: none / reporting
- Report: not yet

## Check coverage
- Everything Working: Complete for A-21, A-30, A-31; Needs user input for A-34 (no test card; HI-2, resume A-34 on ACC-1)
```
