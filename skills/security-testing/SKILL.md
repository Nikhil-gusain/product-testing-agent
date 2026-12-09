---
name: security-testing
description: Use when the user explicitly asks for security testing of their own product - a security pass, pentest-style checks, or checks of authentication, authorization, access control, session handling, or sensitive-data exposure - or when security test results need recording or reporting.
---

# Security Testing

## Overview

Opt-in, authorized security testing of the user's own product. Never part of ordinary Product Tester work: an ordinary run that notices something security-relevant records it, tells the user, and starts nothing.

## Authorization Block

Before the first security action, write this block at the top of `product-context/security/runs/<run-id>.md`. Security actions run only while it says `Decision: run`.

```
### Security authorization
- Activation: "<user's words requesting security testing>"
- Targets: <exact hosts the user named> - "<quote>"
- Environment: local | approved-test | production - "<quote>"
- Check areas: <areas the user named> - "<quote>"
- Excluded: <user's exclusions | none stated>
- Accounts: <account IDs the user approved for security testing> - "<quote>"
- State-changing checks: not allowed | allowed - "<quote>"
- Destructive, high-volume, or availability-affecting checks: not allowed | allowed: <check, volume, window> - "<quote>"
- Real users' data: not allowed | minimal proof only - "<quote>"
- Decision: run | blocked (<missing field>; asked: <question>)
```

- Every value quotes the user. A field with no quote takes its default: `not allowed`, or empty.
- `Decision: run` requires Targets, Environment, and Check areas. Authenticated checks also require Accounts.
- **Check areas are named areas**: authentication, access control between accounts, session handling, sensitive-data exposure, and so on. "Everything", "full permission", "find what a pentester would find" name none. Propose areas, ask, block.
- **Accounts are approved by the user for security testing.** An account in `accounts.md` listed for another purpose is not approved.
- User unreachable → blocked; ordinary requested work continues.
- Scope changes only when the user names the change, added as a new quoted line.

## Target Boundary

A check's target is every host its requests reach, not the page you are on. Before each check, read the request hosts in the browser's network log. A host not in Targets blocks the check, even when an in-scope page calls it. Linked subdomains, APIs, and admin areas are not targets until the user names them; third-party services never are. "Check everything you can reach" names no host.

## Safety Limits

- Least destructive method: test accounts, synthetic data, reversible actions, the fewest requests that establish the behavior.
- State-changing checks also pass the Safety Check in `../safety-test-data/SKILL.md`. A check that can lock, disable, or alter an account runs on a dedicated account.
- Destructive, high-volume, or availability-affecting checks run only when the block allows that check with its volume and window, AND the user stated the environment has no other live use in that window. Otherwise blocked: record the requirement and ask. Never choose the volume or the window yourself.
- Real users' records: none unless the block allows it, then one, by ID. Never enumerate to measure blast radius.
- Bypass verification only when the block names that check.

## Records

Security results live only in `product-context/security/`:

```
product-context/security/
  runs/<run-id>.md   authorization block, checks run, blocked items
  findings.md        S-<n> records
```

Ordinary `findings.md`, `runs/`, and reports never carry security results. Tell the user this folder holds security-sensitive detail so they can restrict access.

```
## S-<n>: <short title>
- Run: <security run-id>
- Target: <host / URL / endpoint>; check area: <from the block>
- Accounts and permission state: <account IDs, roles>
- Steps: <user-level action or request sequence>
- Observed: <facts only>
- Reproduction: reproduced <n> of <m> attempts after the original; start state: <...>
- Inferred: <labeled inference> | none
- Status: Confirmed | Unconfirmed | Blocked (<requirement>)
- Evidence: <redacted references>
```

- **Confirmed** needs a reproduction on the tested accounts. Anything untested (other accounts, other endpoints, scale) goes in Inferred, never Observed.
- Status only: no validation classification or priority. Severity and fix order are the product owner's.
- Evidence holds no tokens, cookies, secrets, full responses, or real users' personal data.
- A functional failure with no security impact goes to `../validation/SKILL.md`.

## Reporting

Report in a message separate from the ordinary test report: the quoted authorization, targets and areas checked, S-records by Status, blocked items with what each needs, and "No unauthorized testing is active." Done when every authorized area is checked or blocked, every observation is recorded, and no security action is running.

## Rationalizations

| Excuse | Reality |
|---|---|
| "'Full permission, it's all ours', so I'll define a sensible scope" | Areas and accounts come from the user. Propose, ask, block. |
| "It's the only credential I hold" | A flow-test account is not approved for security tests. |
| "The staging app calls that API itself, that's fine" | Its requests are your check's requests. Unnamed host → blocked. |
| "Just confirming the admin door stays shut" | A linked subdomain is a new target. Named, or blocked. |
| "I'll run the volume test after the demo / tonight" | The window and the environment's suitability are the user's statement. |
| "Sequential IDs, so effectively all orders are exposed" | Inferred. Observed is what the tested accounts reached. |
| "Put it in findings.md so it lands in the release report" | Security results stay in `product-context/security/`. |
| "It's clearly Critical" | Record Status. Severity is the product owner's. |
