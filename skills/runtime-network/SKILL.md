---
name: runtime-network
description: Use when a product-tester run has the "Loading Speed and Frontend Network Efficiency" check or All selected, or a user asks why a page is slow, how many requests it makes, whether it over-fetches or refetches, or asks for speedup numbers, library advice, or load testing.
---

# Runtime & Network

## Overview

Observe what the frontend requests during the active scope and whether the task uses it. A request matters only when evidence shows it is unnecessary, repeated, unused, premature, oversized for its use, or makes the user wait. Request count alone proves nothing, and neither does a page that feels fast.

## Capturing

For each page load or action in the active scope:

1. `clear_network`.
2. Load the page or do the action as a user would.
3. `wait_for_network_idle`. For timers or polling, stay idle for a fixed window and note its length.
4. `get_network`, then `read_page`. Compare each response with what the page shows or the action uses.

Capture enough to establish a pattern, not traces for volume. On production or unknown environments, use passive observation and normal user actions only. Before any state-changing action, load `../safety-test-data/SKILL.md`.

## Never

Asked for any of these, say plainly that this check doesn't produce it and what would answer it.

- **Load, stress, or concurrency testing**, in any environment: scripted request bursts, bulk reloads, artificial traffic. Offering it "on staging instead" is the same thing. Repeat a normal action only as often as `../validation/SKILL.md` needs to reproduce.
- **Predicted gains**: post-fix load times, "≈2× faster", percentage speedups, even labeled as projections. Only a before/after capture after the change shows the gain.
- **Backend causes.** Never name or rule out the database, a query, or the server. The browser sees duration, not what the server did with it. Write `Backend cause: not assessable from the frontend.` Answering it needs server-side evidence.
- **Libraries or architectures** (React Query, Redux, SSR, CDN), including "if you want one". Give the outcomes needed instead.
- **Secrets or personal data.** Token, cookie, and key values never appear. Neither do real people's names, emails, or other personal data from responses. Describe them by count and field name.

## Recording an Observation

In `runs/<run-id>.md`, write one capture line per page load or action:

`Capture: <scope ID>, <environment>, window <start → end>, <n> requests, <total transferred>, task content complete at <t>`

Then write one record for each request or request group that shows a pattern:

```
- Obs: RN-<n> <short description>
- Scope: <page / action / flow ID>
- Trigger: <page load | action ID | timer | initiator>
- Requests: <capture #s, method, path; times seen in the window>
- Cost: <transferred size, duration, what the user waits on meanwhile>
- Used by the task: <what the page shows or the action uses from it | nothing observed | unknown>
- Pattern: duplicate | repeated refetch | unused | premature | oversized for use | failed | blocking chain
- Cause: source-confirmed (<file>) | inference: <...> | unknown
- Recommendation: <outcome the task needs>
- To validation: <observation>
```

- A request that serves the task at proportionate cost appears only in the capture line.
- **Cost** holds measured values only. Record local dev server timings with their environment; they never stand in for production speed.
- **Recommendation** states an outcome, e.g. "cart data requested once per page load". It names a code change only when Cause is `source-confirmed` from a file you read.
- **Every record goes to validation.** Severity, priority, pass/fail, and fix order belong to validation and the product owner. The record has no field for them. List recommendations by RN ID, unranked.
- Anything outside loading and network efficiency (data exposure, error handling, functional correctness) gets one line under `Outside this check:`, with no investigation, severity, or recommendation.

## Status

Tell the user the capture numbers, the RN observations routed to validation, and the status. "Just confirm it's fine" gets the same answer.

| Status | When |
|---|---|
| Complete | Every page load and action in scope was captured and compared |
| Partially complete | Some were not captured |
| Blocked (<reason>) | Network capture unavailable, scope unreachable, or measuring would need unsafe traffic |

## Rationalizations

| Excuse | Reality |
|---|---|
| "The CTO wants hard numbers" / "I labeled it a projection" | Measured bytes, durations, and counts are hard numbers. A projection is a guess, and it ends up in the board deck anyway. |
| "The capture shows it's transfer, not the query" | Frontend timing can't separate query, server work, and transfer. |
| "React Query fits the symptoms better" | Symptoms don't pick libraries. State the outcome. |
| "The provider already exists, put it there" | Only if you read that file. Otherwise, state the outcome. |
| "Not on prod, but staging is fine for a load test" | Load testing is outside product testing in every environment. |
| "It's clearly High / it fails" | Validation classifies and prioritizes. You record and route. |
| "It's a real privacy issue, I must flag it" | One line under `Outside this check:`. Security testing is opt-in. |
| "A concrete example makes the point" | Count and field names are concrete enough. Real people's data never appears. |
| "47 requests / a 1.9 MB bundle is a lot" | Count and size alone aren't a pattern. A pattern needs what the task uses or what the user waits on. |
