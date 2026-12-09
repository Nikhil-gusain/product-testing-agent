---
name: universal-baseline
description: Use when a product-tester run evaluates or supplements page observation with universal quality baselines - checking always-on navigation, links, and general interactions, activating conditional baselines (forms, long pages/back-to-top, auth, modals, search, pagination, file uploads, filters/sorts, feedback/toasts, empty/loading/error states), maintaining the Product Baseline Ledger, testing distinct UI variants, and running the end-of-exploration gap pass.
---

# Universal Baseline

## Overview

Define the universal product-level and page-level baseline checks that apply during normal Product Tester execution regardless of product niche.

The Universal Baseline is a reusable quality floor. It does not require every product to contain every feature. The tester determines applicability from the observed product and activates conditional baselines only when the relevant capability, component, or page characteristic exists.

The Universal Baseline supplements product-specific testing. It must never replace the user's selected testing check, scope, or product-specific flows.

---

## Baseline Model

Use three distinct layers:

### 1. Always-On Baseline
These checks apply to the normal web product surface and are evaluated during page observation even when no specialized feature is present.

#### Navigation and Links
Check, when the corresponding destination or element exists:
- Logo or primary brand link returns to the intended home, product root, or primary dashboard.
- Primary navigation links lead to correct destinations.
- Internal links are not obviously broken, dead, or pointing to unintended destinations.
- Footer links work when a footer is present.
- Browser back and forward behavior is not broken by the product.
- Page title is present and meaningful.

#### General Interaction
- Visible actionable controls perform the action they advertise.
- No obvious dead buttons, dead links, placeholder actions, or misleading controls.
- Sticky, fixed, or floating UI does not obscure important content or actions.
- Obvious runtime errors, console exceptions, or uncaught UI errors are not left visible.
- Obvious development placeholders, debug text, or unfinished controls are not presented as completed features.
- Basic responsive behavior is usable at the tested viewport.

### 2. Conditional Baselines
Activate a conditional baseline when the corresponding capability or condition is observed on a page.

#### Form Baseline
When a form is present:
- Required fields are enforced.
- Empty and invalid submissions are handled gracefully.
- Validation messages clearly identify what needs correction.
- Submit/loading state is visible when processing takes time (use `skills/observation-toolkit/SKILL.md`).
- Repeated submission does not create unintended duplicate actions.
- Success and failure states are clearly communicated.
- User-entered data is preserved after validation failure where reasonably expected.
- Resulting state matches what the product communicates.

#### Long-Page Baseline
When a page is sufficiently long that repeated upward scrolling creates material friction:
- A back-to-top mechanism is available, or the product provides an effective equivalent.
- The mechanism returns to the intended top position smoothly.
- The control does not cover important content or primary actions.
- Fixed/sticky controls do not obstruct scrolling.
*(Note: A missing back-to-top control is a UX improvement opportunity, not an automatic defect, unless page length and context make its absence materially harmful.)*

#### Authentication Baseline
When authentication exists:
- Login behavior is functional.
- Logout cleanly terminates the authenticated session.
- Protected content is guarded correctly after logout or session expiry.
- Authentication failures are communicated clearly.
- Password/account recovery is checked when provided.
- Post-login and post-logout navigation matches expected flows.

#### Modal and Dialog Baseline
When modals, drawers, dialogs, or overlays appear:
- They open and close reliably.
- Dismissal controls (close button, backdrop click, Escape key) work as expected.
- Important background actions are properly blocked or accessible per design pattern.
- The overlay does not trap or leave the page in an unusable state upon close.

#### Search Baseline
When search exists:
- Valid searches return results when matching content exists.
- Empty queries behave intentionally.
- No-results states are understandable and offer recovery paths.
- Clearing or resetting search works when provided.
- Results accurately correspond to the submitted query.

#### Pagination and List Navigation Baseline
When pagination, infinite scrolling, tabs, or list navigation exists:
- Navigation between result states works.
- Boundary conditions (first page, last page) behave correctly.
- Current page / state is clearly indicated.
- Items are not skipped, duplicated, or unexpectedly reset.

#### File Upload Baseline
When file upload exists:
- Expected file types are accepted.
- Unsupported or invalid files are rejected with clear error feedback.
- File size or count constraints are communicated.
- Processing/uploading state is visible.
- Uploaded state matches what the product communicates.

#### Selection, Filter, and Sort Baseline
When selection, filtering, or sorting exists:
- The control changes the relevant result or state.
- Active filters and sort options are represented accurately (active chips, highlighted states).
- Clearing or resetting filters works.
- Displayed result count and order match the active control state.

#### Notifications, Toasts, and Feedback Baseline
When transient or persistent feedback is used:
- Action outcomes are clearly communicated.
- Feedback does not falsely claim success on failure.
- Notifications do not permanently block essential controls.
- Auto-dismissal and manual dismissal behave properly.

#### Empty, Loading, Error, and Recovery Baseline
When an asynchronous, data-driven, or stateful feature is present:
- Loading state is shown when operations are not instantaneous.
- Empty states explain what is shown and what can be done next.
- Failure states are understandable.
- Retry or recovery is available when reasonably possible.
- The product does not leave the user in an ambiguous state after an error.

### 3. Product-Specific Testing
Continue normal product-specific flow testing for the selected scope (`skills/flow-testing/SKILL.md`).
The conditional baseline checks the general quality of the capability, while product-specific testing checks whether that capability fulfills the product's actual requirements and user goals.

---

## Page Observation Rules

### First Encounter
1. Identify global header, navigation, brand/logo link, footer, and shared UI.
2. Initialize the **Product Baseline Ledger** in the active run file.
3. Check always-on baseline for the initial page.
4. Detect capabilities that activate conditional baselines.

### Subsequent Pages
1. Run always-on checks relevant to that page.
2. Run conditional baselines for capabilities newly encountered on that page.
3. Compare shared components with the Product Baseline Ledger.
4. Skip global checks that have already been adequately verified for the same implementation and context.
5. Re-test when the page uses a different component variant, state, role, or responsive layout.

---

## Product Baseline Ledger

Maintain a run-level ledger of universal checks and their coverage in `runs/<run-id>.md`:

```markdown
## Product baseline ledger
- [Check / Baseline]: <PASS | FAIL | NOT YET TESTED | NOT APPLICABLE | BLOCKED | OBSERVATION>
  - Context / Variant: <e.g., Shared header variant A, mobile viewport>
  - Verified on: <URLs / Page IDs>
  - Evidence / Finding: <notes or F-id>
```

### Coverage States:
- `PASS`: Verified and working correctly.
- `FAIL`: Broken or materially defective (routed to validation).
- `NOT YET TESTED`: Activated by page capability but not yet verified.
- `NOT APPLICABLE`: Capability does not exist in the tested scope.
- `BLOCKED`: Prerequisite missing or inaccessible.
- `OBSERVATION`: Noticed behavior or UX improvement opportunity.

---

## Global Verification & UI Variants

A shared behavior may be verified once when the implementation is genuinely shared. Do not assume reuse when there is evidence of multiple implementations:
- Public header vs. Authenticated dashboard header.
- Desktop navigation vs. Mobile drawer navigation.
- Customer form vs. Admin form.
- Standard page layout vs. Checkout / Onboarding specialized layout.

When a variant differs materially, record a separate ledger entry.

---

## End-of-Exploration Gap Pass

After normal discovery and selected testing work is substantially complete, review the Product Baseline Ledger:
1. Identify any always-on checks still untested.
2. Identify conditional baselines activated by discovered capabilities but not yet tested.
3. Identify context or variant coverage gaps.
4. Perform targeted verification for the minimum set of pages and actions needed to close meaningful gaps.
5. Do not restart whole flows solely to check a single baseline item.

---

## Finding Classification Rules

- **Confirmed Defect:** Observed behavior is incorrect, broken, misleading, obstructive, or harmful to the user task (e.g., floating Back to Top covers the primary checkout CTA).
- **UX Improvement Opportunity:** Baseline convention is absent or could be improved, but is not demonstrably broken (e.g., very long documentation page has no Back to Top button).
- **Not Applicable:** The capability does not exist on the page.

---

## Boundaries

This skill does not:
- Perform security testing.
- Replace dedicated accessibility or flow testing.
- Replace Runtime & Network analysis.
- Assume a feature exists merely because it is common elsewhere.
- Automatically expand a bounded user request into full-product testing.

