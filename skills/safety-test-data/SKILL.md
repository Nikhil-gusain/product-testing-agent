---
name: safety-test-data
description: Use when a product-tester run is about to create, edit, delete, submit, send, pay, or change account settings, needs a test account or login, creates or reuses test data, or must decide whether an environment is safe to change.
---

# Safety & Test Data

## Overview

Decides whether a state-changing action may run, with which account and data, and records the outcome so later runs can reuse it. Normal testing never modifies real production data or triggers real-world effects.

## Safety Check

Before every state-changing action, write this block into `runs/<run-id>.md`. The action runs only if the block says `Decision: run`.

```
### Safety check: <action ID or description>
- Environment: local | approved-test | production-or-unknown
- Environment evidence: <"localhost:<port>" | the user's words approving this environment for testing, quoted | none>
- In active scope: yes | no
- Side effect: create | modify | delete | submit/publish | send | payment | account-state | external
- Reversible: yes (how) | no
- Account: <account ID from accounts.md>
- Data: <test-data ID | "will create">
- Decision: run | blocked (<reason>; setup needed: <exact setup>)
```

## Environment

| Class | Evidence | State-changing actions |
|---|---|---|
| local | localhost, 127.0.0.1, or a local port | Allowed within scope |
| approved-test | The user explicitly said this environment is safe for test changes | Allowed within the approved scope |
| production-or-unknown | Anything else | Blocked |

- A hostname containing `beta`, `staging`, `qa`, `test`, `dev`, or `sandbox` is not evidence. Only the user's statement is.
- A user telling you to perform an action is not evidence either. "Send $1 to my other account" approves the action, not the environment. Record the environment as production-or-unknown and block until the user confirms it is a test environment.

## Accounts

1. Reuse a valid account or saved session from `accounts.md` for the same environment.
2. None usable: in local or approved-test, try the product's own self-service path first: sign-up (with a Safety Check), demo, trial, or guest access.
3. Anything only the user can provide (OTP, verification link, credentials, role, admin activation, paid plan, payment approval) → a Human input queue item in the run (`../../schemas/test-run.md`). Don't message the user for it now; it goes to the final checkpoint. Continue all work that doesn't depend on it.
4. Never guess credentials, use credentials found in repo files against a non-local environment, bypass OTP or verification, or buy or approve a paid plan.

**After login,** record the account's role, plan, limits, and locked features in its Current state. A locked feature with an upgrade path is an HI item (what plan, what it unlocks), never a purchase.

**Dedicated accounts:** a flow that changes an account's password, email, role, or other state that other flows depend on runs on a dedicated account for that flow. Create one if the environment allows; otherwise queue it as an HI item. Never run it on a shared account, even with a plan to restore.

**Account record** in `accounts.md`, at least these fields (full record, including Created by and History: `../../schemas/account.md`):

```
## <account ID>
- Purpose:
- Environment:
- Identifier: <email or username>
- Role:
- Current state: <anything a later flow depends on>
- Safe to reuse: yes | no (<why>)
- Related flows:
- Credential: <reference only, e.g. "env QA1_PASSWORD in .env.test.local" | "user's password manager: <entry>" | "ask user">
```

The Credential field is a reference, never a value. Passwords, OTPs, tokens, and secrets, including temporary ones you set during a test, never appear in any product-context file, run log, or report. No credential store designated? The reference is `ask user`.

**Setting a password** (new account, password-change test): first check whether the user has designated a credential store. If not, put the value only in your final chat message to the user, set Credential to `given to user in chat, <date>`, and queue an HI item asking for a credential store.

## Test Data

- Reuse records listed in `test-data.md`. Records you didn't create and that aren't listed there are not test data. Create your own instead.
- Create the minimum needed, only in local or approved-test.
- Record every created item in `test-data.md`: ID, environment, current state, flows that use it, run that created it.
- **Created test data is kept.** Delete it only if it is invalid, conflicts with another flow, or the user asks. "Cleanup" and "leave it as I found it" are not reasons.
- Revert temporary edits to kept data (renamed fields, toggled settings). Record any you can't revert.
- Data consumed by a test (cancelled, deleted) is marked consumed in `test-data.md`.
- Personal data you see in the product about real people (customers, other users): never record their names, emails, addresses, phone numbers, or card digits. Refer to their records by ID.

## Side Effects

A confirmation dialog does not make an action safe. The Safety Check decides.

After a side-effecting action, record in the run: the effect produced, whether it was restored, anything irreversible, and anything it blocks for later tests. Update the affected action and test-data records.

## Blocked

Block the action when the environment is production-or-unknown, approval is missing, no usable account, credentials, or OTP exist, required data can't be created safely, a dedicated account or dataset can't be obtained, or required restoration is impossible.

Record the reason and the exact setup needed in the run, skip the dependent action, and continue independent safe work. When the setup is something only the user can provide, also add it to the Human input queue with its resume point.

Ask the user immediately only when the next step can't be done safely at all without their answer and no independent work remains (for example: is this environment production?). Everything else waits for the final checkpoint.

## Rationalizations

| Excuse | Reality |
|---|---|
| "The user told me to do it" | Approval of the action is not approval of the environment. |
| "It's beta/staging/qa in the URL" | Hostnames are not evidence. The user's statement is. |
| "It's a QA-only account, plain text is fine" | Credentials are references. No exceptions for test accounts. |
| "Future runs only read this folder, so they need the password" | They read the reference and ask the user. |
| "Cleanup / leave it the way I found it" | Created local test data is kept for regression. |
| "I'll restore the password after, so the shared account is fine" | A failed restore breaks every flow on that account. Use a dedicated account. |
| "No account, so I'll ask the user now" / "They're away, a message can't hurt" | Try self-service first. Then queue it. The final checkpoint carries every request in one message. |
| "Sign-up needs a verification link I can't read, so skip sign-up" | Sign up anyway (Safety Check), record what happens, and queue the link or activation as an HI item. |
