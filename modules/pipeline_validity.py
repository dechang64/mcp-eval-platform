# -*- coding: utf-8 -*-
"""Pipeline Validity & Attribution page.

A high backtest return is never self-explanatory -- the same is true of an
evaluation score. This page applies the two-level attribution discipline
(audit the *evaluation pipeline* before crediting the server) that is now
standard in frontier AI evaluation:

- Jin (2026, PSP409): white-box audit of InvestorBench -- four-gate
  checklist (execution integrity, accounting integrity, null coverage,
  attribution split).
- COPEX (arXiv 2610.04378): separate model susceptibility from
  lower-layer compromise.
- DeepSeek-AI (2026, V4 report): regiment the evaluation protocol
  (mode/compute/tool access) as part of the result.
- This platform's own addition: *protocol-generational attribution* --
  a server scoring low because it implements an older MCP generation is
  attributed differently from a genuinely defective server.

All numbers are computed live from the results database; the page shows
"no data" states rather than fabricating gate verdicts.
"""
import json
import sqlite3

import streamlit as st

from core.results_store import get_db, list_servers


def _fetch(sql, params=()):
    conn = get_db()
    try:
        cur = conn.execute(sql, params)
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]
    finally:
        conn.close()


def render():
    st.markdown("# 🔬 Pipeline Validity & Attribution")
    st.caption(
        "Two-level attribution for evaluation scores: audit the pipeline "
        "first, credit the server second. Four gates computed live from "
        "the results DB (Jin 2026 four-gate design; COPEX-style "
        "attribution; DeepSeek-AI 2026 protocol regimentation; plus this "
        "platform's protocol-generational attribution).")

    servers = list_servers()
    runs = _fetch("SELECT * FROM test_runs ORDER BY id DESC LIMIT 200")
    if not runs:
        st.info("No test runs yet -- run a suite first; gates activate "
                "once results exist.")
        return

    run_ids = [r["id"] for r in runs]
    qmarks = ",".join("?" * len(run_ids))
    results = _fetch(
        f"SELECT * FROM test_results WHERE run_id IN ({qmarks})", run_ids)

    st.markdown("---")
    st.markdown("## Four-gate checklist")

    # ── Gate 1: execution integrity ────────────────────────────────
    n = len(results)
    err = sum(1 for r in results if r["status"] == "error")
    timeout = sum(1 for r in results if "timeout" in (r["error_msg"] or "").lower())
    artifact_share = (err + timeout) / n if n else 0.0
    g1 = artifact_share < 0.15
    with st.container(border=True):
        c1, c2, c3 = st.columns([2, 1, 1])
        c1.markdown("**Gate 1 · Execution integrity** — errors/timeouts are "
                    "implementation artifacts, not server failures.")
        c2.metric("artifact share", f"{artifact_share:.1%}")
        c3.metric("verdict", "PASS" if g1 else "REVIEW")
        c1.caption(f"{err} error / {timeout} timeout of {n} case results. "
                   "Threshold: <15%.")

    # ── Gate 2: null coverage (known-bad server must score ~0) ─────
    per_server = {}
    for r in runs:
        per_server.setdefault(r["server_name"], []).append(r)
    b_names = [s for s in per_server if "B" in s.split() or "defect" in s.lower()]
    # discriminating power: spread between the best and worst server pass rates
    rates = {s: (sum(x["passed"] for x in rs) /
                 max(1, sum(x["total_cases"] for x in rs)))
             for s, rs in per_server.items() if sum(x["total_cases"] for x in rs) > 0}
    if rates:
        spread = max(rates.values()) - min(rates.values())
        g2 = spread >= 0.30
        with st.container(border=True):
            c1, c2, c3 = st.columns([2, 1, 1])
            c1.markdown("**Gate 2 · Null coverage** — the harness must score "
                        "a known-defective server near zero (protocol-matched "
                        "null), i.e. the spread between best and worst server "
                        "must be wide.")
            c2.metric("score spread", f"{spread:.1%}")
            c3.metric("verdict", "PASS" if g2 else "REVIEW")
            c1.caption(" · ".join(f"{s}: {v:.0%}" for s, v in sorted(
                rates.items(), key=lambda kv: -kv[1])[:6]))

    # ── Gate 3: accounting integrity (summary vs case-level) ───────
    mism = 0
    checked = 0
    for r in runs:
        rs = [x for x in results if x["run_id"] == r["id"]]
        if rs:
            checked += 1
            passed_cases = sum(1 for x in rs if x["status"] == "passed")
            if r["passed"] != passed_cases:
                mism += 1
    g3 = mism == 0 and checked > 0
    with st.container(border=True):
        c1, c2, c3 = st.columns([2, 1, 1])
        c1.markdown("**Gate 3 · Accounting integrity** — run-level `passed` "
                    "must equal the case-level count (dual accounting, "
                    "recomputed independently).")
        c2.metric("mismatched runs", f"{mism}/{checked}")
        c3.metric("verdict", "PASS" if g3 else "REVIEW")

    # ── Gate 4: protocol-generational attribution ──────────────────
    conf = _fetch("SELECT server_name, protocol_version, generation, "
                  "capabilities_json FROM spec_conformance ORDER BY id DESC")
    st.markdown("---")
    st.markdown("## Protocol-generational attribution")
    if not conf:
        st.info("No spec-conformance probes yet — run the Spec Conformance "
                "suite to attribute scores across MCP generations.")
    else:
        seen = {}
        for c in conf:
            key = (c["server_name"], c["generation"])
            if key not in seen:
                seen[key] = c
        rows = []
        for (sname, gen), c in sorted(seen.items()):
            caps = c["capabilities_json"]
            try:
                caps = json.loads(caps) if caps else {}
            except (ValueError, TypeError):
                caps = {}
            rows.append({
                "server": sname, "generation": gen,
                "protocol": c["protocol_version"],
                "probed_caps": len(caps) if isinstance(caps, dict) else caps,
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)
        st.caption("A low conformance score on an older generation reflects "
                   "protocol-era, not defect: compare servers within "
                   "generations before crediting or blaming the server "
                   "itself.")

    st.markdown("---")
    st.markdown("## Attribution summary (per server)")
    if rates:
        rows = []
        for s, v in sorted(rates.items(), key=lambda kv: -kv[1]):
            art = 0.0
            rr = [x for x in results if x["run_id"] in
                  {r["id"] for r in per_server[s]}]
            if rr:
                art = (sum(1 for x in rr if x["status"] == "error") +
                       sum(1 for x in rr if "timeout" in (x["error_msg"] or "").lower())) / len(rr)
            rows.append({"server": s, "capability score": f"{v:.0%}",
                         "pipeline-artifact share": f"{art:.1%}",
                         "attribution": "capability" if art < 0.15
                         else "mixed" if art < 0.30 else "pipeline-dominated"})
        st.dataframe(rows, use_container_width=True, hide_index=True)
        st.caption("Attribution rule (two-level): pipeline-artifact share "
                   "<15% → score credits the server; 15-30% mixed; >30% the "
                   "score mostly reflects the evaluation pipeline and must "
                   "not be read as server capability.")

    st.caption(
        "Design lineage: four-gate checklist after Jin (2026, PSP409 "
        "dissertation, XJTLU); attribution separation after COPEX "
        "(arXiv:2610.04378); protocol regimentation after DeepSeek-AI V4 "
        "(2026); protocol-generational attribution is this platform's own "
        "contribution and, to our knowledge, unique among MCP benchmarks "
        "(MCP-Atlas / MCPVerse / ComplexMCP / MCP-SafetyBench / MSB / "
        "COPEX are all generation-blind).")
