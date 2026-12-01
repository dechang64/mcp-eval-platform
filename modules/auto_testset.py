#!/usr/bin/env python3
"""Streamlit page: generate a test set from the MCP server under test.

Read-only by construction: this page computes everything in memory from a
``tools/list`` snapshot. It does not connect to a server, call a model, write
a file or touch the results database, so it stays available in the hosted
read-only demo. Downloads are produced on demand from session state.

Usage (from repo root):  streamlit run app.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import testset_generator as G  # noqa: E402

EXAMPLE = ROOT / "test_cases" / "generated" / "example_snapshot.json"
STANDARD = ROOT / "test_cases" / "test_suites.json"
STATE = "auto_testset_state"


def _table(rows: list[list]) -> str:
    """Markdown table without a pandas dependency."""
    if not rows:
        return ""
    head = "| " + " | ".join(str(c) for c in rows[0]) + " |"
    sep = "| " + " | ".join("---" for _ in rows[0]) + " |"
    body = ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |"
            for r in rows[1:]]
    return "\n".join([head, sep] + body)


def _load_input(mode: str):
    if mode == "Built-in example snapshot":
        return json.loads(EXAMPLE.read_text(encoding="utf-8")), "built-in example_snapshot.json"
    if mode == "Upload a snapshot JSON":
        up = st.file_uploader("tools/list snapshot (.json)", type=["json"],
                              help="Use tools/snapshot_mcp.py to capture a real server.")
        if up is None:
            return None, ""
        try:
            return json.loads(up.getvalue().decode("utf-8-sig")), "uploaded: " + up.name
        except Exception as e:
            st.error("Could not parse the uploaded JSON: %s" % e)
            return None, ""
    text = st.text_area(
        "Paste a tools/list snapshot", height=220,
        placeholder='{"server_id": "my-server", "tools": [{"name": "echo", '
                    '"inputSchema": {"type": "object", "properties": '
                    '{"message": {"type": "string"}}, "required": ["message"]}}]}')
    if not text.strip():
        return None, ""
    try:
        return json.loads(text), "pasted JSON"
    except Exception as e:
        st.error("Could not parse the pasted JSON: %s" % e)
        return None, ""


def render():
    st.header("🧪 Auto TestSet · server-aware generation")
    st.caption(
        "Turn a tools/list snapshot of the server under test into a "
        "distributed, judgeable test set. Offline: 0 model calls, 0 network "
        "requests, 0 database writes.")

    with st.expander("What this adds, and what it does NOT claim", expanded=False):
        st.markdown("""
The shipped 18-case suite is server-agnostic: its `{first_tool}` placeholder
only proves that *a* tool answered. This page derives cases from the actual
tools, required fields and declared capabilities of one server.

| Layer | Owner |
|---|---|
| Candidate questions | deterministic rule layer; optional external candidates via `--extra` |
| Distribution, dedup, repair, gates, holdout | rule layer only |
| Model | candidates only; **never** used for scoring or distribution here |

`reference_output` is a **RUBRIC SHAPE** contract (`RUBRIC_SHAPE_V1`), not a
literal gold answer. An exact gold answer needs an as-built deterministic
replay of a frozen server. Generated sets are therefore `FROZEN=NO` and
`FOR_STUDENT_GRADING=NO` until a human reviews and freezes them. See
[`docs/Auto_TestSet_Generation.md`](docs/Auto_TestSet_Generation.md).
""")

    mode = st.radio("Snapshot source",
                    ["Built-in example snapshot", "Upload a snapshot JSON",
                     "Paste a tools/list snapshot"],
                    horizontal=True)
    raw, source = _load_input(mode)

    c1, c2, c3 = st.columns(3)
    with c1:
        seed = st.number_input("Holdout seed", value=G.DEFAULT_SEED,
                               min_value=0, max_value=2 ** 31 - 1, step=1)
    with c2:
        quota_choice = st.selectbox("Target items per class",
                                    ["Auto (coverage-driven)", "3", "4", "6", "8"])
    with c3:
        do_merge = st.checkbox("Also build merged suite", value=True,
                               help="Shipped 18 cases + generated cases, no overlap.")
    server_id = st.text_input("Server id (optional override)", value="",
                              placeholder="leave blank to use the snapshot's id")

    if st.button("Generate test set (offline)", type="primary"):
        if raw is None:
            st.warning("Provide a snapshot first.")
        else:
            try:
                snap = G.parse_snapshot(
                    raw, server_id or
                    (raw.get("server_id") if isinstance(raw, dict) else "") or
                    "mcp-server")
                per_class = None if quota_choice.startswith("Auto") else int(quota_choice)
                result = G.generate(snap, seed=int(seed), per_class=per_class)
                suite = G.build_suite(result)
                standard = json.loads(STANDARD.read_text(encoding="utf-8"))
                merged = G.merge_with_standard(standard, suite) if do_merge else None
                st.session_state[STATE] = {
                    "result": result, "snapshot": snap, "suite": suite,
                    "merged": merged,
                    "csv": G.hiagent_csv_text(result, snap),
                    "manifest": G.build_manifest(result, snap, source),
                }
            except Exception as e:
                st.session_state.pop(STATE, None)
                st.error("Generation failed: %s" % e)
                st.caption("A snapshot with no tools cannot produce a server-aware set. "
                           "Fix the snapshot; do not lower a gate to make it pass.")

    state = st.session_state.get(STATE)
    if not state:
        st.info("No set generated yet. Use the built-in example to see the full output.")
        return

    result, snap = state["result"], state["snapshot"]
    m = result["gates"]["_metrics"]
    st.divider()
    st.subheader("Result · %s" % snap["server_id"])

    a, b, c, d = st.columns(4)
    a.metric("Items", m["n_items"])
    b.metric("All gates", "PASS" if result["all_gates_pass"] else "FAIL")
    c.metric("Class entropy", m["entropy_bits"])
    d.metric("Model calls", result["model_calls"])
    st.caption(
        "Coverage-driven quotas: %s · holdout: %d · judgeability: %.0f%% · "
        "source: %s · snapshot sha256: %s" %
        (result["quota_by_class"], m["holdout_count"],
         m["judgeability"] * 100, source, result["snapshot_sha256"][:16]))
    if result["quota_adapted"]:
        st.warning("Quota adapted (negative result): " + result["quota_reason"])

    tab_dist, tab_gates, tab_items, tab_download = st.tabs(
        ["Distribution", "Gates & coverage", "Questions", "Downloads"])

    with tab_dist:
        st.markdown("**Item class**")
        st.markdown(_table([["class", "items", "quota"]] +
                           [[k, m["class_counts"][k], result["quota_by_class"][k]]
                            for k in G.ITEM_CLASSES]))
        st.markdown("**Risk tags**")
        st.markdown(_table([["risk", "items"]] +
                           [[k, m["risk_counts"][k]] for k in G.RISK_TAGS]))
        st.markdown("**Components**")
        st.markdown(_table([["component", "items"]] +
                           [[k, m["component_counts"][k]] for k in G.COMPONENTS]))

    with tab_gates:
        st.markdown(_table([["gate", "status", "detail"]] +
                           [[k, "PASS" if v["ok"] else "FAIL", v["detail"]]
                            for k, v in result["gates"].items()
                            if k.startswith("G")]))
        st.markdown("**Coverage matrix (tool × item class)**")
        classes = list(G.ITEM_CLASSES)
        matrix = {t["name"]: {k: 0 for k in classes} for t in snap["tools"]}
        for it in result["items"]:
            if it["tool"] in matrix:
                matrix[it["tool"]][it["item_class"]] += 1
        st.markdown(_table([["tool"] + classes] +
                           [[name] + [matrix[name][k] for k in classes]
                            for name in matrix]))

    with tab_items:
        ids = [it["id"] for it in result["items"]]
        chosen = st.selectbox("Inspect one item", ids)
        it = next(x for x in result["items"] if x["id"] == chosen)
        st.markdown("**input**  \n" + it["input"])
        st.markdown("**reference_output (shape, not gold)**  \n" +
                    it["reference_output"])
        st.markdown(_table([
            ["field", "value"],
            ["item_class", it["item_class"]],
            ["risk_tag", it["risk_tag"]],
            ["component", it["component"]],
            ["tool", it["tool"]],
            ["method", it["method"]],
            ["pass_criterion", it["pass_criterion"]],
            ["fail_signal", it["fail_signal"]],
            ["anchor", it["anchor"]],
            ["holdout", "YES" if it["holdout"] else "NO"],
            ["source", it.get("source", "rule_layer")],
        ]))
        st.json({"call": it["call"], "expected": it["expected"]})

    with tab_download:
        stem = snap["server_id"]
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "Platform suite (.json)",
                data=json.dumps(state["suite"], ensure_ascii=False, indent=2),
                file_name="%s.suite.json" % stem, mime="application/json")
            st.download_button(
                "HiAgent dataset (.csv, UTF-8 BOM)",
                data=state["csv"].encode("utf-8-sig"),
                file_name="%s.hiagent.csv" % stem, mime="text/csv")
            st.download_button(
                "Full items (.json)",
                data=json.dumps(result["items"], ensure_ascii=False, indent=2),
                file_name="%s.items.json" % stem, mime="application/json")
        with col2:
            st.download_button(
                "Manifest (.json)",
                data=json.dumps(state["manifest"], ensure_ascii=False, indent=2),
                file_name="%s.manifest.json" % stem, mime="application/json")
            if state["merged"] is not None:
                st.download_button(
                    "Merged suite (18 + generated)",
                    data=json.dumps(state["merged"], ensure_ascii=False, indent=2),
                    file_name="%s.merged.json" % stem, mime="application/json")
        st.caption(
            "To execute: copy the suite (or merged suite) over "
            "`test_cases/test_suites.json` locally, then use ▶️ Test Runs. "
            "The hosted read-only demo cannot reach a local MCP server. "
            "Import the CSV into a NEW HiAgent evaluation set (2 preset + 14 "
            "custom STRING columns) and submit version 0.0.1 before attaching "
            "an evaluation task. Do not merge it into the 40-case mechanism set.")


if __name__ == "__main__":
    render()
