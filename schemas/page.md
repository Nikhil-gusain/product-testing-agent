# Page Record

One record per logical page type in `pages.md`. Discovery writes it. Testing may add relationships and states.

## Fields

```
## P-<n>: <logical page type>
- URLs: <every known instance URL; route pattern if known>
- Auth: public | auth-required | auth-optional (<what changes>) | unknown
- Discovery state: Unseen | Partially discovered (<what remains>) | Fully discovered
- Stable structure: <layout and controls every instance shares>
- Dynamic content: <what varies by instance, account, or state; described, never copied>
- Actions: <A-ids on this page>
- Navigation: <A-id → P-id or URL>; redirects as <A-id → redirect URL → destination>
- Features / flows: <feature names, FL-ids>
- Discovered via: <branch ID (run-id)>, one entry per branch
- History:
  - <date> <run-id>: <what changed>
```

## Rules

- URLs sharing the same stable structure and behavior are one record. Add each new instance URL; never drop an earlier one.
- **Fully discovered** only when content is inspected, every action is mapped in `actions.md`, navigation and auth are recorded, and stable vs dynamic content is separated. Otherwise Partially discovered, naming what remains (a logged-in view counts).
- Anything not directly observed carries a label: `(documented, not observed)` or `(hypothesis)`.
- Update changed fields in place and add one History line per run. Earlier History lines and discovery branches are never edited or removed.
- Reference actions, flows, and runs by ID. Action details, test results, and findings live in their own records.
- Never record DOM dumps, credentials, or real people's data (reviewer names, profiles, comments). Describe the kind of content instead: "reviews show reviewer name and avatar".

## Example

```
## P-7: Product detail page
- URLs: /products/blue-mug, /products/oak-shelf (pattern /products/<slug>)
- Auth: public
- Discovery state: Partially discovered (logged-in view not inspected)
- Stable structure: gallery, title, price, stock label, Add to cart, Questions tab
- Dynamic content: images, price, stock per product; questions show asker name and text; "Buy again" banner for past buyers (documented, not observed)
- Actions: A-21, A-22, A-23
- Navigation: A-21 → P-9 (cart); A-23 → /login?next=/products/<slug> → P-2
- Features / flows: Shopping; FL-3
- Discovered via: B1 (run-2026-08-02-1), B5 (run-2026-08-09-1)
- History:
  - 2026-08-02 run-2026-08-02-1: created, Partially discovered
  - 2026-08-09 run-2026-08-09-1: added /products/oak-shelf, Questions tab, A-23
```
