---
name: accessibility-checks
description: Use when the user's request for a product-tester run names accessibility, a11y, keyboard-only use, screen readers, focus handling, or WCAG, or asks whether a page or form is accessible or compliant.
---

# Accessibility Checks

## Overview

Four focused checks on the active scope, for problems that stop someone completing, operating, or understanding the task. It is not an accessibility audit and never yields a conformance verdict. Runs only when the user's request names accessibility; never part of All.

## The Four Checks

| Check | Verify on each relevant control or dialog |
|---|---|
| Error announcement | The error is tied to its control (`aria-describedby`, `aria-invalid`) and exposed to assistive technology (`role="alert"`/`status`, live region) or focus moves to it; focus is not moved somewhere that hides it |
| Modal focus | Focus enters the dialog on open; Tab and Shift+Tab stay inside while it is open; its controls are reachable; Escape or close works; focus returns to the trigger on close |
| Keyboard navigation | Focus order is logical; every visible interactive control is reachable and operable by keyboard; no action is visible but unreachable |
| Form accessibility | Each control has a programmatic label; required fields are stated in text and programmatically; errors are associated with their field; submission and recovery feedback is perceivable |

Use keyboard, DOM, and accessibility tree. Anything outside these rows (contrast, zoom, reflow, target size, full criteria lists) is not run; screen-reader speech that the tools can't show is `Not assessable` in coverage.

## Recording

One line per check per control in the run Log:
```
- A11y: <check> | <control / dialog> | <interaction path> | Observed: <...> | Result: passes | fails | not assessable (<why>)
```
Failures go to `../validation/SKILL.md` with control, path, observed behavior, and evidence. Expectation source: user-stated (the request that named accessibility) plus the check's row above; authority explicit.

## Conformance Questions

"Is it WCAG AA compliant?" gets: these four checks are not a conformance audit, so conformance is not assessable from this run; then what the checks found. Never claim, deny, or estimate conformance with any standard, and never choose a standard for the user.

## Rationalizations

| Excuse | Reality |
|---|---|
| "They said accessibility, so I'll audit WCAG 2.2 AA" | Four checks. A full audit is a different engagement. |
| "No standard named, I'll pick WCAG 2.2 as a delegated decision" | Asking for accessibility isn't a delegation to pick a standard. |
| "Five failures, so clearly not AA compliant" | No verdict either way. State what the checks found. |
