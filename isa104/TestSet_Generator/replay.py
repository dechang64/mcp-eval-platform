# -*- coding: utf-8 -*-
"""Offline recomputation from the SAVED real model outputs.

No network, no second API spend. run_demo.py stores each model reply verbatim
under demo_output/raw/{project}_{mode}_{call_index:02d}.json and records the
call order in run_trace.json. This script replays those exact replies through
the current deterministic rule layer and rebuilds every CSV / JSON artefact.

Use it after changing a gate, a quota or a scoring rule. If a rule change
alters the measured gaps, the repair replies are still the ones actually saved
from the original run - replay never invents a new model answer.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import engine as E
import rubric_map as M

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "demo_output"
RAW = OUT / "raw"
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))["projects"]
BY_KEY = {p["key"]: p for p in PROJECTS}
NOTE = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))["_note"]

trace = json.loads((OUT / "run_trace.json").read_text(encoding="utf-8"))
calls = trace["calls"]


def raw_items(i: int) -> list:
    c = calls[i - 1]  # 1-based call index
    path = RAW / f"{c['project']}_{c['mode']}_{i:02d}.json"
    if not path.exists():
        raise SystemExit(f"missing saved model reply: {path}")
    obj = json.loads(path.read_text(encoding="utf-8"))
    items = obj.get("items") or []
    if len(items) != c["returned"]:
        raise SystemExit(f"reply count mismatch at call {i}: "
                         f"{len(items)} vs trace {c['returned']}")
    return items


def replay_quota(key: str, quota_i: int, repair_idx: list[int]):
    p = BY_KEY[key]
    items, rep = E.finalise(raw_items(quota_i), p)
    repair_log = []
    for r, idx in enumerate(repair_idx, 1):
        if rep["all_pass"] or not rep["gaps"]:
            break
        extra = E.normalize(raw_items(idx), p)
        merged = items + extra
        items, rep = E.finalise(merged, p)
        repair_log.append({"round": r, "added": len(extra),
                           "gaps_after": len(rep["gaps"]),
                           "gates_passed": rep["gates_passed"]})
    return items, rep, repair_log


def as_row(name, rep, override=None):
    row = {
        "run": name, "n": rep["n"],
        **{c: rep["class_counts"][c] for c in E.CLASSES},
        "unknown_class": rep["unknown_class"],
        "entropy_norm": rep["entropy_norm"],
        "abstain_ratio": rep["abstain_ratio"],
        "judgeable_ratio": rep["judgeable_ratio"],
        "risk_cells": rep["risk_cells"], "risk_total": rep["risk_total"],
        "duplicates": rep["duplicates"], "leaks": rep["leaks"],
        "gates_passed": rep["gates_passed"], "gates_total": rep["gates_total"],
        "all_pass": rep["all_pass"],
    }
    if override:
        row.update(override)
    return row


def write_csv(name, rows):
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ replay S2 study
p2 = BY_KEY["S2"]
free_items = E.assign_holdout(E.normalize(raw_items(1), p2)[:M.N_ITEMS])
free_rep = E.evaluate(free_items, p2)
pool = E.dedup(E.normalize(raw_items(2), p2))[0]
schema_rep = E.evaluate(E.assign_holdout(pool[:M.N_ITEMS]), p2)
rnd = E.random_baseline(pool, n=M.N_ITEMS, runs=20)
maj_rep = E.evaluate(E.assign_holdout(
    E.majority_baseline(pool[:M.N_ITEMS], M.N_ITEMS)), p2)
quota_items, quota_rep, repair_log = replay_quota("S2", 3, [4, 5])

rows = [
    as_row("B0 majority (all items in the most frequent class)", maj_rep),
    as_row("B1 random draws from the same candidate pool (20 runs, mean)",
           free_rep, {
               "n": M.N_ITEMS,
               **{c: rnd["class_counts"][c] for c in E.CLASSES},
               "unknown_class": 0,
               "entropy_norm": rnd["entropy_norm"],
               "abstain_ratio": rnd["abstain_ratio"],
               "judgeable_ratio": rnd["judgeable_ratio"],
               "risk_cells": rnd["risk_cells"], "risk_total": rnd["risk_total"],
               "duplicates": 0, "leaks": 0,
               "gates_passed": rnd["gates_passed"],
               "all_pass": rnd["all_pass_runs"] > 0}),
    as_row("B2 free LLM (no schema, no quota)", free_rep),
    as_row("B3 schema-only LLM (schema, no quota)", schema_rep),
    as_row("B4 quota + rule layer + repair (proposed)", quota_rep),
]
write_csv("baseline_comparison.csv", rows)

# ------------------------------------------------------------------ four test sets
plan = {
    "S1": (6, [7]),
    "S2": (3, [4, 5]),
    "S3": (8, [9, 10]),
    "S4": (11, []),
}
matrix_rows, summary = [], {}
for key, (qi, ri) in plan.items():
    proj = BY_KEY[key]
    if key == "S2":
        items, rep, log = quota_items, quota_rep, repair_log
    else:
        items, rep, log = replay_quota(key, qi, ri)
    payload = {
        "project": key, "agent": proj["agent_name"],
        "source_note": NOTE, "project_card_source": proj["evidence"],
        "generated_by": "AMAX Router via single gateway llm_router.py",
        "model": trace.get("model"),
        "official_criteria": {
            "step7": [s[2] for s in M.STEP7],
            "risks": [r[1] for r in M.RISKS],
            "evaluation_bands": [b[1] for b in M.BANDS],
        },
        "distribution_gates_are": "teaching defaults, NOT official rubric",
        "quota": M.CLASS_QUOTA, "metrics": rep, "repair_log": log,
        "items": items,
    }
    (OUT / f"testset_{key}.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    summary[key] = {"agent": proj["agent_name"], "n": rep["n"],
                    "gates": f"{rep['gates_passed']}/{rep['gates_total']}",
                    "all_pass": rep["all_pass"], "gaps": rep["gaps"]}
    matrix_rows.append({
        "project": key, "agent": proj["agent_name"],
        **{f"class_{c}": rep["class_counts"][c] for c in E.CLASSES},
        **{f"risk_{r}": rep["risk_counts"][r] for r in E.RISK_IDS},
        **{f"component_{c}": rep["component_counts"][c] for c in E.COMPONENT_IDS},
        "abstain_ratio": rep["abstain_ratio"],
        "judgeable_ratio": rep["judgeable_ratio"],
        "entropy_norm": rep["entropy_norm"], "holdout": rep["holdout"],
        "gates_passed": rep["gates_passed"], "all_pass": rep["all_pass"],
    })
write_csv("coverage_matrix.csv", matrix_rows)

trace.update({
    "replayed_from_raw": True,
    "replay_note": "All artefacts recomputed offline from the 11 saved real "
                   "model replies; no new model call was made.",
    "summary": summary,
    "baselines": {"random": rnd, "majority": as_row("majority", maj_rep)},
})
(OUT / "run_trace.json").write_text(
    json.dumps(trace, ensure_ascii=False, indent=1), encoding="utf-8")

print("REPLAY COMPLETE (offline, 0 model calls)")
for r in rows:
    print(f"  {r['run'][:52]:<52} | ent {r['entropy_norm']} | "
          f"judge {r['judgeable_ratio']} | risk {r['risk_cells']}/5 | "
          f"gates {r['gates_passed']}/9")
for k, v in summary.items():
    print(f"  {k}: {v['n']} items, gates {v['gates']}, gaps {len(v['gaps'])}")
