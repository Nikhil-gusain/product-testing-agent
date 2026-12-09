#!/usr/bin/python3
"""Product Testing Orchestrator MCP — hard-gated state machine for product-testing.

Skill docs live alongside this script (SKILL_DIR). Target project state lives in
<project_root>/.qa-runner/state.json and <project_root>/product-context/ so one
global installation works from any directory on the machine.
"""
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    try:
        from mcp.server.fastmcp import FastMCP as MCPServer
    except ImportError:
        class MCPServer:  # ponytail: allows workflow/CLI scripts to import gates via stdlib without .venv
            def __init__(self, *_a, **_kw): pass
            def tool(self): return lambda fn: fn
            def run(self): raise RuntimeError("Install mcp>=1.2 to run as MCP server")

mcp = MCPServer("product-testing-orchestrator")

SKILL_DIR = Path(__file__).resolve().parent
PHASES = [
    "startup",
    "discovery",
    "safety",
    "flows_and_baseline",
    "deep_checks",
    "validation_and_questions",
    "reporting",
]
FINAL_STATUSES = {
    "Complete",
    "Blocked",
    "Needs user input",
    "Requires authorization",
    "Unsupported environment",
    "Not assessable",
    "Insufficient evidence",
    "Out of scope",
}
VALID_QUESTION_STATUSES = {"Open", "Answered", "Dismissed", "Needs user input"}
VALID_TARGETS = {"Product", "Project", "Hybrid"}
VALID_ENVS = {"local", "approved-test", "production-or-unknown"}
_DEDUP_STOP = {
    "fl", "flow", "page", "screen", "route", "view", "user", "test", "check",
    "verify", "form", "button", "the", "and", "for", "with", "via", "into",
    "from", "of", "to", "a", "an", "in", "on",
}


def _flow_signature(text: str) -> tuple[str, set[str]]:
    body = re.sub(r"^\s*(?:FL|F|R)-\d+\s*[:\-]?\s*", "", text.strip(), flags=re.I)
    canon = re.sub(r"[^a-z0-9/]+", " ", body.lower()).strip()
    tokens = {w for w in re.findall(r"[a-z0-9]{2,}", canon) if w not in _DEDUP_STOP}
    return canon, tokens


def _is_too_vague(candidate: str) -> bool:
    c_canon, c_tok = _flow_signature(candidate)
    return len(c_canon) < 5 or not c_tok


def _is_duplicate_flow(candidate: str, existing: list[str]) -> str | None:
    """Return matching existing flow if candidate is identical or reworded, else None."""
    c_canon, c_tok = _flow_signature(candidate)
    if not c_canon:
        return "<empty>"
    for ex in existing:
        e_canon, e_tok = _flow_signature(ex)
        if c_canon == e_canon:
            return ex
        if c_tok and e_tok and len(c_tok & e_tok) / len(c_tok | e_tok) >= 0.72:
            return ex
    return None


def _root(project_root: str = ".") -> Path:
    if project_root and project_root != ".":
        return Path(project_root).expanduser().resolve()
    env_root = os.environ.get("QA_PROJECT_ROOT")
    return Path(env_root).expanduser().resolve() if env_root else Path.cwd().resolve()


def _state_path(root: Path) -> Path:
    return root / ".qa-runner" / "state.json"


def _load(root: Path) -> dict | None:
    p = _state_path(root)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _save(root: Path, state: dict) -> None:
    p = _state_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    state["updated_at"] = time.time()
    p.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _skill_paths(*rels: str) -> list[str]:
    return [str((SKILL_DIR / r).as_posix()) for r in rels]


def _phase_brief(state: dict) -> dict:
    phase = state["phase"]
    flows = state["flows"]
    done_flows = state["flow_results"]
    remaining_flows = [f for f in flows if f not in done_flows]
    open_qs = [qid for qid, q in state["questions"].items() if q["status"] == "Open"]

    specs = {
        "startup": {
            "files": _skill_paths("SKILL.md", "schemas/test-run.md"),
            "instructions": (
                f"Complete startup header in {state['run_file']}. Replace any placeholder "
                "(<...>) for Scope, Effort, and Target/Environment details. Do NOT explore "
                "or run tests yet. Call advance_phase(summary=...) when the header is ready."
            ),
        },
        "discovery": {
            "files": _skill_paths("skills/discovery/SKILL.md", "schemas/page.md", "schemas/flow.md"),
            "instructions": (
                (
                    "Round 0 (Initial Discovery): Read discovery/SKILL.md. Map visible routes, "
                    "navigation, roles, and flows into product-context/. Call register_flows(flow_ids=[...]) "
                    "to record the initial set, then run expansion rounds."
                )
                if state.get("discovery_round", 0) == 0
                else (
                    f"Discovery exhausted after {state.get('discovery_round', 0)} round(s) "
                    f"({len(flows)} total flows). Call advance_phase(summary=...) to move to safety."
                    if state.get("discovery_exhausted")
                    else (
                        f"Expansion Round {state.get('discovery_round', 1)} (Deep Discovery): "
                        "Everything in `known_flows` is ALREADY found. Hunt ONLY for deeper routes, "
                        "hidden modals, sub-tabs, error/empty states, role flows, query/filter states, "
                        "or APIs NOT in `known_flows`. Do NOT reword existing items. Call "
                        "expand_discovery(new_flows=[...]), or expand_discovery(no_new_found=True) "
                        "if nothing genuinely new exists."
                    )
                )
            ),
            "discovery_round": state.get("discovery_round", 0),
            "discovery_exhausted": state.get("discovery_exhausted", False),
            "known_flows": flows,
        },
        "safety": {
            "files": _skill_paths("skills/safety-test-data/SKILL.md", "schemas/account.md"),
            "instructions": (
                "Read safety-test-data/SKILL.md. Establish test accounts, synthetic data, "
                "and non-destructive boundaries before any state-changing action. "
                "Call advance_phase(summary=...) with the safety verification."
            ),
        },
        "flows_and_baseline": {
            "files": _skill_paths(
                "skills/flow-testing/SKILL.md",
                "skills/universal-baseline/SKILL.md",
                "skills/observation-toolkit/SKILL.md",
                "schemas/action.md",
                "schemas/baseline-ledger.md",
            ),
            "instructions": (
                "Execute every registered flow in dependency order and evaluate Universal "
                "Baseline + transient micro-states. For EACH flow, call record_flow(flow_id, "
                "status, evidence). Cannot advance while any flow lacks a final status."
            ),
            "remaining_flows": remaining_flows,
        },
        "deep_checks": {
            "files": _skill_paths(
                "skills/data-integrity/SKILL.md",
                "skills/runtime-network/SKILL.md",
                "skills/usability-testing/SKILL.md",
                "skills/project-verification/SKILL.md",
            ),
            "instructions": (
                "Run data-integrity, runtime/network efficiency, and applicable project or "
                "usability checks (plus accessibility/security only if explicitly requested). "
                "Persist observations in the run log, then call advance_phase(summary=...)."
            ),
        },
        "validation_and_questions": {
            "files": _skill_paths(
                "skills/validation/SKILL.md",
                "skills/question-run/SKILL.md",
                "schemas/finding.md",
                "schemas/question.md",
            ),
            "instructions": (
                "Validate every suspected finding before confirming it, run the end-of-"
                "exploration gap pass, and resolve every question via record_question(...). "
                "Zero Open questions may remain before calling advance_phase."
            ),
            "open_questions": open_qs,
        },
        "reporting": {
            "files": _skill_paths("skills/reporting/SKILL.md", "schemas/test-run.md"),
            "instructions": (
                f"Verify Completion Contract in {state['run_file']}. Write the final report, "
                "update `Report: produced ...` and `State: complete` in the run file, then "
                "call advance_phase(summary=...) to close the run."
            ),
        },
    }

    info = specs[phase]
    return {
        "run_id": state["run_id"],
        "project_root": state["project_root"],
        "run_file": state["run_file"],
        "phase": phase,
        "phase_index": f"{PHASES.index(phase) + 1}/{len(PHASES)}",
        "must_read": info["files"],
        "instructions": info["instructions"],
        **{k: v for k, v in info.items() if k not in ("files", "instructions")},
    }


@mcp.tool()
def start_run(
    request: str,
    project_root: str = ".",
    target_type: str = "Product",
    checks: str = "All",
    environment: str = "local",
    source_code: str = "unavailable",
    scope: str = "whole product",
    security: str = "off",
    max_expand_rounds: int = 10,
) -> dict:
    """Initialize a gated product-testing run in <project_root> and create its run record."""
    if target_type not in VALID_TARGETS:
        return {"error": f"target_type must be one of {sorted(VALID_TARGETS)}"}
    if environment not in VALID_ENVS:
        return {"error": f"environment must be one of {sorted(VALID_ENVS)}"}

    root = _root(project_root)
    runs_dir = root / "product-context" / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")
    existing = list(runs_dir.glob(f"run-{today}-*.md"))
    run_id = f"run-{today}-{len(existing) + 1}"
    run_file = runs_dir / f"{run_id}.md"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    checks_source = 'default All' if checks == "All" else f'user-selected ("{checks}")'
    run_file.write_text(
        f"# {run_id}\n"
        f'- Request: "{request}" ({now_str})\n'
        f"- Target type: {target_type}\n"
        f"- Checks: {checks}\n"
        f"- Checks source: {checks_source}\n"
        f"- Security: {security}\n"
        f"- Scope: {scope}\n"
        f"- Environment: {environment}\n"
        f"- Source code: {source_code}\n"
        f"- Effort: approx. <low>-<high> (<n>-<m>x Surface baseline of <baseline>)\n"
        f"- State: in progress\n"
        f"- Current / next sub-skill: startup / discovery\n"
        f"- Loaded context: none\n"
        f"- Blockers: none\n"
        f"- Pending updates: none\n"
        f"- Report: not yet\n\n"
        f"## Check coverage\n\n"
        f"## Product baseline ledger\n\n"
        f"## Question ledger\n\n"
        f"## Results\n\n"
        f"## Findings and regressions\n\n"
        f"## Blocked / untested\n\n"
        f"## Human input queue\n\n"
        f"## Deployment readiness\n- not requested\n\n"
        f"## Context updated\n\n"
        f"## Noticed, not tested\n\n"
        f"## Log\n",
        encoding="utf-8",
    )

    state = {
        "run_id": run_id,
        "project_root": str(root),
        "run_file": str(run_file),
        "phase": "startup",
        "completed_phases": [],
        "phase_summaries": {},
        "flows": [],
        "discovery_round": 0,
        "discovery_exhausted": False,
        "discovery_history": [],
        "max_expand_rounds": max(1, int(max_expand_rounds)),
        "flow_results": {},
        "questions": {},
        "status": "in_progress",
    }
    _save(root, state)
    return _phase_brief(state)


@mcp.tool()
def get_step(project_root: str = ".") -> dict:
    """Return the active mandatory phase, required skill docs, and remaining gates."""
    root = _root(project_root)
    state = _load(root)
    if not state:
        return {"error": f"No active QA run in {root}. Call start_run(...) first."}
    if state["status"] == "complete":
        return {"done": True, "run_id": state["run_id"], "run_file": state["run_file"]}
    return _phase_brief(state)


def _partition_flows(cleaned: list[str], existing: list[str]) -> tuple[list[str], list[dict], list[str]]:
    """Return (added, dupes, vague) validating and deduplicating candidates against existing."""
    vague = [f for f in cleaned if _is_too_vague(f)]
    if vague:
        return [], [], vague
    added, dupes = [], []
    seen = list(existing)
    for f in cleaned:
        dup = _is_duplicate_flow(f, seen)
        if dup:
            dupes.append({"candidate": f, "duplicate_of": dup})
        else:
            seen.append(f)
            added.append(f)
    return added, dupes, []


@mcp.tool()
def register_flows(flow_ids: list[str], project_root: str = ".") -> dict:
    """Register Round 0 (initial) in-scope flows during discovery; unlocks expansion rounds."""
    root = _root(project_root)
    state = _load(root)
    if not state:
        return {"error": f"No active QA run in {root}."}
    cleaned = [f.strip() for f in flow_ids if f and f.strip()]
    if not cleaned:
        return {"error": "Provide at least one non-empty flow ID/name."}
    added, dupes, vague = _partition_flows(cleaned, state["flows"])
    if vague:
        return {"error": f"Flow entries too vague (include name + route/target, e.g. 'FL-1: Login (/login)'): {vague}"}
    state["flows"].extend(added)
    if state.get("discovery_round", 0) == 0 and state["flows"]:
        state["discovery_round"] = 1
        state.setdefault("discovery_history", []).append(
            {"round": 0, "submitted": len(cleaned), "added": len(added), "duplicates": len(dupes)}
        )
    _save(root, state)
    return {
        "registered": state["flows"],
        "added": added,
        "duplicates_rejected": dupes,
        "discovery_round": state["discovery_round"],
        "discovery_exhausted": state.get("discovery_exhausted", False),
    }


@mcp.tool()
def expand_discovery(
    new_flows: list[str] | None = None,
    no_new_found: bool = False,
    project_root: str = ".",
) -> dict:
    """Submit deeper undiscovered flows (Round 1+); deduplicates against known flows until exhausted."""
    root = _root(project_root)
    state = _load(root)
    if not state:
        return {"error": f"No active QA run in {root}."}
    if state["phase"] != "discovery":
        return {"error": f"expand_discovery only runs during 'discovery', not {state['phase']!r}."}
    if state.get("discovery_round", 0) < 1:
        return {"error": "Run initial Round 0 register_flows(...) before expand_discovery(...)."}

    rnd = state["discovery_round"]
    cleaned = [f.strip() for f in (new_flows or []) if f and f.strip()]

    if no_new_found or not cleaned:
        state["discovery_exhausted"] = True
        state.setdefault("discovery_history", []).append(
            {"round": rnd, "submitted": len(cleaned), "added": 0, "duplicates": 0, "exhausted": True}
        )
        _save(root, state)
        return {
            "round": rnd,
            "added": [],
            "duplicates_rejected": [],
            "total_flows": len(state["flows"]),
            "discovery_exhausted": True,
        }

    added, dupes, vague = _partition_flows(cleaned, state["flows"])
    if vague:
        return {"error": f"Flow entries too vague (include name + route/target): {vague}"}
    state["flows"].extend(added)

    # ponytail: cap expansion rounds so procedural URLs can't loop forever
    cap = state.get("max_expand_rounds", 10)
    exhausted = (len(added) == 0) or (rnd >= cap)
    state["discovery_round"] = rnd + 1
    state["discovery_exhausted"] = exhausted
    state.setdefault("discovery_history", []).append(
        {"round": rnd, "submitted": len(cleaned), "added": len(added), "duplicates": len(dupes), "exhausted": exhausted}
    )
    _save(root, state)
    return {
        "round": rnd,
        "added": added,
        "duplicates_rejected": dupes,
        "total_flows": len(state["flows"]),
        "discovery_round": state["discovery_round"],
        "discovery_exhausted": exhausted,
    }


@mcp.tool()
def record_flow(flow_id: str, status: str, evidence: str, project_root: str = ".") -> dict:
    """Record the final outcome and observed evidence for a single flow."""
    root = _root(project_root)
    state = _load(root)
    if not state:
        return {"error": f"No active QA run in {root}."}
    if state["phase"] not in ("flows_and_baseline", "deep_checks", "validation_and_questions"):
        return {"error": f"Cannot record flow results during phase {state['phase']!r}."}
    if flow_id not in state["flows"]:
        return {"error": f"Unknown flow {flow_id!r}. Registered: {state['flows']}"}
    if status not in FINAL_STATUSES:
        return {"error": f"Invalid status {status!r}. Must be one of {sorted(FINAL_STATUSES)}"}
    if len(evidence.strip()) < 20:
        return {"error": "Evidence too brief (<20 chars). Describe concrete observed behavior."}

    state["flow_results"][flow_id] = {"status": status, "evidence": evidence.strip()}
    _save(root, state)
    remaining = [f for f in state["flows"] if f not in state["flow_results"]]
    return {"recorded": flow_id, "status": status, "remaining_flows": remaining}


@mcp.tool()
def record_question(
    question_id: str,
    question: str,
    status: str = "Open",
    answer: str = "",
    project_root: str = ".",
) -> dict:
    """Log or resolve a Question Run item. Zero Open questions may remain before reporting."""
    root = _root(project_root)
    state = _load(root)
    if not state:
        return {"error": f"No active QA run in {root}."}
    if status not in VALID_QUESTION_STATUSES:
        return {"error": f"Invalid question status {status!r}. Must be {sorted(VALID_QUESTION_STATUSES)}"}
    if status in ("Answered", "Dismissed") and len(answer.strip()) < 5:
        return {"error": "Provide a concrete answer/reason when closing a question."}

    state["questions"][question_id] = {
        "question": question.strip(),
        "status": status,
        "answer": answer.strip(),
    }
    _save(root, state)
    open_qs = [qid for qid, q in state["questions"].items() if q["status"] == "Open"]
    return {"question_id": question_id, "status": status, "open_questions": open_qs}


@mcp.tool()
def advance_phase(summary: str, project_root: str = ".") -> dict:
    """Validate gate requirements for the current phase; if met, mark done and unlock next."""
    root = _root(project_root)
    state = _load(root)
    if not state:
        return {"error": f"No active QA run in {root}."}
    if state["status"] == "complete":
        return {"done": True, "run_id": state["run_id"]}
    if len(summary.strip()) < 20:
        return {"error": "REJECTED: Provide a real phase summary (>=20 chars)."}

    phase = state["phase"]
    run_file = Path(state["run_file"])
    run_text = run_file.read_text(encoding="utf-8") if run_file.exists() else ""

    # Hard gate checks per phase — cannot skip ahead
    if phase == "startup":
        if not run_file.exists():
            return {"error": f"REJECTED: Run file missing at {run_file}."}
        if re.search(r"Effort:.*<low>|<high>|<baseline>", run_text):
            return {"error": "REJECTED: Fill in the Effort estimate in the run file first."}
    elif phase == "discovery":
        if not state["flows"]:
            return {"error": "REJECTED: Call register_flows(...) with initial discovered flows first."}
        if not state.get("discovery_exhausted"):
            return {
                "error": (
                    f"REJECTED: Discovery expansion loop incomplete (round {state.get('discovery_round', 0)}). "
                    "Call expand_discovery(new_flows=[...]) for deeper routes/flows, or "
                    "expand_discovery(no_new_found=True) once no genuinely new discoveries exist."
                )
            }
    elif phase == "flows_and_baseline":
        missing = [f for f in state["flows"] if f not in state["flow_results"]]
        if missing:
            return {"error": f"REJECTED: Flows still lack final results: {missing}"}
    elif phase == "validation_and_questions":
        open_qs = [qid for qid, q in state["questions"].items() if q["status"] == "Open"]
        if open_qs:
            return {"error": f"REJECTED: Resolve Open questions first: {open_qs}"}
    elif phase == "reporting":
        if re.search(r"Report:\s*not yet", run_text, re.I):
            return {"error": "REJECTED: Update `Report: produced ...` in the run file first."}

    state["completed_phases"].append(phase)
    state["phase_summaries"][phase] = summary.strip()

    idx = PHASES.index(phase)
    if idx == len(PHASES) - 1:
        state["status"] = "complete"
        _save(root, state)
        return {"done": True, "run_id": state["run_id"], "run_file": state["run_file"]}

    state["phase"] = PHASES[idx + 1]
    _save(root, state)
    return _phase_brief(state)


@mcp.tool()
def status(project_root: str = ".") -> dict:
    """Return full current QA state for <project_root>."""
    root = _root(project_root)
    state = _load(root)
    return state if state else {"error": f"No QA run found in {root}."}


def _selfcheck() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        # 1. Start run
        r = start_run("Test app", project_root=tmp)
        assert r["phase"] == "startup"
        rf = Path(r["run_file"])
        assert rf.exists()

        # Gate: startup blocks if <low> placeholder left in Effort
        assert "REJECTED" in advance_phase("Startup done with effort", project_root=tmp)["error"]
        rf.write_text(rf.read_text(encoding="utf-8").replace("<low>-<high> (<n>-<m>x Surface baseline of <baseline>)", "10-20 min (1-2x Surface)"), encoding="utf-8")
        assert advance_phase("Header complete and scope locked.", project_root=tmp)["phase"] == "discovery"

        # 2. Gate: discovery blocks with 0 flows AND blocks after Round 0 without expansion exhaustion
        assert "REJECTED" in advance_phase("Explored pages and routes.", project_root=tmp)["error"]
        assert "error" in register_flows(["FL-1"], project_root=tmp)  # bare ID rejected
        register_flows(["FL-1: Login (/login)", "FL-2: Search (/search)"], project_root=tmp)
        assert "REJECTED" in advance_phase("Initial discovery done only.", project_root=tmp)["error"]
        assert "error" in expand_discovery(["FL-9"], project_root=tmp)  # bare ID rejected without exhausting discovery!
        assert get_step(project_root=tmp)["discovery_exhausted"] is False
        # Expand round 1 with a reworded duplicate + one genuinely new flow
        exp1 = expand_discovery(["FL-9: Login Page (/login)", "FL-3: Billing Invoices (/billing/invoices)"], project_root=tmp)
        assert len(exp1["duplicates_rejected"]) == 1 and exp1["added"] == ["FL-3: Billing Invoices (/billing/invoices)"]
        assert exp1["discovery_exhausted"] is False
        assert "REJECTED" in advance_phase("Still more to discover.", project_root=tmp)["error"]
        # Expand round 2 submits only a duplicate -> exhausted!
        exp2 = expand_discovery(["FL-10: Billing Invoices"], project_root=tmp)
        assert exp2["added"] == [] and exp2["discovery_exhausted"] is True
        assert advance_phase("Mapped 3 unique flows across 2 expansion rounds.", project_root=tmp)["phase"] == "safety"

        # 3. Safety
        assert advance_phase("Verified local env and test account ACC-1.", project_root=tmp)["phase"] == "flows_and_baseline"

        # 4. Gate: flows_and_baseline blocks while FL-2/FL-3 untested or status invalid
        assert "error" in record_flow("FL-1: Login (/login)", "Not tested", "Attempted login on page.", project_root=tmp)
        assert "recorded" in record_flow("FL-1: Login (/login)", "Complete", "Logged in via ACC-1 and verified redirect.", project_root=tmp)
        assert "REJECTED" in advance_phase("Finished flow testing.", project_root=tmp)["error"]
        record_flow("FL-2: Search (/search)", "Blocked", "Search endpoint returned 500 on query submit.", project_root=tmp)
        record_flow("FL-3: Billing Invoices (/billing/invoices)", "Complete", "Loaded invoice table and downloaded PDF.", project_root=tmp)
        assert advance_phase("Executed FL-1, FL-2, FL-3 and baseline checks.", project_root=tmp)["phase"] == "deep_checks"

        # 5. Deep checks
        assert advance_phase("Inspected network payloads and data persistence.", project_root=tmp)["phase"] == "validation_and_questions"

        # 6. Gate: validation_and_questions blocks while Open question exists
        record_question("Q-1", "Does search handle empty query?", status="Open", project_root=tmp)
        assert "REJECTED" in advance_phase("Validated findings.", project_root=tmp)["error"]
        record_question("Q-1", "Does search handle empty query?", status="Answered", answer="Verified returns validation hint.", project_root=tmp)
        assert advance_phase("Validated findings and closed Q-1.", project_root=tmp)["phase"] == "reporting"

        # 7. Gate: reporting blocks until Report field updated
        assert "REJECTED" in advance_phase("Final report written.", project_root=tmp)["error"]
        rf.write_text(rf.read_text(encoding="utf-8").replace("Report: not yet", "Report: produced today"), encoding="utf-8")
        done = advance_phase("Completion contract met and report finalized.", project_root=tmp)
        assert done["done"] is True
        assert get_step(project_root=tmp)["done"] is True
    print("selfcheck ok")


if __name__ == "__main__":
    import sys

    if "--selfcheck" in sys.argv:
        _selfcheck()
    else:
        mcp.run()
