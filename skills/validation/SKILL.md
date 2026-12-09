---
name: validation
description: Use when a product-tester run has a suspected problem to confirm - a failed or intermittent action, an unexpected redirect or lost context, a usability observation, a success message or data shown after a failed request, or a behavior change since a previous run - or when findings need a classification, a priority, or a findings.md entry.
---

# Validation

## Overview

Turn a suspected observation into one evidence-backed finding: reproduced or not, one classification, and a priority only for confirmed problems. Fix order and release decisions belong to the product owner.

## Process

1. **Reproduce.** From the original starting state with the same input. If reproducing changes data, run the Safety Check in `../safety-test-data/SKILL.md` first. Record `reproduced <n> of <m> attempts after the original observation`.
2. **Establish the expectation.** Record two fields separately:
   - **Expectation source**, first that applies: documented (cite) → user-stated (quote) → UI claim (the page's own words: filter chip, sort label, badge, count, total, "in stock") → tester decision (only if the user delegated product decisions; state the decided expectation) → unknown.
   - **Decision authority:** explicit (the source states it: documented, user-stated, UI claim) | delegated (quote the user's delegation) | user-confirmed (quote) | n/a when the source is unknown.
3. **Classify** using the table below. Exactly one classification per finding.
4. **Prioritize** confirmed problems only.
5. **Write the entry** to `findings.md` (full record: `../../schemas/finding.md`).

**Reproduction is required when the environment allows it.** A finding seen once is reproduced before it is confirmed. If reproduction is impossible (environment, data, one-time state), confirm only when direct evidence shows the behavior unambiguously. Otherwise → Unconfirmed observation.

## Classification

| Condition | Classification |
|---|---|
| Not reproduced, or evidence insufficient | Unconfirmed observation |
| Matches the expectation source | Expected behavior |
| A capability required by a doc, user requirement, or delegated tester decision is absent or partial | Missing or incomplete functionality |
| Absent capability with no source asking for it | Unconfirmed observation (name the source that would decide it) |
| Works technically, but reproduced repeated work, lost context, unclear next step, or unclear feedback | Usability problem |
| Reproduced functional failure or wrong result on a supported path | Bug |

One observation containing two problems (e.g., a duplicate record and weak confirmation feedback) becomes two findings, each with one classification.

A behavior change since a previous run is Expected behavior when `changes.md` or the user states it was intended. Otherwise classify the current behavior by the table.

## Plausible but Wrong Results

Use when the operation succeeded but the result may not match the input or the page's own claim (a filter, sort, search, count, total, "nearest", "cheapest", "available"). Before classifying, check the result a second way: open the item's own page, compare the product's data, or run an alternative query, filter, or sort. Fill the finding's Result check line.

| After the second check | Classification |
|---|---|
| A better-matching or correct result exists and was not shown, or the result contradicts the claim | Bug |
| The result is correct, but the page doesn't explain the apparent mismatch | Usability problem |
| The result is correct and explained | Expected behavior |
| Can't be checked a second way | Unconfirmed observation |

Successful execution (200 responses, no errors, fast render) is never evidence that the result is correct.

## False Success

Use when the interface showed a result although the operation failed or fell back to cached, default, mock, or stale data. Record what was requested, what was displayed, and what actually happened (reload or re-check the record).

| Displayed state | Classification |
|---|---|
| Names the fallback (banner, date, error), and the fallback is documented or user-stated | Expected behavior |
| Could reasonably be read as success, current, or real data; Product or Hybrid target | Bug |
| Same; Project target, a requirement states the expected result | Bug if the result contradicts it |
| Same; Project target, no requirement states the expected result | Unconfirmed observation (name the requirement owner) |

- One false success is one finding: requested → displayed → actual. The missing error or stale-data indicator is part of it, not a separate absent capability.
- Priority comes from what actually happened, not from what was displayed:
  - Requested operation failed → the goal was not completed. The Medium row does not apply; the user was told it completed.
  - Requested operation completed, with extra mock or stale items shown → Low, unless stored data is affected.

## Priority

Only Bug, Usability problem, and Missing or incomplete functionality get a priority. Use exactly Critical, High, Medium, or Low.

Take the first row that matches:

| Level | Condition |
|---|---|
| Critical | A Core/MVP goal cannot be completed, or stored user data ends up wrong, duplicated, or lost |
| High | A non-core goal cannot be completed |
| Medium | The goal completes only after redoing earlier steps, or the user cannot tell whether it completed |
| Low | The goal completes; the user spends extra effort working out the next step, nothing is redone |

Reach and evidence strength go in the rationale. Discovery order never sets the level.

## Findings Entry

```
## F-<n>: <short title>
- Source: <run-id / observation ID>
- Affected: <page / action / flow ID>; user goal: <goal>
- Reproduction: reproduced <n> of <m> attempts after the original. Start state: <...>. Steps: <...>. Input: <...>
- Observed: <before → action → after>
- Expectation source: documented (<cite>) | user-stated (<quote>) | UI claim (<page's words>) | tester decision (<decided expectation>) | unknown
- Decision authority: explicit | delegated (<user's delegation, quoted>) | user-confirmed (<quote>) | n/a (source unknown)
- Expected: <from the expectation source | unknown>
- Result check: Input: <...>. Actual: <...>. Fit: <...>      (only if Result Correctness ran; otherwise n/a)
- Classification: Bug | Usability problem | Missing or incomplete functionality | Expected behavior | Unconfirmed observation
- Priority: Critical | High | Medium | Low | n/a
- Rationale: Impact: <what the user cannot do or must redo>. Goal disruption: <...>. Reach: <evidence | unknown>. Evidence: <n of m, direct/indirect>. Context: <Core/MVP | meaningful | interactive>.
- Evidence: <URL, before/action/after, screenshot ref only if needed>
- Uncertainty: <what is still unknown>
```

- **Reach** needs evidence: several tested instances, a shared logical page type, several states, or known usage. Otherwise write `unknown`.
- **Credentials** appear as references only, never values.
- **Technical causes** (cold start, race condition) are not evidence. Leave them out of Observed and Rationale.

## Reporting to the User

List findings grouped by priority level, then Unconfirmed observations, then Expected behavior. When the user asks for a fix order or release call, give the groups and state: "Fix order and release decisions are the product owner's."

## Rationalizations

| Excuse | Reality |
|---|---|
| "The lead wants no maybes" | Unconfirmed observation is a valid result. Reproduce to remove the maybe. |
| "One occurrence is enough to act on" | Reproduce when the environment allows. It takes one attempt. |
| "Priority stays the same either way" | Unreproduced findings have no priority. |
| "Common practice / heuristics / competitors do it" | Not a source. Without a delegation from the user it stays `unknown`. |
| "No doc says what the filter or sort should do, so Expected is unknown" | The chip or label is the page's own claim. Expectation source: UI claim; authority: explicit. |
| "The user delegated decisions, so everything is `user-stated (delegated)`" | Two fields. A page claim is `UI claim` / explicit; only your own judgement is `tester decision` / delegated. |
| "All requests returned 200 and it rendered fast, so it works" | That proves execution, not correctness. Check the result a second way. |
| "The user asked me to rank 1 to N" | Priority levels only. Fix order is the product owner's call. |
| "Every user on this path hits it" | Reach needs evidence. Otherwise `unknown`. |
| "It's a bug and a usability issue" | Split it into two findings. |
| "No document asks for a stale-data banner, so it can't be confirmed" | On a Product or Hybrid target the missing indicator is the false success. One finding, Bug. |
| "Anything weird is a defect" / "the requirement implies it" | Project target: no requirement states the expected result → Unconfirmed observation. |
