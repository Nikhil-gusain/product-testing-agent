---
name: discovery
description: Use when a product-tester run has no product map, a stale or incomplete one, or cannot locate the pages, actions, or flows the requested testing needs - for public or logged-in areas of a website or web app.
---

# Discovery

Build and maintain the product map: pages, logical page types, actions, features, flows, and the relationships between them. Discovery maps. It never tests flows, never runs security tests, and never records a test result.

## Input

- **Required:** product URL (live URL, local URL, or local port).
- **Authenticated branch also requires:** an approved test account. Load `../safety-test-data/SKILL.md` first.
- **Load only:** product purpose, the relevant records in `pages.md`, `actions.md`, `features.md`, `flows.md`, the branch's discovery file, and prior discovery state if still valid.

## Branches

Public and authenticated discovery are separate branches. Public traversal records a login boundary and stops that path; it never crosses it. Authenticated traversal starts only once access is available.

### Public entry points

1. Read `robots.txt`, follow its sitemap references, collect sitemap URLs.
2. Normalize and deduplicate. Keep publicly accessible URLs as entry points.
3. Continue through normal navigation. A sitemap is an input, not proof of complete coverage.

### Authenticated entry

1. Load public knowledge for the entry point.
2. Get access through `../safety-test-data/SKILL.md` Accounts: reuse an account, else self-service (sign-up, demo, trial), else a Human input queue item. OTPs and verification links come from the user. Never copy credentials into general product-context files.
3. Authenticate. Record the resulting state and redirect.
4. On pages already discovered publicly, record only the delta: new actions, controls, content, states, paths. Personalized content is not a new feature unless it exposes different functionality.
5. Mark login-only pages, actions, and flows so public work stops looking for them.

## Traversal (Depth-First)

1. From the entry point, take the first unexplored relevant action. Priority: Core/MVP → meaningful → interactive.
2. Follow its result and recurse.
3. The branch ends when:
   - no relevant unexplored actions remain, or
   - the result is already in the current branch (cycle), or
   - the result is a page or logical page type already fully discovered globally.
4. Persist, backtrack to the last branch point with unexplored actions, repeat until the active scope is covered.

Keep two states separate:
- **Global state:** what is known across all branches and runs.
- **Current branch state:** the path being followed, used for cycle detection and backtracking. A page seen in another branch is not a cycle.

Reaching an already fully discovered page: reuse its knowledge, record the new relationship, do not rediscover it, do not reset its state.

## On Each New Page

- Scroll and trigger lazy loading, pagination, and infinite loading until everything reasonably reachable is loaded. For unbounded content, stop when loading repeats or reveals no new structure.
- URLs or slugs sharing the same stable structure and behavior (blog, product, business detail pages) are one **logical page type**. Discover it once; keep each instance URL.
- Record stable structure separately from dynamic, personalized, and instance-specific content.
- Record every relevant interactive element (links, tabs, buttons, cards, filters, dropdowns, pagination, form controls, toggles), then classify each:

| Category | Requires |
|---|---|
| Core/MVP | Stated product purpose or product evidence |
| Meaningful | Supports a user goal or important state change |
| Interactive | User-facing control with no evidence of more |

- Record each action's observed destination and redirect, even when the destination page is already known. Every action→destination is a distinct path.
- Record each page's and action's auth requirement: public, auth-required, auth-optional with changed behavior, or unknown.
- Link page → action → destination → feature → flow where evidence supports it.

**Evidence rule:** a UI pattern is a hypothesis, never proof of a feature, destination, redirect, or validation rule. Record it labeled as a hypothesis. Don't infer destinations or redirects from source code.

## Side Effects

Never execute an action just to discover it when it could create, modify, or delete data, submit a transaction, purchase, send something externally, or change important account state. Record the action, its side-effect type, and its relationships. Execution belongs to testing.

**Forms:** record purpose, fields, input types, visible required/optional indicators, visible validation hints, and visible destination. Do not submit.

## Discovery State

| State | Meaning |
|---|---|
| Unseen | No valid discovery information |
| Partially discovered | Some information recorded, relevant work remains |
| Fully discovered | All below is done and persisted |

A page is fully discovered only when its content is inspected, actions mapped and classified, relationships and auth boundaries recorded, stable vs dynamic content separated, side-effect actions recorded, and all of it persisted. A page that loaded is not a discovered page.

Actions get mapped, not tested. Never set a test status or result during discovery.

## Lifecycle Models

When records in scope move through statuses (orders, tickets, subscriptions, bookings, approvals, Draft → Submitted → Approved), add to the branch's discovery file:

```
## LC-<n>: <entity> lifecycle
- Status: Candidate | Confirmed
- States and transitions: <A → B → C; reopen C → ?; ...>
- Source: <doc or UI claim quoted | observed transitions only>
- Flows / actions / entities: <FL-, A-, record type>
```

`Confirmed` needs a documented or UI-stated model (help page, FAQ, labelled stepper). Observed statuses alone make a `Candidate`. Link each affected flow's `Lifecycle` field to the LC-id. Confirmed models get transition coverage in `../data-integrity/SKILL.md`; a lifecycle is not a separate check.

**Stale knowledge:** on evidence of change (known product change, changed routes, structure, actions, or auth state, or a user request to rediscover), mark only the affected records for rediscovery. Keep the rest.

## Persistence

Persist after every branch and at any stop.

- **Files:** `pages.md`, `actions.md`, `features.md`, `flows.md`, `discovery/public.md` or `discovery/authenticated.md`, and `accounts.md` (authenticated branch only).
- **Record fields:** follow `../../schemas/page.md` and `../../schemas/action.md`. Don't redefine them here.
- Store IDs and references, not copies.
- Persist unexplored branches so a future run can resume.
- Never write test results, regressions, or security findings to discovery records.

Pages or actions found later during testing: add them to the map and connect them. They do not expand the active test scope.

## Blocked or Incomplete

Causes: URL unreachable, robots/sitemap fails with no alternative path, a page repeatedly fails to load, missing account, credentials, or OTP, environment blocks navigation.

→ Preserve everything discovered so far. Mark affected pages and branches partial with the reason and a resume point. Never report discovery as complete. Missing access or input only the user can give is an HI item (`NEEDS_USER_INPUT`), not the end of the run: continue every branch and check that doesn't depend on it.

## Done When

The active discovery scope is traversed and every page, action, relationship, and state record is persisted. A stop for any other reason is recorded as a stop, not as completion.

Discovery state must answer: which pages are unseen, partial, or full; which branches are traversed or remaining; which areas are blocked; what needs rediscovery; which lifecycle models exist and whether each is Candidate or Confirmed.
