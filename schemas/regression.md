# Regression Record

One record per previous-vs-current comparison in `regressions.md`. Regression testing writes it; reporting copies it.

## Fields

```
## R-<n>: <A-id / FL-id / P-id>: <what was compared>
- Affected: <P-id / A-id / FL-id>
- Previous: <stored baseline behavior, as recorded> (<run-id>) | none
- Current: <behavior observed now> (<run-id>)
- Conditions: account <ID>; environment <URL, class>; input/state <...>; differs from previous: <none | what differs>
- Detected: <date> (<run-id>)
- Reproduced: yes (<n> of <m>) | no | not attempted
- Intent: documented (<cite>) | user-confirmed (<quote>) | unknown
- Outcome: No regression observed | Intentional change | Unintended regression | Unconfirmed - <what is unknown> | Blocked - <reason; setup needed> | Untested - <reason>
- Finding: <F-id | none>
- Change reference: <changes.md entry | none>
- History:
  - <date> <run-id>: <event>
```

**Outcome:** take the first row that matches.

| Outcome | When |
|---|---|
| Blocked / Untested | The comparison could not be run / was not run |
| Unconfirmed | Previous is none (`no usable baseline: <why>`) |
| No regression observed | Current matches Previous |
| Intentional change | Intent documented or user-confirmed as intended |
| Unintended regression | Reproduced yes AND intent documented or user-confirmed as not intended |
| Unconfirmed | Anything else, including intent unknown however clear the difference looks |

Intent is `documented` only when the source addresses this behavior. A changes.md entry about something else leaves intent unknown.

## Rules

- Previous and Current are recorded separately, each with its run. Previous is never edited. After an intentional change, later comparisons cite this record's Current run as their baseline.
- A re-check is a new comparison: a new record, plus a History line on the old one (`retested, see R-<n>`).
- When intent or reproduction becomes known later, update Intent, Reproduced, and Outcome, and add a History line. Earlier lines are never edited or removed.
- Conditions names anything that differs from the previous run (another instance URL, account, data). Differences weaken the comparison and stay visible.
- Accounts by ID. No credentials, no real people's data.

## Example

```
## R-4: A-31: discount applied to cart total
- Affected: P-9 / A-31 / FL-3
- Previous: SAVE10 took 10% off, total 20.00 → 18.00 (run-2026-08-05-1)
- Current: "Code applied" shown, total stays 20.00 (run-2026-08-09-1)
- Conditions: account none (guest); environment localhost:5173, local; input/state SAVE10, one-item cart; differs from previous: none
- Detected: 2026-08-09 (run-2026-08-09-1)
- Reproduced: yes (2 of 2)
- Intent: unknown
- Outcome: Unconfirmed - intent unknown
- Finding: F-8
- Change reference: changes.md 2026-08-07 "Cart redesign"
- History:
  - 2026-08-09 run-2026-08-09-1: created; intent question sent to user
```
