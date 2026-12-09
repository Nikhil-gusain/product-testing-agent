<div align="center">

# Product Testing Agent

**Hard-gated, context-wiping QA orchestrator for AI coding agents.**  
Enforces end-to-end verification across Antigravity and Claude Code — callable from any directory.

<p>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/MCP-Orchestrator-7C3AED?style=for-the-badge&logo=modelcontextprotocol&logoColor=white" alt="MCP Orchestrator" />
  <img src="https://img.shields.io/badge/Antigravity-Workflow%20%26%20MCP-0EA5E9?style=for-the-badge" alt="Antigravity" />
  <img src="https://img.shields.io/badge/Claude%20Code-CLI%20%26%20MCP-D97706?style=for-the-badge" alt="Claude Code" />
  <img src="https://img.shields.io/badge/Phases-7%20Hard--Gated-10B981?style=for-the-badge" alt="7 Hard-Gated Phases" />
</p>

[Architecture](#architecture) • [How It Works](#the-7-phase-state-machine) • [Quick Start](#quick-start) • [Global Setup](#wire-globally-any-directory) • [MCP Reference](#mcp-tools-reference) • [Self-Checks](#self-checks)

</div>

---

## Why This Exists

AI coding agents treat markdown **Skills** as optional suggestions. When asked to *"test this web app"*, an un-gated agent often skips discovery, clicks two happy paths, misses transient UI states, and writes an early *"All tests passed"* summary.

> [!IMPORTANT]
> **Control Inversion:** The agent does not decide when testing is done — **`qa_orchestrator.py` does.** Every phase transition is blocked on disk until required artifacts, flow evidence, and resolved questions are recorded.

| Problem with Standard Skills | How This Agent Solves It |
|---|---|
| Skips deep routes & edge states | **Iterative Discovery Loop** (`Round 0` + up to `10` expansion rounds) with two-layer deduplication |
| Shortcuts bleed across chat history | **Wiped Context per Phase & Flow** (`qa_workflow.py` / `run_qa.py`) |
| Misses shimmers, spinners & toasts | **Pre-armed `MutationObserver`s** via `observation-toolkit` before triggering actions |
| Claims "tested" without proof | **Hard Gates** reject `Not tested`, `In progress`, `<20`-char evidence, and `Open` questions |

---

## Architecture

```mermaid
flowchart LR
    U["Any Project Directory<br/>(~/your-app)"] --> R["qa_workflow.py / run_qa.py<br/>Fresh Context per Phase & Flow"]
    R <-->|Enforces Gates| M["qa_orchestrator.py<br/>7-Phase MCP State Machine"]
    M -->|Serves Sub-Skills| S["SKILL.md + skills/ + schemas/"]
    M -->|Persists State| D[".qa-runner/state.json<br/>product-context/runs/"]

    classDef dir fill:#1e293b,stroke:#38bdf8,color:#f8fafc
    classDef runner fill:#312e81,stroke:#818cf8,color:#f8fafc
    classDef mcp fill:#064e3b,stroke:#34d399,color:#f8fafc
    classDef docs fill:#3f2e18,stroke:#fbbf24,color:#f8fafc

    class U,D dir
    class R runner
    class M mcp
    class S docs
```

All target outputs (`product-context/` and `.qa-runner/`) are written inside **the project being tested** — never inside this repository.

---

## The 7-Phase State Machine

```mermaid
flowchart TD
    P1["1. startup<br/>Scope, Target, Effort"] --> P2["2. discovery<br/>Round 0 -> Expand 1..10 + Dedup"]
    P2 --> P3["3. safety<br/>Test Data & Non-Destructive Bounds"]
    P3 --> P4["4. flows_and_baseline<br/>1 Isolated Agent per Flow"]
    P4 --> P5["5. deep_checks<br/>Data Integrity & Network Efficiency"]
    P5 --> P6["6. validation_and_questions<br/>Reproduce Findings & Close Open Qs"]
    P6 --> P7["7. reporting<br/>Completion Contract & Final Report"]

    style P1 fill:#0f172a,stroke:#38bdf8,color:#e2e8f0
    style P2 fill:#1e1b4b,stroke:#818cf8,color:#e2e8f0
    style P3 fill:#064e3b,stroke:#34d399,color:#e2e8f0
    style P4 fill:#451a03,stroke:#f59e0b,color:#e2e8f0
    style P5 fill:#3b0764,stroke:#c084fc,color:#e2e8f0
    style P6 fill:#500724,stroke:#fb7185,color:#e2e8f0
    style P7 fill:#052e16,stroke:#22c55e,color:#e2e8f0
```

> [!TIP]
> **Automatic Resume:** If a run is interrupted by rate limits, quotas, or a restart, re-running `qa_workflow.py` or `run_qa.py` against the same `project_root` resumes from the exact unfinished phase or flow.

---

## Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/Nikhil-gusain/product-testing-agent.git
cd product-testing-agent
python3 -m venv .venv
```

<details open>
<summary><b>Windows (PowerShell)</b></summary>

```powershell
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python.exe qa_orchestrator.py --selfcheck
```

</details>

<details>
<summary><b>macOS / Linux</b></summary>

```bash
.venv/bin/pip install -r requirements.txt
.venv/bin/python qa_orchestrator.py --selfcheck
```

</details>

---

## Wire Globally (Any Directory)

Replace `/ABS/PATH/TO/product-testing-agent` with your local clone path.

<table>
<tr>
<th>Antigravity</th>
<th>Claude Code</th>
</tr>
<tr>
<td>

```powershell
# Windows
agy.exe mcp add product-testing-orchestrator `
  C:\ABS\PATH\TO\product-testing-agent\.venv\Scripts\python.exe `
  C:\ABS\PATH\TO\product-testing-agent\qa_orchestrator.py
```

```bash
# macOS / Linux
agy mcp add product-testing-orchestrator \
  /ABS/PATH/TO/product-testing-agent/.venv/bin/python \
  /ABS/PATH/TO/product-testing-agent/qa_orchestrator.py
```

Add a global rule in `~/.gemini/config/rules/qa-enforcer.md` routing QA requests to `qa_workflow.py` or `product-testing-orchestrator`.

</td>
<td>

```bash
claude mcp add --scope user product-testing-orchestrator -- \
  /ABS/PATH/TO/product-testing-agent/.venv/bin/python \
  /ABS/PATH/TO/product-testing-agent/qa_orchestrator.py
```

Add a directive in `~/.claude/CLAUDE.md` requiring all QA runs to use `product-testing-orchestrator` or `run_qa.py`.

</td>
</tr>
</table>

### Run From Any Project Folder

```bash
# Headless CLI runner (spawns 1 fresh process per phase/flow)
python3 /ABS/PATH/TO/product-testing-agent/run_qa.py "Test http://localhost:3000" --project-root .
```

Or in Antigravity, ask to test/QA your app (or invoke `/product-testing`) — `qa_workflow.py` executes automatically with wiped context per phase and per flow.

---

## MCP Tools Reference

<details>
<summary><b>8 Orchestrator Tools (<code>qa_orchestrator.py</code>)</b></summary>

| Tool | Role |
|---|---|
| `start_run` | Initializes `.qa-runner/state.json` and `product-context/runs/<run-id>.md` |
| `get_step` | Returns the active phase, required `SKILL.md`/`schemas/*.md` paths, and remaining gates |
| `register_flows` | Records Round 0 flows (rejects vague bare IDs) and unlocks expansion rounds |
| `expand_discovery` | Submits Round `1..N` deeper flows; deduplicates against `known_flows` until exhausted |
| `record_flow` | Records a valid final status (`Complete`, `Blocked`, `Needs user input`, etc.) + `>=20`-char evidence |
| `record_question` | Logs or resolves Question Run items (`Open`, `Answered`, `Dismissed`, `Needs user input`) |
| `advance_phase` | Validates exit gates for the current phase and unlocks the next |
| `status` | Returns the current run state snapshot |

</details>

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

<details>
<summary><b>Directory Layout</b></summary>

```text
product-testing-agent/
├── qa_orchestrator.py   # Hard-gated 7-phase MCP server + deduplication
├── qa_workflow.py       # Antigravity run_workflow script (fresh agent per phase/flow + resume)
├── run_qa.py            # Headless CLI runner (claude -p / compatible CLIs)
├── requirements.txt     # Python dependencies (mcp>=1.2)
├── SKILL.md             # Main product-testing router skill
├── skills/              # 15 specialized QA sub-skills (discovery, observation-toolkit, safety, etc.)
├── schemas/             # Structured record schemas (test-run, finding, flow, question, etc.)
└── PROGRESS.md          # Build roadmap & milestone log
```

</details>
