# Action Record

One record per logical action in `actions.md`. Discovery creates it; flow testing updates its result. The same action reached through another branch or page instance updates this record, never a new one.

## Fields

```
## A-<n>: <what the user can do>
- Page: <P-id>
- Category: Core/MVP | Meaningful | Interactive   (also the test priority, in that order)
- Auth: public | auth-required | auth-optional (<what changes>) | unknown
- Destination: <P-id or URL> | redirect <from> → <to> | none | (hypothesis) <target>
- Side effect: none | create | modify | delete | submit/publish | send | payment | account-state | external
- State: Unexplored | Discovered | Tested | Complete | Blocked | Failed
- Run status: <status from the status table in test-run.md> (<reason; affected checks>)      (this run's execution status)
- Latest result: <result> (<run-id>; checks: <names>; <auth state, account ID, input>)
- Result check: Input: <what the user asked for>. Expectation: <source> "<claim>". Actual: <what came back>. Fit: fits | does not fit (<how>) | correct, mismatch unexplained | not verifiable (<why>)      (only if Result Correctness ran on this action)
- Untested cases: <case (check it belongs to) with no result | none>
- Flows: <FL-ids>
- Findings: <F-ids | none>
- History:
  - <date> <run-id>: <discovered | result (checks; state)>
```

**Result** is exactly one of: Successful | Failed | Redirected | Blocked (<reason>) | Produced finding (<F-id>). A result not retested is written `<result> (carried forward from <run-id>)`.

**State:** take the first row that matches.

| State | When |
|---|---|
| Blocked | Latest result is Blocked |
| Failed | Latest result is Failed or Produced finding |
| Complete | Latest result is Successful or Redirected; Untested cases is none |
| Tested | Latest result is Successful or Redirected; Untested cases remain |
| Discovered | Mapped, never tested. Discovery sets only this. |
| Unexplored | Seen, not yet mapped |

## Rules

- Result check: Expectation source is documented, user-stated, UI claim (the page's own words: filter chip, sort label, badge, count), or tester decision (only when the user delegated product decisions). A successful action whose result does not fit is `Produced finding`, not Successful.
- Latest result is one line: result word, finding ID, run, checks, state. What happened in detail belongs in the run's action record; analysis belongs in the finding. Suspected causes appear in neither.
- Each run adds a History line. Earlier lines are never edited or removed, so an old Successful stays visible after a new Produced finding.
- Accounts by ID only. No credentials, no real people's data.

## Example

```
## A-31: Apply discount code
- Page: P-9
- Category: Meaningful
- Auth: public
- Destination: none (updates cart total in place)
- Side effect: modify
- State: Failed
- Run status: Complete
- Latest result: Produced finding (F-8) (run-2026-08-09-1; checks: Everything Working, Result Correctness; logged out, code SAVE10)
- Result check: Input: code SAVE10 on a 20.00 cart. Expectation: documented "SAVE10 takes 10% off". Actual: "Code applied", total 20.00. Fit: does not fit (no discount)
- Untested cases: expired code (Errors Are Handled Correctly)
- Flows: FL-3
- Findings: F-8
- History:
  - 2026-08-02 run-2026-08-02-1: discovered
  - 2026-08-05 run-2026-08-05-1: Successful (Surface; logged out, code SAVE10)
  - 2026-08-09 run-2026-08-09-1: Produced finding (F-8) (Everything Working; logged out, code SAVE10)
```
