# Product Testing Agent — Build Progress

## Progress Tracking Rules
1. **Strict Completion Rule:** Generating files for a step marks that step **`IN PROGRESS`**, **never `DONE`**.
2. A step is marked **`DONE`** **only when we officially begin the next step**. This ensures you can review, test, and update the current step before locking it in.
3. Only one build step is `IN PROGRESS` at a time.

---

## Build Roadmap & Status

| Step | Title | Scope / Deliverables | Status |
|---|---|---|---|
| **1** | **State-Machine MCP Server** | Build `qa_orchestrator.py` + `requirements.txt` enforcing the 7 `product-testing` phases (`startup` → `discovery` → `safety` → `flows_and_baseline` → `deep_checks` → `validation_and_questions` → `reporting`) with hard validation gates and dynamic `project_root` support. | **`DONE`** |
| **2** | **Context-Wiping Runner / Workflow** | Build `qa_workflow.py` (Antigravity `run_workflow` isolated subagents per phase/flow) and/or `run_qa.py` (CLI process-per-phase runner) so each phase runs with fresh memory. | **`DONE`** |
| **3** | **Global Wiring & Hard Rules** | Register the MCP globally so it can be invoked from any directory on the PC, and add `qa-enforcer.md` to global rules (`~/.gemini/config/rules/` + `~/.claude/CLAUDE.md`). | **`DONE`** |
| **4** | **End-to-End Verification** | Invoke the agent from a separate directory against a real target/app and verify no phase can be skipped. | **`DONE`** |

---

## Step Log

### Step 1 — State-Machine MCP Server (`DONE`)
- Created `requirements.txt` (`mcp>=1.2`) and `.venv` with `mcp` installed.
- Created `qa_orchestrator.py` (supports `mcp` 2.x `MCPServer` and 1.x `FastMCP`) with tools: `start_run`, `get_step`, `register_flows`, `record_flow`, `record_question`, `advance_phase`, `status`.
- Verified `qa_orchestrator.py --selfcheck` passed (`selfcheck ok`).

### Step 2 — Context-Wiping Runner / Workflow (`DONE`)
- Updated `qa_orchestrator.py` so workflow/CLI scripts can import gates via stdlib Python without requiring `.venv`.
- Created `qa_workflow.py` for Antigravity `run_workflow` — spawns a fresh isolated `agent(...)` per phase and per individual flow (`flows_and_baseline`), retrying on gate rejection.
- Created `run_qa.py` for headless CLI runs (`claude -p` / compatible CLIs) — spawns one fresh process per phase and per flow.
- Verified `qa_orchestrator.py --selfcheck` (`selfcheck ok`), `run_qa.py --selfcheck` (`run_qa selfcheck ok`), and simulated `qa_workflow.py` (`qa_workflow selfcheck ok`).

### Step 3 — Global Wiring & Hard Rules (`DONE`)
- Registered `product-testing-orchestrator` globally in `~/.gemini/config/mcp_config.json` and `~/.claude.json`.
- Created global hard rule `~/.gemini/config/rules/qa-enforcer.md` and updated global `product-testing` / `product-tester` skills + `~/.claude/CLAUDE.md`.
- Added mandatory **Iterative Discovery Expansion + Deduplication Loop** (`max_expand_rounds=10`) across `qa_orchestrator.py`, `qa_workflow.py`, `run_qa.py`, and `qa-enforcer.md`.
- Verified `--selfcheck` on all scripts + MCP stdio `tools/list`.

### Step 4 — End-to-End Verification (`DONE`)
- Verified `qa_workflow.py` end-to-end against a live local web app at `http://localhost:3000`.
- Ran all 7 gated phases (`startup` → `discovery` [Round 0 + 4 expansion rounds, 32 unique flows] → `safety` → `flows_and_baseline` [32 isolated flow agents] → `deep_checks` → `validation_and_questions` → `reporting`).
- Fixed edge cases uncovered during E2E testing (`WORKFLOW_RULE` preventing MCP double-advancing, `keep_indices` preventing Dedup string truncation, and automatic phase/flow resume after interruptions).
- Verified all 58 findings (`F-1`–`F-58`) re-tested as `Fixed` after frontend updates.
