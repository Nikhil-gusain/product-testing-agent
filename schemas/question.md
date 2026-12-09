# Question Ledger Schema

Kept in the run record `runs/<run-id>.md` under `## Question ledger`, grouped by page. Written by `skills/question-run/SKILL.md`.

## Entry

```
### <page or flow ID>
- Q-<n> [<check>] <exact question>
  - Component / behavior: <control, field, request, state>
  - Preconditions: <account, state, inputs supplied or omitted>
  - Trigger: <observation that raised it> (<E-/A-/log ref>) | Parent: Q-<n>
  - Expected: <source: doc | UI claim "<quote>" | user intent> | unknown
  - Also on: <other page/flow IDs> | none
  - Status: Open | Answered (<exact ref>) | Tested | Blocked | Needs user input (HI-<n>) | Requires authorization (HI-<n>) | Inconclusive | Not tested (AI cannot: <capability>)
  - Result: <action -> observed result, evidence> | <reason open>
  - Findings: <F-ids> | none
```

`<check>` is one of the selected checks: Surface, Everything Working, Errors, Product vs Project Quality, Loading Speed and Frontend Network Efficiency, Result Correctness.

## Rules

- Q-ids are stable and never reused. Exact duplicates merge into the lower ID and keep both Trigger refs.
- `Open` is not final. Every other status is.
- `Answered` cites the exact recorded result it relies on; `Tested` has a Result.
- `Not tested` names the capability the AI lacks; it is never used for time or repetition.
- Findings live in `findings.md`; the ledger links F-ids only.

## Example

```
### /signup
- Q-3 [Errors] What happens when the optional Email is left empty and the form is submitted?
  - Component / behavior: Email field "(optional)", step 3 "Verify your email"
  - Preconditions: new visitor; Name, Phone valid; Email empty
  - Trigger: E1 filled all fields; E2 tested invalid email only
  - Expected: UI claim "(optional)": signup completes without email
  - Status: Tested
  - Result: submitted -> step 3 "Verify your email" with blank address, no Skip; screenshot S-14
  - Findings: F-9
- Q-11 [Everything Working] Can a user who signed up without email finish signup another way?
  - Trigger: Parent: Q-3
  - Status: Tested
  - Result: no alternative on step 3; Back returns to step 2 with fields kept
  - Findings: F-9
```
