---
name: usability-testing
description: Use when a product-tester run must judge whether the intended user can understand and complete a goal in the active flow - findability, clarity of labels and feedback, misleading success or silent state changes, friction, repeated work, lost context after redirects or login, error recovery - or when asked for a UX review, teardown, or usability findings on a website or web app.
---

# Usability Testing

## Overview

Judge whether the intended user can understand and complete the active goal, using only what the interface actually did. The output is observations and inferences routed to validation. Validation assigns classification and severity.

## Define the Goal First

Write this in the run before assessing:

```
- Target type: Product | Project | Hybrid (from the router)
- Goal: <what the user is trying to get done>
- Goal source: user-stated | brief (<requirement / AC IDs>) | provisional (inferred from <product evidence>)
- Start state:
- Required result:
- Path: <smallest set of steps from start to result>
- Context that should survive the path: <e.g. selected item, dates, entered data>
```

No persona or product purpose given → the goal is provisional, and no claim depends on a specific persona.

**Target type sets what the goal covers:**
- **Product:** the intended user's goal, including ongoing use of the product.
- **Project:** only what the brief's user-facing requirements, acceptance criteria, or stated user goal cover. Goal source is `brief`. The path ends at the brief's required result.
- **Hybrid:** Project rules for what the brief covers, Product rules for the rest.

## What to Assess at Each Step

| Area | Check |
|---|---|
| Clarity | The capability can be found from where the goal starts; labels describe the action; the next step is evident; errors name the field and the fix |
| Effort | Unnecessary steps; re-entering or re-selecting something already given |
| Feedback | What the interface reports matches what happened: success only when the result persisted, failures and unrequested changes shown, completion visible. A mismatch is a usability record even when it is also a functional failure |
| Continuity | Redirects, login, and modals keep the goal's context; no loops; no drop to a generic page |
| Recovery | After a failure the user can correct and continue without restarting |
| Goal completion | The result is reached and the user can tell it was reached |

**Friction** is effort, ambiguity, repetition, interruption, or lost state that materially affects the goal. A step with a visible purpose (review screen, verification code, confirmation dialog) is not friction by itself.

Assess only the active flow. Things noticed elsewhere go to product-context as untested notes.

**Accessibility** (programmatic labels, focus trapping, announcements, keyboard-only use) is `../accessibility-checks/SKILL.md`, run only when the user names accessibility. Otherwise record such issues under Noticed, not tested `(Accessibility checks, not selected)`, not as U records.

## Recording an Observation

One record per observation in `runs/<run-id>.md`:

```
- ID: U<n>
- Step: <path step>
- Area: clarity | effort | feedback | continuity | recovery | goal completion
- Basis: <goal | requirement or AC ID>
- Observed: <exact behavior, before and after>
- Inference: <what the user must do next, or cannot do next, because of it>
- Evidence: <URL, screenshot, action ID>
- To validation: yes | no
```

Example:

```
- Observed: After login, landed on /. Restaurant, date (Sat 3 Oct), time (19:30), and party size (4) no longer selected.
- Inference: User must search for the restaurant again and re-select date, time, and party size to continue.
```

- **Project target:** Basis cites a requirement, acceptance criterion, or the brief's stated user goal. Nothing to cite → an untested note for product-context, not a record.
- The record has no severity or priority field. When the user asks for severity, write `Severity: pending validation` and route the observations to validation, which assigns it.
- **Visual issues** are recorded only when the Step and Inference fields can name a specific effect on the task. Styling, brand, font, spacing, and alignment notes that can't are not recorded.
- **Numbers** are only values you measured (a timed spinner, a count of re-entered fields). For impact like conversion or abandonment rates, name the metric that would measure it.

## Done or Blocked

**Done** when every path step has been assessed in each area and every observation is recorded.

**Blocked** when the goal can't be established, the flow can't be reached, or the state can't be reproduced. Keep what was recorded.

## Rationalizations

| Excuse | Reality |
|---|---|
| "The user asked for severity" | Validation assigns severity. Route the observations there. |
| "Make it punchy / convincing" | Convincing = exact observed behavior + what the user must do because of it. |
| "Users will give up / call the restaurant" | The Inference field states what the user must or can't do next. |
| "It's visual, but still worth listing" | Only if it changes what the user can do at a named step. |
| "Add a user-psychology paragraph (trust, anxiety)" | Name the observable interaction pattern and what the user can or can't tell from it. Feelings need user evidence. |
