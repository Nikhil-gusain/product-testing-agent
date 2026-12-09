#!/usr/bin/python3
"""Headless CLI runner for product-testing: spawns one fresh CLI process per phase/flow.

Works with Claude Code (`claude -p`), Antigravity CLI, or any compatible CLI that
accepts a prompt via `-p`. Continuity lives in <project_root>/.qa-runner/state.json
and <project_root>/product-context/, never in chat history.
"""
import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

import qa_orchestrator as orch  # noqa: E402

WORKER_PREAMBLE = (
    "You are an isolated QA phase worker. Complete ONLY the active phase below using "
    "the product-testing-orchestrator MCP tools (`get_step`, `register_flows`, "
    "`record_flow`, `record_question`, `advance_phase`). Do NOT skip ahead or touch "
    "later phases. Exit immediately once `advance_phase` succeeds (or after recording "
    "your assigned flow)."
)


def build_prompt(brief: dict, flow_id: str | None = None) -> str:
    extra = ""
    if brief["phase"] == "discovery" and brief.get("known_flows"):
        known_txt = "\n".join(f"- {k}" for k in brief["known_flows"])
        extra = (
            f"\nAlready discovered (DO NOT duplicate or reword):\n{known_txt}\n"
            "Before calling expand_discovery, verify each candidate is NOT a rewording/reorganization of the above."
        )
    if flow_id:
        extra += f"\nAssigned single flow ONLY: {flow_id}\nCall `record_flow` for this flow, then stop."
    return (
        f"{WORKER_PREAMBLE}\n\n"
        f"Project root: {brief['project_root']}\n"
        f"Run file: {brief['run_file']}\n"
        f"Phase {brief['phase_index']}: {brief['phase']}\n"
        f"Must read: {', '.join(brief['must_read'])}\n"
        f"Instructions: {brief['instructions']}{extra}"
    )


def run_step(cmd_prefix: list[str], prompt: str, cwd: Path) -> int:
    return subprocess.run([*cmd_prefix, "-p", prompt], cwd=cwd).returncode


def drive(
    project_root: str,
    request: str,
    cmd_prefix: list[str],
    target_type: str = "Product",
    checks: str = "All",
    environment: str = "local",
    max_turns: int = 30,
    runner=run_step,
) -> dict:
    root = orch._root(project_root)
    if not orch._load(root):
        orch.start_run(request=request, project_root=str(root), target_type=target_type, checks=checks, environment=environment)

    for _ in range(max_turns):
        step = orch.get_step(str(root))
        if step.get("done"):
            return step

        # During flows_and_baseline, wipe context per individual flow; advance once all flows are recorded
        if step["phase"] == "flows_and_baseline":
            rem = step.get("remaining_flows") or []
            if not rem:
                adv = orch.advance_phase("All registered flows recorded with final statuses.", str(root))
                if "error" in adv:
                    raise RuntimeError(adv["error"])
                continue
            prompt = build_prompt(step, flow_id=rem[0])
        else:
            prompt = build_prompt(step)

        rc = runner(cmd_prefix, prompt, root)
        if rc != 0:
            raise RuntimeError(f"CLI worker exited with code {rc} during phase {step['phase']}")

    raise RuntimeError(f"Exceeded max_turns ({max_turns}) without completing run")


def _selfcheck() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        def mock_cli(_cmd, prompt, _cwd):
            st = orch.get_step(str(root))
            rf = Path(st["run_file"])
            p = st["phase"]
            if p == "startup":
                rf.write_text(rf.read_text(encoding="utf-8").replace("<low>-<high> (<n>-<m>x Surface baseline of <baseline>)", "10-15 min"), encoding="utf-8")
                assert "phase" in orch.advance_phase("Header updated and scoped.", str(root))
            elif p == "discovery":
                if st.get("discovery_round", 0) == 0:
                    orch.register_flows(["FL-1: Home (/home)"], str(root))
                elif not st.get("discovery_exhausted"):
                    if st["discovery_round"] == 1:
                        orch.expand_discovery(["FL-2: Settings (/settings)"], project_root=str(root))
                    else:
                        orch.expand_discovery(no_new_found=True, project_root=str(root))
                else:
                    orch.advance_phase("Discovered 2 unique flows after expansion.", str(root))
            elif p == "safety":
                orch.advance_phase("Verified local non-destructive test env.", str(root))
            elif p == "flows_and_baseline":
                assert "Assigned single flow ONLY: FL-" in prompt
                fid = prompt.split("Assigned single flow ONLY: ", 1)[1].splitlines()[0].strip()
                orch.record_flow(fid, "Complete", f"Executed {fid} and verified controls.", str(root))
            elif p == "deep_checks":
                orch.advance_phase("Network and data checks passed.", str(root))
            elif p == "validation_and_questions":
                orch.advance_phase("Validated findings, zero open questions.", str(root))
            elif p == "reporting":
                rf.write_text(rf.read_text(encoding="utf-8").replace("Report: not yet", "Report: produced"), encoding="utf-8")
                orch.advance_phase("Report finalized and verified.", str(root))
            return 0

        res = drive(str(root), "Test demo app", ["claude"], runner=mock_cli)
        assert res["done"] is True
    print("run_qa selfcheck ok")


def main() -> None:
    ap = argparse.ArgumentParser(description="Run product-testing with a fresh CLI process per phase/flow.")
    ap.add_argument("request", nargs="?", default="Run product testing", help="Test request (ignored if resuming)")
    ap.add_argument("--project-root", default=".", help="Target directory to test")
    ap.add_argument("--cmd", default="claude --permission-mode acceptEdits", help="CLI command prefix before `-p`")
    ap.add_argument("--target-type", default="Product", choices=["Product", "Project", "Hybrid"])
    ap.add_argument("--checks", default="All")
    ap.add_argument("--environment", default="local", choices=["local", "approved-test", "production-or-unknown"])
    ap.add_argument("--selfcheck", action="store_true")
    args = ap.parse_args()

    if args.selfcheck:
        return _selfcheck()

    res = drive(
        args.project_root,
        args.request,
        shlex.split(args.cmd),
        target_type=args.target_type,
        checks=args.checks,
        environment=args.environment,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
