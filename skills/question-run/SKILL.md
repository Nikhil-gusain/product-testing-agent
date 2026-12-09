---
name: question-run
description: Use when a product-tester run has open uncertainties about what the product does - an optional field never left empty, a pointer-cursor image never clicked, Back never pressed, a refresh never done, a request whose use is unknown - and when the selected checks reach final status and the run is about to go to reporting.
---

# Question Run

## Overview

Every check leaves questions behind: the test that ran was close to the one that matters, but not the same. The Question Run turns those uncertainties into a ledger, tests each one last, follows up on what the answers reveal, and ends only when a full review of the latest results raises nothing new.

A question always belongs to one of the selected checks. It asks whether the UI is right (Surface), whether a feature really works and how (Everything Working), how a failure is handled (Errors), whether behavior fits the target (Product vs Project Quality), whether a request is needed and used (Loading Speed and Frontend Network Efficiency), or whether a result matches its input and the page's claim (Result Correctness). Anything else is not a question for this run: it goes under Noticed, not tested.

## During Every Check: Write Questions Down

Whenever an observation leaves something unverified, add a `Q-<n>` to the run's Question ledger (`../../schemas/question.md`) at once, then keep testing the current check. Don't stop to answer it.

Typical triggers:
- An optional field, a skipped step, or an omitted input (supplied ≠ omitted)
- Something that looks clickable (pointer cursor, card, image, icon) but was never activated
- Back, refresh, or navigating away and back that was never done after a state change
- A choice made early that a later step depends on
- A loading, disabled, or toast state whose timing was never seen
- A request whose necessity or use is unknown; a request repeated after navigating back
- A page claim (sort, filter, count, "nearest", "in stock") checked for one query only
- The same-looking component on another page

One question = one behavior under one set of preconditions. "Does the image open a gallery?" and "Does clicking the image navigate?" are two questions.

## When It Runs

Last. Start only when every selected check has a final status. Never interleave it with unfinished checks.

## Procedure

1. **Sweep.** Read the Log and records once more and add every question the checks left (see triggers). Every item you would still test, including leftovers listed in the Log, becomes its own `Q-<n> [<check>]` line under its page, never only a row in a to-do list.
2. **Organize.** Group by page; link multi-step questions to every page they touch. Merge only exact duplicates and keep both sources.
3. **Reconcile.** Mark a question `Answered` only if a recorded result matches it exactly: same page and component, same state and preconditions, same inputs (omitted vs supplied), same action, same expected outcome, with evidence of the result rather than the attempt. If any of these differs or is unclear, it stays open.
4. **Test.** Run every open question under its recorded preconditions, following the selected check's sub-skill (safety check before state changes, `../validation/SKILL.md` for suspected problems). Record action, result, state, evidence. A finding is an F-id linked from the question, never the question itself.
5. **Follow up.** After each result, ask what it reveals for the same check: a new state, a new screen, a contradiction, a dependency. Each one becomes a new Q with `Parent: Q-<n>`, added to its page group and tested in this same Question Run.
6. **Final review.** When nothing is open, read the latest results once more and ask whether any of them raises a new question for a selected check in scope. One new question → back to step 4. Stop only when a complete review adds **zero** new questions. An empty queue alone isn't the stop condition.

## Statuses

| Status | Use when |
|---|---|
| Answered | An earlier result matches exactly (step 3); cite it |
| Tested | Executed now; result and evidence recorded |
| Needs user input / Requires authorization | Only the user can unblock it: HI item with resume point |
| Blocked | A prerequisite the tester may still obtain is missing |
| Inconclusive | Executed, but the evidence decides nothing |
| Not tested | The AI cannot perform or observe it with the available tools (SMS, phone call, physical device, screen reader audio, a reminder due in 24 h). Name the missing capability. Skipped automatically, no HI item |

**Not tested is only for what the AI cannot do or see.** If the browser, DOM, network log, screenshots, test mailbox, or an approved account can reach it, it is tested. Time, repetition, a looming deadline, or "it's probably the same" are never reasons for Not tested.

## Bounds

- Scope and selected checks bound the questions. Load testing, security probes, and unselected checks (accessibility, security) never become questions: they go to Noticed, not tested.
- A follow-up must come from an observed result, not from imagination. "What if the server is down for a week?" is not observable; "the empty-email signup reached 'Verify your email' with a blank address: can it be skipped?" is.

## Record in the run

Question ledger lines per `../../schemas/question.md`. Header line in Check coverage:
```
- Question run: Complete (<n> answered, <n> tested, <n> blocked/HI, <n> inconclusive, <n> not tested); final review added 0 new questions
```

## Rationalizations

| Excuse | Reality |
|---|---|
| "Signup was tested, including email validation" | Supplied ≠ omitted. Leaving the optional email empty is its own question. |
| "The lightbox on the product page works, so images are clickable" | Another page, another component. Not an exact match. |
| "Booking edit + reload passed, so Back is fine" | Different action. Test Back. |
| "The queue is empty, so the run is done" | Run the final review. Done means it added zero questions. |
| "The answer is surprising, so it goes to validation and that's it" | Validate it, and also ask what it reveals: those are follow-up questions. |
| "Owner wants it wrapped, I'll mark the rest Not tested" | Not tested is for what the AI can't do or see. Test the rest. |
| "No SMS, so it's an HI item" | The AI can't observe it: Not tested, auto-skipped, no HI item. |
| "Every page could raise more questions forever" | Only observed results in scope, for a selected check. That set runs out. |
