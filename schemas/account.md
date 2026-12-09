# Account Record

One record per test account in `accounts.md`. Fields are safety-test-data's account record plus Created by and History. Test data items go in `test-data.md`, not here.

## Fields

```
## ACC-<n>
- Purpose: <why it exists; "dedicated to FL-<n>" when that flow changes its password, email, role, or other state other flows rely on>
- Environment: <URL>; local | approved-test | production-or-unknown
- Identifier: <test account email or username>
- Role:
- Created by: user | tester (<run-id>)
- Current state: <anything a later flow depends on: data it holds, settings, verification, locked>
- Safe to reuse: yes | no (<why>)
- Related flows: <FL-ids>
- Credential: <reference only>
- History:
  - <date> <run-id>: <state change>
```

**Credential** is exactly one of:
- `env <NAME> in <file>`
- `user's password manager: <entry>`
- `given to user in chat, <date>` (a password you set while no credential store is designated)
- `ask user`

## Rules

- Credential is a reference, never a value. Passwords, OTPs, tokens, and secrets, including ones you set or changed during a test, appear in no record.
- A dedicated account has `Safe to reuse: no (dedicated to FL-<n>)`.
- When a run changes the account, update Current state in place and add a History line. Earlier lines are never edited or removed.
- Only test accounts are recorded. A real person's account is used only with explicit authorization and is never treated as test data.

## Example

```
## ACC-4
- Purpose: dedicated to FL-6 (change email)
- Environment: http://localhost:5173; local
- Identifier: qa-email1@shoply.test
- Role: customer
- Created by: tester (run-2026-08-09-1)
- Current state: email changed to qa-email1b@shoply.test; verified
- Safe to reuse: no (dedicated to FL-6)
- Related flows: FL-6
- Credential: given to user in chat, 2026-08-09
- History:
  - 2026-08-09 run-2026-08-09-1: created via signup
  - 2026-08-09 run-2026-08-09-1: FL-6 changed email to qa-email1b@shoply.test
```
