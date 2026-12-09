# Product Testing Agent

> **Hard-gated, context-wiping QA orchestrator for AI coding agents.**  
> Forces Antigravity and Claude Code to execute thorough, multi-round product testing instead of taking shortcuts — callable from **any directory** on your machine.

---

## Why This Exists

AI coding agents treat markdown **Skills** as optional suggestions. When asked to *"test this web app"*, a typical agent skips discovery, clicks two happy paths, ignores edge cases, and writes a confident *"All tests passed"* summary in 90 seconds.

**Product Testing Agent** solves this via **Control Inversion**:
1. **Hard State-Machine Gates (`qa_orchestrator.py`)** — The agent cannot advance to the next phase or declare testing complete until concrete artifacts, flow evidence, and resolved questions are recorded on disk.
2. **Wiped Context per Phase & Flow (`qa_workflow.py` / `run_qa.py`)** — Each phase and each individual user flow runs in an isolated agent/process with fresh memory so shortcuts and context bloat never bleed across steps.
3. **Iterative Discovery + Two-Layer Deduplication** — After initial surface discovery (`Round 0`), an expansion loop (`Round 1..10`) hunts for deeper modals, sub-routes, empty/error states, and APIs until no genuinely new flows remain — rejecting reworded duplicates via both deterministic similarity checks and a fresh semantic deduplication judge.

---

## Architecture

```
                         ┌───────────────────────────────────┐
  Any Project Dir        │     qa_workflow.py / run_qa.py    │
  (~/my-web-app)         │  (Fresh context per phase & flow) │
         │               └─────────────────┬─────────────────┘
         │                                 │ enforces gates
         ▼                                 ▼
┌──────────────────┐     ┌───────────────────────────────────┐
│  product-context/│◄────│       qa_orchestrator.py (MCP)    │
│  .qa-runner/     │     │  7-Phase State Machine + Dedup    │
└──────────────────┘     └─────────────────┬─────────────────┘
                                           │ serves sub-skills
                                           ▼
                         ┌───────────────────────────────────┐
                         │  SKILL.md  +  skills/ + schemas/  │
                         └───────────────────────────────────┘
```

### The 7 Enforced Phases

| # | Phase | Hard Gate Before Advancing |
|---|---|---|
| 1 | `startup` | `runs/<run-id>.md` created; `Effort` and `Scope` placeholders replaced |
| 2 | `discovery` | `register_flows` (Round 0) + `expand_discovery` loop until `discovery_exhausted: true` (up to `max_expand_rounds=10`) |
| 3 | `safety` | Non-destructive boundaries, synthetic test data, and auth rules logged |
| 4 | `flows_and_baseline` | **Every** discovered flow tested in its own isolated context and recorded via `record_flow` with a valid final status + `>=20`-char observed evidence |
| 5 | `deep_checks` | Data integrity, runtime/network efficiency, and usability/project checks logged |
| 6 | `validation_and_questions` | Suspected findings validated; **zero** `Open` questions remain |
| 7 | `reporting` | Completion Contract verified; `Report: produced ...` updated in the run file |

---

## Quick Start (Any Device)

### 1. Clone & Install

```bash
git clone <your-repo-url> product-testing-agent
cd product-testing-agent
python3 -m venv .venv
```

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python.exe qa_orchestrator.py --selfcheck
```

**macOS / Linux:**
```bash
.venv/bin/pip install -r requirements.txt
.venv/bin/python qa_orchestrator.py --selfcheck
```

---

### 2. Wire Globally (Use From Any Directory)

Replace `/ABS/PATH/TO/product-testing-agent` with your cloned folder's absolute path.

#### Option A — Antigravity
1. Register the MCP globally:
   ```bash
   # macOS / Linux
   agy mcp add product-testing-orchestrator /ABS/PATH/TO/product-testing-agent/.venv/bin/python /ABS/PATH/TO/product-testing-agent/qa_orchestrator.py

   # Windows
   agy.exe mcp add product-testing-orchestrator C:\ABS\PATH\TO\product-testing-agent\.venv\Scripts\python.exe C:\ABS\PATH\TO\product-testing-agent\qa_orchestrator.py
   ```
2. Add a global rule at `~/.gemini/config/rules/qa-enforcer.md` instructing Antigravity to run `qa_workflow.py` via `run_workflow` (or `product-testing-orchestrator` MCP tools) whenever product testing/QA is requested.

#### Option B — Claude Code
1. Register the MCP globally:
   ```bash
   claude mcp add --scope user product-testing-orchestrator -- /ABS/PATH/TO/product-testing-agent/.venv/bin/python /ABS/PATH/TO/product-testing-agent/qa_orchestrator.py
   ```
2. Add a directive in `~/.claude/CLAUDE.md` telling Claude Code to drive all product testing strictly through `product-testing-orchestrator` or `run_qa.py`.

---

## Usage

Open a chat or terminal in **any** project directory and ask your agent to test your app (or run the CLI runner directly):

```bash
# Headless CLI runner (spawns a fresh process per phase/flow)
python3 /ABS/PATH/TO/product-testing-agent/run_qa.py "Test http://localhost:3000" --project-root .
```

All run artifacts stay inside the target directory (`<project_root>/.qa-runner/state.json` and `<project_root>/product-context/`), never polluting this repo.

### Automatic Resume
If a run is interrupted by rate limits, quotas, or a restart, re-running `qa_workflow.py` or `run_qa.py` against the same `project_root` automatically resumes from the exact unfinished phase/flow.

---

## MCP Tools (`qa_orchestrator.py`)

| Tool | Purpose |
|---|---|
| `start_run` | Initializes `.qa-runner/state.json` and `product-context/runs/<run-id>.md` |
| `get_step` | Returns the active mandatory phase, required `SKILL.md`/`schemas/*.md` paths, and remaining gates |
| `register_flows` | Records Round 0 flows (rejects vague bare IDs) and unlocks expansion rounds |
| `expand_discovery` | Submits Round `1..N` deeper flows; deduplicates against `known_flows` until exhausted |
| `record_flow` | Records a final status (`Complete`, `Blocked`, `Needs user input`, etc.) and observed evidence for one flow |
| `record_question` | Logs or resolves Question Run items (`Open`, `Answered`, `Dismissed`, `Needs user input`) |
| `advance_phase` | Enforces phase exit gates and unlocks the next phase |
| `status` | Returns the current run state snapshot |

---

## Self-Checks

```bash
# State machine & gate rejection tests
.venv/bin/python qa_orchestrator.py --selfcheck

# Headless CLI runner dry-run test
python3 run_qa.py --selfcheck
```

---

## Repository Structure

```text
product-testing-agent/
├── qa_orchestrator.py   # Hard-gated 7-phase MCP server + deduplication
├── qa_workflow.py       # Antigravity run_workflow script (fresh agent per phase/flow + resume)
├── run_qa.py            # Headless CLI runner (claude -p / compatible CLIs)
├── requirements.txt     # Python dependencies (mcp>=1.2)
├── SKILL.md             # Main product-testing router skill
├── skills/              # 15 specialized QA sub-skills (discovery, flow-testing, safety, etc.)
├── schemas/             # Structured record schemas (test-run, finding, flow, question, etc.)
└── PROGRESS.md          # Build roadmap & milestone log
```
