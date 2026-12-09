"""Antigravity run_workflow script for product-testing with wiped context per phase/flow.

Executed by Antigravity's `run_workflow` tool (which injects `phase`, `agent`,
`log`, `args`, and `WORKSPACES`). Each phase and each individual flow spawns a
fresh isolated `agent(...)` so context never bloats and steps cannot be skipped.
"""
import os
import sys
from pathlib import Path

_here = Path(globals()["__file__"]).resolve().parent if "__file__" in globals() else None
SKILL_DIR = Path(args.get("skill_dir") or os.environ.get("QA_SKILL_DIR") or _here or ".").resolve()
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

import qa_orchestrator as orch  # noqa: E402

PROJECT_ROOT = args.get("project_root") or (WORKSPACES[0] if WORKSPACES else ".")
REQUEST = args.get("request") or "Run full product testing on this target."
TARGET_TYPE = args.get("target_type", "Product")
CHECKS = args.get("checks", "All")
ENVIRONMENT = args.get("environment", "local")
SOURCE_CODE = args.get("source_code", "unavailable")
SCOPE = args.get("scope", "whole product")
SECURITY = args.get("security", "off")
MAX_RETRIES = int(args.get("max_retries", 2))
MODEL = args.get("model")


def _spawn(prompt: str, schema: dict, role: str):
    return agent(prompt, schema=schema, role=role, model=MODEL)

FINAL_STATUS_LIST = sorted(orch.FINAL_STATUSES)
WORKFLOW_RULE = (
    "CRITICAL: Do NOT call any `product-testing-orchestrator` MCP tools "
    "(`start_run`, `get_step`, `advance_phase`, `register_flows`, `expand_discovery`, "
    "`record_flow`, `record_question`). The outer workflow script owns all phase "
    "transitions — only read the listed files, edit project-context/run files on disk, "
    "test the target, and return your structured JSON via `finish`."
)


async def _advance_with_retry(expected_phase: str, make_prompt, schema: dict, role: str, apply_fn) -> dict:
    """Spawn a fresh agent; validate output + gate; retry with rejection feedback on failure."""
    brief = orch.get_step(PROJECT_ROOT)
    if brief.get("phase") != expected_phase:
        raise RuntimeError(f"Expected phase {expected_phase}, got {brief}")

    err = ""
    for _ in range(MAX_RETRIES + 1):
        note = f"\n\nGATE REJECTION — FIX BEFORE RETURNING: {err}" if err else ""
        res = await _spawn(make_prompt(brief) + note, schema=schema, role=role)
        out = apply_fn(res)
        if "error" not in out:
            return out
        err = out["error"]
        log(f"[{expected_phase}] gate rejected: {err}")
    raise RuntimeError(f"Phase {expected_phase} failed after retries: {err}")


async def main():
    root = orch._root(PROJECT_ROOT)
    existing = orch._load(root)
    if not existing or existing.get("status") == "complete":
        brief = orch.start_run(
            request=REQUEST,
            project_root=PROJECT_ROOT,
            target_type=TARGET_TYPE,
            checks=CHECKS,
            environment=ENVIRONMENT,
            source_code=SOURCE_CODE,
            scope=SCOPE,
            security=SECURITY,
        )
        log(f"Started {brief['run_id']} at {brief['run_file']}")
    else:
        log(f"Resuming {existing['run_id']} from phase {existing['phase']}")

    def _cur():
        st = orch.get_step(PROJECT_ROOT)
        return None if st.get("done") else st.get("phase")

    if _cur() == "startup":
        phase("1. Startup & Scoping")
        await _advance_with_retry(
            "startup",
            lambda b: (
                f"{WORKFLOW_RULE}\n\n"
                f"Read {b['must_read']}.\n"
                f"Project root: {PROJECT_ROOT}\nRun file: {b['run_file']}\nTarget request: {REQUEST}\n"
                "Complete the startup header in the run file (replace any `<...>` placeholders for "
                "Scope and Effort). Do NOT explore or run tests yet. Return a summary (>=20 chars)."
            ),
            {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]},
            "QA Startup",
            lambda r: orch.advance_phase(r["summary"], project_root=PROJECT_ROOT),
        )

    if _cur() == "discovery":
        phase("2. Discovery (Initial + Iterative Deep Expansion + Deduplication)")
        brief = orch.get_step(PROJECT_ROOT)
        last_summary = "Discovery completed across initial and expansion rounds."
        if brief.get("discovery_round", 0) == 0:
            r0 = await _spawn(
                f"{WORKFLOW_RULE}\n\n"
                f"Read {brief['must_read']}.\n"
                f"Project root: {PROJECT_ROOT}\nRun file: {brief['run_file']}\n"
                "Map visible routes, navigation, roles, and flows into `product-context/`.\n"
                "Return each discovered in-scope flow WITH its name + route/target (e.g. "
                "`FL-1: Add Note (/index.html)`) in `flows`, plus a concise `summary` (>=20 chars).",
                schema={
                    "type": "object",
                    "properties": {"flows": {"type": "array", "items": {"type": "string"}}, "summary": {"type": "string"}},
                    "required": ["flows", "summary"],
                },
                role="QA Discovery (Round 0)",
            )
            reg = orch.register_flows(r0["flows"], project_root=PROJECT_ROOT)
            if "error" in reg or not reg.get("registered"):
                raise RuntimeError(f"Round 0 discovery failed: {reg}")
            last_summary = r0["summary"]

        while True:
            step = orch.get_step(PROJECT_ROOT)
            if step.get("discovery_exhausted"):
                break
            rnd = step["discovery_round"]
            known = step["known_flows"]
            exp = await _spawn(
                f"{WORKFLOW_RULE}\n\n"
                f"Read {step['must_read']}.\n"
                f"Project root: {PROJECT_ROOT}\nRun file: {step['run_file']}\n"
                f"ALREADY DISCOVERED (DO NOT REPEAT OR REWORD):\n" + "\n".join(f"- {k}" for k in known) + "\n\n"
                f"Expansion Round {rnd}: Dig deeper than the surface items above. Check hidden sub-routes, "
                "modals, drawers, secondary tabs, filters/sorting, pagination, empty/error states, role-gated "
                "actions, settings, and API endpoints.\n"
                "Return ONLY genuinely NEW flows/routes (with name + route/target) in `new_flows`, "
                "or set `no_new_found=true` if exhausted.",
                schema={
                    "type": "object",
                    "properties": {
                        "new_flows": {"type": "array", "items": {"type": "string"}},
                        "no_new_found": {"type": "boolean"},
                        "summary": {"type": "string"},
                    },
                    "required": ["new_flows", "no_new_found", "summary"],
                },
                role=f"QA Discovery (Expand {rnd})",
            )

            candidates = exp.get("new_flows") or []
            if exp.get("no_new_found") or not candidates:
                orch.expand_discovery(no_new_found=True, project_root=PROJECT_ROOT)
                break

            # Semantic deduplication guard: fresh agent judges by index so candidate strings cannot be truncated
            indexed = "\n".join(f"[{i}] {c}" for i, c in enumerate(candidates))
            dedup = await _spawn(
                f"{WORKFLOW_RULE}\n\n"
                "You are a strict QA Discovery Deduplicator. Compare each numbered CANDIDATE against ALREADY_KNOWN.\n"
                "Reject any candidate index that is merely rewording, splitting, or reorganizing an ALREADY_KNOWN item "
                "without adding a distinct route, modal, role, or untested user flow.\n\n"
                "ALREADY_KNOWN:\n" + "\n".join(f"- {k}" for k in known) + "\n\n"
                f"CANDIDATES (by 0-based index):\n{indexed}\n\n"
                "Return `keep_indices` (0-based ints of genuinely NEW candidates) and `rejected_indices`.",
                schema={
                    "type": "object",
                    "properties": {
                        "keep_indices": {"type": "array", "items": {"type": "integer"}},
                        "rejected_indices": {"type": "array", "items": {"type": "integer"}},
                    },
                    "required": ["keep_indices", "rejected_indices"],
                },
                role=f"QA Discovery Dedup ({rnd})",
            )
            kept = [candidates[i] for i in dedup.get("keep_indices") or [] if 0 <= i < len(candidates)]
            res_exp = orch.expand_discovery(new_flows=kept, project_root=PROJECT_ROOT)
            if "error" in res_exp:
                raise RuntimeError(res_exp["error"])
            log(f"Expand {rnd}: kept={len(kept)}, added={len(res_exp['added'])}, dupes_rejected={len(res_exp['duplicates_rejected'])}")
            last_summary = exp["summary"]
            if res_exp.get("discovery_exhausted"):
                break

        adv_disc = orch.advance_phase(last_summary, project_root=PROJECT_ROOT)
        if "error" in adv_disc:
            raise RuntimeError(adv_disc["error"])

    if _cur() == "safety":
        phase("3. Safety & Test Data")
        await _advance_with_retry(
            "safety",
            lambda b: (
                f"{WORKFLOW_RULE}\n\n"
                f"Read {b['must_read']}.\n"
                f"Project root: {PROJECT_ROOT}\nRun file: {b['run_file']}\n"
                "Establish test accounts, synthetic data, and non-destructive boundaries before any "
                "state-changing action. Log safety check in the run file and return a summary (>=20 chars)."
            ),
            {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]},
            "QA Safety",
            lambda r: orch.advance_phase(r["summary"], project_root=PROJECT_ROOT),
        )

    if _cur() == "flows_and_baseline":
        phase("4. Flows & Baseline (1 fresh agent per flow)")
        brief = orch.get_step(PROJECT_ROOT)
        for flow_id in brief.get("remaining_flows", []):
            err = ""
            for _ in range(MAX_RETRIES + 1):
                note = f"\n\nPREVIOUS REJECTION: {err}" if err else ""
                res = await _spawn(
                    f"{WORKFLOW_RULE}\n\n"
                    f"Read {brief['must_read']}.\n"
                    f"Project root: {PROJECT_ROOT}\nRun file: {brief['run_file']}\n"
                    f"Test ONLY this single flow thoroughly (plus Universal Baseline & transient states): {flow_id}\n"
                    f"Valid final statuses: {FINAL_STATUS_LIST}.\n"
                    "Record findings/logs in the run file and return status, concrete observed evidence (>=20 chars), "
                    "and any open questions discovered." + note,
                    schema={
                        "type": "object",
                        "properties": {
                            "status": {"type": "string"},
                            "evidence": {"type": "string"},
                            "questions": {"type": "array", "items": {"type": "string"}},
                        },
                        "required": ["status", "evidence"],
                    },
                    role=f"Test {flow_id}",
                )
                rec = orch.record_flow(flow_id, res["status"], res["evidence"], project_root=PROJECT_ROOT)
                if "error" not in rec:
                    for i, q in enumerate(res.get("questions") or [], 1):
                        orch.record_question(f"{flow_id}-Q{i}", q, status="Open", project_root=PROJECT_ROOT)
                    log(f"Flow {flow_id} -> {res['status']}")
                    break
                err = rec["error"]
            else:
                raise RuntimeError(f"Failed recording flow {flow_id}: {err}")

        adv = orch.advance_phase("All registered flows executed with final statuses.", project_root=PROJECT_ROOT)
        if "error" in adv:
            raise RuntimeError(adv["error"])

    if _cur() == "deep_checks":
        phase("5. Deep Checks")
        await _advance_with_retry(
            "deep_checks",
            lambda b: (
                f"{WORKFLOW_RULE}\n\n"
                f"Read {b['must_read']}.\n"
                f"Project root: {PROJECT_ROOT}\nRun file: {b['run_file']}\n"
                "Run data-integrity, runtime/network efficiency, and applicable project or usability checks. "
                "Persist observations in the run log and return a summary (>=20 chars)."
            ),
            {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]},
            "QA Deep Checks",
            lambda r: orch.advance_phase(r["summary"], project_root=PROJECT_ROOT),
        )

    if _cur() == "validation_and_questions":
        phase("6. Validation & Question Run")
        def _apply_validation(r):
            for q in r.get("resolved_questions") or []:
                res_q = orch.record_question(
                    q["id"], q.get("question", q["id"]), status=q["status"], answer=q.get("answer", ""), project_root=PROJECT_ROOT
                )
                if "error" in res_q:
                    return res_q
            return orch.advance_phase(r["summary"], project_root=PROJECT_ROOT)

        def _open_q_details():
            st = orch._load(root) or {}
            return [{"id": qid, "question": q["question"]} for qid, q in st.get("questions", {}).items() if q["status"] == "Open"]

        await _advance_with_retry(
            "validation_and_questions",
            lambda b: (
                f"{WORKFLOW_RULE}\n\n"
                f"Read {b['must_read']}.\n"
                "Validate suspected findings, run the end-of-exploration gap pass, and resolve every open question.\n"
                f"Open questions to resolve: {_open_q_details()}\n"
                f"Project root: {PROJECT_ROOT}\nRun file: {b['run_file']}\n"
                "Return `resolved_questions` (status `Answered`, `Dismissed`, or `Needs user input` with `answer`/HI note) "
                "and `summary` (>=20 chars)."
            ),
            {
                "type": "object",
                "properties": {
                    "resolved_questions": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "question": {"type": "string"},
                                "status": {"type": "string"},
                                "answer": {"type": "string"},
                            },
                            "required": ["id", "status", "answer"],
                        },
                    },
                    "summary": {"type": "string"},
                },
                "required": ["resolved_questions", "summary"],
            },
            "QA Validation & Questions",
            _apply_validation,
        )

    if _cur() == "reporting":
        phase("7. Reporting")
        done = await _advance_with_retry(
            "reporting",
            lambda b: (
                f"{WORKFLOW_RULE}\n\n"
                f"Read {b['must_read']}.\n"
                f"Project root: {PROJECT_ROOT}\nRun file: {b['run_file']}\n"
                "Verify the Completion Contract, write the final report in the run file, and update "
                "`Report: produced ...` and `State: complete` in the run file header. Return summary (>=20 chars)."
            ),
            {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]},
            "QA Reporter",
            lambda r: orch.advance_phase(r["summary"], project_root=PROJECT_ROOT),
        )
        log(f"QA run complete: {done}")
        return done

    done = orch.get_step(PROJECT_ROOT)
    log(f"QA run complete: {done}")
    return done


await main()
