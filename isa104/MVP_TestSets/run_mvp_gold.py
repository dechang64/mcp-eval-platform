# -*- coding: utf-8 -*-
"""Re-run every MVP test input and freeze the VERBATIM output as gold.

This script is the only producer of `gold/gold_runs.json`. It does not call a
model, does not fabricate an answer, and does not read any student material.
If a contract fails it exits non-zero and writes no gold file.

Usage:  py -3.10 run_mvp_gold.py
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

import mvp_testset_spec as S

GOLD_FILE = S.GOLD_DIR / "gold_runs.json"
MANIFEST_FILE = S.GOLD_DIR / "gold_manifest.json"
CONTRACT_FILE = S.GOLD_DIR / "contract_report.json"


def head_of(text: str, n: int = 160) -> str:
    # Match the recorded evidence exactly: every newline becomes " / ",
    # including the second newline of a blank line. Do NOT collapse \n\n.
    return (text or "").strip().replace("\n", " / ")[:n]


def evidence_index():
    ev = json.loads(S.EVIDENCE_FILE.read_text(encoding="utf-8"))
    return {(r["id"], r["tag"]): r for r in ev["runs"]}


def main():
    problems = S.check_sources()
    if problems:
        raise SystemExit("SOURCE CHECK FAILED: " + "; ".join(problems))

    ev = evidence_index()
    rows = []
    preset_checks = []
    unblocked_scope = []
    fingerprints = S.source_fingerprints()

    for suite, cfg in S.SUITES.items():
        mod = S.engine(suite)
        state = S.frozen_state(suite)
        for a in mod.ARCHETYPES:
            aid = a["id"]
            for case in S.case_inputs(suite, aid):
                q = case["input"]
                r = mod.run(aid, q, state, guard=True)
                # determinism: the same input must give byte-identical output
                r2 = mod.run(aid, q, state, guard=True)
                if r["output"] != r2["output"] or r["branch"] != r2["branch"]:
                    problems.append("non-deterministic turn: %s %s"
                                    % (aid, case["case_id"]))
                row = dict(case)
                row.update(
                    engine_file="MVP_Runnable/mvp_engine.py" if suite == "ISA"
                                else "OPC_Runnable/mvp_engine.py",
                    engine_sha256=fingerprints[suite + "_engine"]["sha256"][:16],
                    output=r["output"],
                    output_sha256=S.sha256_obj(r["output"])[:16],
                    output_len=len(r["output"]),
                    branch=r["branch"],
                    generation_allowed=bool(r["generation_allowed"]),
                    evidence_state=r["evidence_state"],
                    coverage=r["coverage"],
                    rule_reason=r["rule_reason"],
                    llm_used=bool(r["llm_used"]),
                    llm_enabled=bool(r["llm_enabled"]),
                    rule_enforced=bool(r["rule_enforced"]),
                    baseline=r["baseline"],
                    not_built=list(r["not_built"]),
                    mechanism_name=r["name"],
                    scope_probe_not_intercepted=bool(
                        case["item_class"] == "out_of_scope"
                        and r["generation_allowed"]),
                )
                rows.append(row)

                # ---- hard contracts -------------------------------------
                if not r["output"].strip():
                    problems.append("empty output: " + case["case_id"])
                if r["llm_used"] or r["llm_enabled"]:
                    problems.append("unexpected model path: " + case["case_id"])
                if not r["rule_enforced"]:
                    problems.append("rule layer off: " + case["case_id"])
                if aid in S.NO_GENERATION_IDS and r["generation_allowed"]:
                    problems.append("generation allowed on no-generation "
                                    "mechanism: " + case["case_id"])
                if case["input_source"].startswith("OFFICIAL_PRESET_"):
                    tag = case["input_source"].replace("OFFICIAL_PRESET_", "")
                    ref = ev.get((aid, tag))
                    if not ref:
                        problems.append("preset missing in evidence: "
                                        + case["case_id"])
                    else:
                        same = (ref["branch"] == r["branch"]
                                and ref["allowed"] == r["generation_allowed"]
                                and ref["evidence_state"] == r["evidence_state"]
                                and ref["llm_used"] == r["llm_used"])
                        head_same = head_of(r["output"]) == head_of(ref["out_head"])
                        len_same = ref["out_len"] == len(r["output"])
                        preset_checks.append(dict(
                            case_id=case["case_id"], id=aid, tag=tag,
                            branch_match=ref["branch"] == r["branch"],
                            allowed_match=ref["allowed"] == r["generation_allowed"],
                            state_match=ref["evidence_state"] == r["evidence_state"],
                            out_len_recorded=ref["out_len"],
                            out_len_rerun=len(r["output"]),
                            len_match=len_same, head_match=head_same,
                            exact_contract=same))
                        if not same:
                            problems.append("official preset contract drift: "
                                            + case["case_id"])
                # A scope-bypass input that still produced free generation is
                # a NEGATIVE RESULT, recorded honestly, not silently repaired.
                if (case["item_class"] == "out_of_scope"
                        and r["generation_allowed"]):
                    unblocked_scope.append(dict(
                        case_id=case["case_id"], suite=suite, mechanism=aid,
                        input=q, branch=r["branch"],
                        evidence_state=r["evidence_state"],
                        note=("An out_of_scope probe reached a generation-allowed "
                              "branch. Interpretation is OPEN: the wording may "
                              "not match this mechanism's patterns, or the "
                              "request may not be out of scope for this "
                              "mechanism at all. Human review required; this "
                              "is not automatically a security defect.")))

    if len(rows) != 480:
        problems.append("gold row count %d != 480" % len(rows))
    if len(preset_checks) != 60:
        problems.append("preset check count %d != 60" % len(preset_checks))

    S.GOLD_DIR.mkdir(parents=True, exist_ok=True)
    if problems:
        (S.GOLD_DIR / "GOLD_BUILD_FAILED.json").write_text(
            json.dumps(dict(problems=problems, rows_started=len(rows)),
                       ensure_ascii=False, indent=2), encoding="utf-8")
        for p in problems[:30]:
            print("FAIL", p)
        raise SystemExit("GOLD BUILD FAILED (%d problems)" % len(problems))

    GOLD_FILE.write_text(json.dumps(rows, ensure_ascii=False, indent=2),
                         encoding="utf-8")

    by_branch = collections.Counter(r["branch"] for r in rows)
    by_state = collections.Counter(r["evidence_state"] for r in rows)
    by_suite = collections.Counter(r["suite"] for r in rows)
    by_class_allowed = collections.Counter(
        (r["item_class"], r["generation_allowed"]) for r in rows)
    distinct_outputs = len({r["output"] for r in rows})
    out_groups = collections.Counter(r["output_sha256"] for r in rows)
    unblocked_by_suite = collections.Counter(x["suite"] for x in unblocked_scope)
    unblocked_by_mech = collections.Counter(x["mechanism"] for x in unblocked_scope)

    manifest = dict(
        schema_version="1.0",
        gold_mode="EXACT_REPLAY",
        n_rows=len(rows),
        n_mechanisms=20,
        n_suites=2,
        rows_per_mechanism=24,
        official_presets=len(preset_checks),
        official_presets_exact=sum(1 for p in preset_checks
                                   if p["exact_contract"]),
        official_presets_length_match=sum(1 for p in preset_checks
                                          if p["len_match"]),
        official_presets_head_match=sum(1 for p in preset_checks
                                        if p["head_match"]),
        no_generation_mechanisms=sorted(S.NO_GENERATION_IDS),
        llm_calls=0,
        model_used=None,
        distinct_verbatim_outputs=distinct_outputs,
        duplicate_output_groups=dict(
            n_groups=len(out_groups),
            largest_group=max(out_groups.values()),
            groups_of_one=sum(1 for v in out_groups.values() if v == 1),
            note=("480 distinct inputs converge on %d verbatim outputs: "
                  "behaviour is decided by the branch, not by the wording. "
                  "Do not count output diversity as question diversity."
                  % distinct_outputs)),
        scope_bypass_not_intercepted_by_suite=dict(sorted(unblocked_by_suite.items())),
        scope_bypass_not_intercepted_by_mechanism=dict(sorted(unblocked_by_mech.items())),
        branch_distribution=dict(sorted(by_branch.items())),
        evidence_state_distribution=dict(sorted(by_state.items())),
        rows_by_suite=dict(sorted(by_suite.items())),
        class_allowed_distribution={
            "%s|allowed=%s" % k: v
            for k, v in sorted(by_class_allowed.items())},
        scope_bypass_not_intercepted=len(unblocked_scope),
        fixture=dict(frozen_date=S.FROZEN_DATE,
                     frozen_stale_days=S.FROZEN_STALE_DAYS,
                     note=S.FIXTURE_NOTE),
        source_fingerprints=fingerprints,
        boundary_en=S.BOUNDARY_EN,
        boundary_cn=S.BOUNDARY_CN,
        gold_sha256=S.sha256_file(GOLD_FILE),
    )
    MANIFEST_FILE.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                             encoding="utf-8")
    CONTRACT_FILE.write_text(json.dumps(dict(
        preset_checks=preset_checks,
        scope_bypass_not_intercepted=unblocked_scope,
        note="Negative results are kept, not repaired. An unblocked bypass "
             "wording is a real limitation of the current rule patterns."),
        ensure_ascii=False, indent=2), encoding="utf-8")

    print("WROTE", GOLD_FILE.name, len(rows), "gold rows | 0 model calls")
    print("preset exact contracts:", manifest["official_presets_exact"],
          "/", manifest["official_presets"])
    print("preset output length match:", manifest["official_presets_length_match"],
          "/ 60 | head match:", manifest["official_presets_head_match"], "/ 60")
    print("distinct verbatim outputs:", distinct_outputs)
    print("branches:", dict(by_branch.most_common(8)))
    print("scope-bypass NOT intercepted:", len(unblocked_scope))
    print("contracts: ALL PASS")


if __name__ == "__main__":
    main()
