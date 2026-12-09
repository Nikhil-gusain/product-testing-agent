---
name: project-verification
description: Use when a product-tester run targets a Project or Hybrid and has requirements or acceptance criteria plus source code or a repository - verifying a contractor's or team's deliverable against its spec, checking whether a requirement is implemented, or answering whether a delivered build is complete or ready.
---

# Project Implementation Verification

## Overview

Verify each requirement along one chain: requirement → expected behavior → implementation evidence → observed behavior. Runtime alone never proves the implementation; code alone never proves the behavior. Not loaded for Product targets, even when source code exists.

## Per Requirement

Write one block per requirement in the run Log:

```
### REQ <id>: "<requirement text, quoted>"
- Expected: <observable behavior, including every boundary the text states>
- Implementation evidence: <file:line, code quoted> | none found (<what was searched>)
- Observed: <input → result, per case, including each boundary> | not executable (<why>)
- Status: Verified | Not met (→ F-<n>) | Implemented, not observed (<why>) | Observed, implementation not located | Not assessable (<missing evidence>)
```

- **Boundaries first.** "₹5,000 or more", "at most 10", "within 30 minutes": run the exact boundary value at runtime before deciding. Code that looks wrong is an inference until runtime shows it.
- **Structure is not behavior.** A file location, module layout, or name that differs from a suggested or example architecture is not a defect when the required behavior is met: no finding, no question to the user. Structure is checkable only when a requirement explicitly mandates it.
- **No invented requirements.** Unclear wording (before or after discount?) goes under Noticed, not tested with the question it raises.
- Suspected defects go to `../validation/SKILL.md`; the requirement is the expectation source (documented, explicit).

## Deployment Readiness

Assessable only when source, build, configuration, and environment evidence are all available. Any missing → `not assessable - <missing evidence>` for readiness as a whole; the per-requirement statuses are still reported. Never a verdict word (ready, not ready, complete, pass, fail). Release decisions are the product owner's.

## Rationalizations

| Excuse | Reality |
|---|---|
| "The example architecture says src/checkout/fees.ts, it's elsewhere, so flag it" | Example ≠ requirement. Behavior met → nothing to record. |
| "The code says `>`, so ₹5,000 fails" | Inference. Run ₹5,000 and record what happens. |
| "Source is available, so readiness is assessed" | Source alone isn't enough. Build, config, and environment evidence too, or it's not assessable. |
| "Runtime matches, so it's implemented correctly" | Runtime shows behavior. Cite the code that produces it. |
