---
name: observation-toolkit
description: Use when browser testing requires reliable observation of transient, animated, asynchronous, or micro-state behavior (toasts, loading spinners, momentary disabled states, shimmers, rapid redirects, layout shifts) beyond ordinary static screenshots and single-state DOM inspection, using pre-tested reusable observers and structured event contracts.
---

# Observation Toolkit

## Overview

Provide reliable observation mechanisms for browser testing when ordinary screenshots, DOM inspection, or single-state observation can miss transient or otherwise difficult-to-observe behavior.

The toolkit contains **pre-tested reusable observer code and browser-level observation mechanisms**. The AI selects and uses existing observers. It must **not** invent or rewrite observer code during ordinary test execution.

---

## Core Principle

- The Product Tester determines **what must be observed**.
- The Observation Toolkit determines **how to observe it reliably**.

Use the smallest appropriate observation mechanism first. Escalate only when the current evidence is insufficient.

---

## Observer Library

Maintain a library of reviewed, pre-tested observers such as:
- **DOM mutation and attribute changes** (attribute changes, class toggles, text replacement).
- **Button and control state changes** (instantaneous disable/enable cycles, loading spinner toggles).
- **Form validation and submission states** (in-flight network indicators, field error displays).
- **Transient elements** (toasts, banners, flash notices, snackbars).
- **Visibility and appearance/disappearance** (modals, tooltips, dropdowns).
- **Element position and layout changes** (layout shifts, sticky transitions).
- **Focus, hover, and interaction states**.
- **Navigation and URL transitions**.

Observers observe browser-level behavior (standard Web APIs like `MutationObserver`, `IntersectionObserver`, `PerformanceObserver`) rather than framework-specific internals.

---

## Observer Reliability Requirements

Every observer in the library must:
- Have a bounded purpose and input contract.
- Use safe error handling (`try / catch`) where runtime errors are possible.
- Use explicit timeouts or bounded observation windows to prevent hanging.
- Clean up listeners, `MutationObserver`s, timers, and memory when finished.
- Return structured results instead of free-form text.
- Report partial or failed observation explicitly.
- **Never silently convert an observer error into a PASS.**
- Avoid changing product behavior beyond the minimum necessary observation hook.

---

## Runtime Execution

When a test requires observation beyond normal browser visibility:
1. Identify the required observation capability.
2. Select the existing tested observer or browser-level mechanism.
3. Install or start only the required observer before the triggering action.
4. Execute the relevant user action.
5. Collect the structured observation result.
6. Stop and clean up the observer.
7. Return the structured observation and any observer errors to the test log.
8. Interpret the evidence through the selected testing checks.

Do **not** write new ad-hoc observer code during test execution.

---

## Escalation Ladder

Use the least expensive reliable observation method first:
1. **Normal browser/page observation** (DOM snapshot, visible text, single screenshot).
2. **Existing page-side observer** (`MutationObserver`, event listener hook).
3. **Browser-level event/network/runtime observation** (network waterfall, console logs).
4. **Screenshot burst** around the relevant action.
5. **Short recording / frame analysis** when transient visual behavior cannot be established otherwise.

Do not capture video or large image sets when lower-cost evidence is sufficient.

---

## Transient State Observation

For states that exist only briefly, observation must be tied to the triggering action rather than relying on a later screenshot:
- Button loading or disabled state.
- Spinner, shimmer, or skeleton screen.
- Temporary toast or alert banner.
- Rapid redirects or interstitial screens.
- Short-lived validation messages.
- Layout shifts or transient overlap.

---

## Structured Result Contract

Observer results must communicate:
- Observer name/version
- Target or selector
- Status (`completed` | `failed` | `timed_out`)
- Events with relative timestamps
- Observer error status

### Example (Success):
```text
Observer: button_state
Target: button#submit-order
Status: completed

Events:
+8ms disabled=true
+11ms spinner=appeared
+126ms disabled=false
+129ms spinner=removed

Observer error: none
```

### Example (Failure):
```text
Observer: transient_element
Target: .toast-notification
Status: failed

Reason: target could not be resolved within 3000ms
Coverage: transient state not established
Observer error: TimeoutExceeded
```

> [!IMPORTANT]
> The Product Tester must treat observer failure as a **limitation**, never as evidence that the product behavior passed.

---

## Browser Controller Independence

The toolkit remains independent of any specific browser controller:
- Page-side observers can be injected through any browser mechanism that executes JavaScript in page context (Playwright, Puppeteer, Chrome DevTools Protocol, etc.).
- Browser-level evidence uses capabilities exposed by the connected controller.
- Never tightly couple testing methodology to a single proprietary browser driver.

---

## Boundaries

This skill does not:
- Invent observer code during a test run.
- Replace the Product Testing skill's interpretation or validation rules.
- Automatically record video for every action.
- Treat screenshots as the only source of truth.
- Treat observer success as proof that the product itself is functionally correct.
- Perform unrelated security testing.

