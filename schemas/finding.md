# Finding Record

One entry per finding in `findings.md`, written and updated by validation. Fields: validation's findings entry plus Regression, Status, History.

## Fields

```
## F-<n>: <short title>
- Source: <run-id / observation ID>
- Affected: <P-id / A-id / FL-id>; user goal: <goal>
- Reproduction: reproduced <n> of <m> attempts after the original. Start state: <...>. Steps: <...>. Input: <...>
- Observed: <before → action → after>
- Expectation source: documented (<cite>) | user-stated (<quote>) | UI claim (<the page's own words, quoted>) | tester decision (<the decided expectation>) | unknown
- Decision authority: explicit | delegated (<user's delegation, quoted>) | user-confirmed (<quote>) | n/a (source unknown)
- Expected: <from the expectation source | unknown>
- Result check: Input: <what the user asked for>. Actual: <what came back>. Fit: fits | does not fit (<how>) | correct, mismatch unexplained | not verifiable (<why>)      (only if Result Correctness ran on this finding; otherwise n/a)
- Classification: Bug | Usability problem | Missing or incomplete functionality | Expected behavior | Unconfirmed observation
- Priority: Critical | High | Medium | Low | n/a
- Rationale: Impact: <...>. Goal disruption: <...>. Reach: <evidence | unknown>. Evidence: <n of m, direct/indirect>. Context: <Core/MVP | meaningful | interactive>.
- Evidence: <URLs, file paths, before/action/after>
- Uncertainty: <what is still unknown; inferred causes labeled "inferred">
- Regression: <R-id | none>
- Status: open | verified fixed (<run-id>) | closed by owner (<quote>)
- History:
  - <date> <run-id>: <created as ... | reproduced n of m | reclassified A → B | status change>
```

## Rules

- Classification and Priority take only the values above: no Severity, Type, or "Confirmed". Priority is n/a for Expected behavior and Unconfirmed observation.
- Observed holds only what was seen. Suspected causes (race, cache, timeout) go only in Uncertainty, labeled inferred.
- Expected comes only from the Expectation source, otherwise `unknown`.
- **Decision authority** says who may set the expectation: `explicit` when the source itself states it (documented, user-stated, UI claim); `delegated` when the user told the tester to decide product intent (quote it); `user-confirmed` once the user confirms. `tester decision` is only allowed with `delegated`.
- A UI claim is the page's own promise: a filter chip, sort label, badge ("Nearest to you", "In stock"), count, or total. A result that contradicts it is judged against it.
- Regression names an R record; the regression verdict lives there.
- Update fields in place and add a History line per change. History lines and Evidence entries are never removed.
- Accounts by ID, no credentials. Real people seen in the product are never named.

## Example

```
## F-8: Discount code accepted but total unchanged
- Source: run-2026-08-09-1 / A-31
- Affected: P-9 / A-31 / FL-3; user goal: buy an item as a guest
- Reproduction: reproduced 2 of 2 attempts after the original. Start state: guest cart, one item. Steps: enter code, Apply. Input: SAVE10
- Observed: total 20.00 → Apply → "Code applied", total still 20.00
- Expectation source: documented (docs/promos.md: "SAVE10 takes 10% off")
- Decision authority: explicit
- Expected: total 18.00
- Result check: Input: code SAVE10 on a 20.00 cart. Actual: total 20.00. Fit: does not fit (no discount)
- Classification: Bug
- Priority: High
- Rationale: Impact: guest pays full price. Goal disruption: discount fails. Reach: unknown. Evidence: 2 of 2, direct. Context: meaningful.
- Evidence: /cart; evidence/run-2026-08-09-1/f8-total.png
- Uncertainty: other codes untested
- Regression: R-4
- Status: open
- History:
  - 2026-08-09 run-2026-08-09-1: created as Unconfirmed observation
  - 2026-08-09 run-2026-08-09-1: reproduced 2 of 2; reclassified → Bug, High
```
