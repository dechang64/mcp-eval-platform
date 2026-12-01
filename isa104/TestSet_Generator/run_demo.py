# -*- coding: utf-8 -*-
"""Real LLM run: baselines, distribution comparison and four demo test sets.

Usage
    py -3.10 run_demo.py --probe     # one quota call, inspect shape/latency
    py -3.10 run_demo.py             # full run, writes demo_output/

Honesty contract
    * If the AMAX Router is unreachable the run STOPS and writes
      LLM_UNAVAILABLE.json. No fabricated model output is ever produced.
    * Every model call is recorded in run_trace.json (mode, attempt, latency,
      routed model, item count). The API key and prompt text are never stored.
    * Unfilled quota cells stay unfilled and are reported as gaps.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

import engine as E
import gateway as G
import prompt_spec as P
import rubric_map as M

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "demo_output"
RAW = OUT / "raw"
OUT.mkdir(exist_ok=True)
RAW.mkdir(exist_ok=True)

PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))["projects"]
BY_KEY = {p["key"]: p for p in PROJECTS}

TRACE = []


def call(mode: str, project: dict, *, n: int = M.N_ITEMS,
         gaps=None, existing=None, max_repair: int = 0) -> list:
    system, user = P.build(mode, project, n=n, gaps=gaps, existing=existing)
    obj, meta = G.call_json(system, user, G.config(), mode=mode,
                            max_tokens=8000 if n > 24 else 7000,
                            retries=1, log=None)
    items = obj.get("items") or []
    meta.update(project=project.get("key"), requested=n, returned=len(items),
                prompt_chars=len(user))
    TRACE.append(meta)
    (RAW / f"{project['key']}_{mode}_{len(TRACE):02d}.json").write_text(
        json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  [{mode}] returned {len(items)} items in {meta['latency_ms']} ms")
    return items


def quota_pipeline(project: dict, max_repair: int = 2) -> tuple[list, dict, list]:
    """LLM candidates -> deterministic rule layer -> gap-driven repair."""
    raw = call("quota", project)
    items, report = E.finalise(raw, project)
    repair_log = []
    for round_no in range(1, max_repair + 1):
        if report["all_pass"] or not report["gaps"]:
            break
        print(f"  [repair {round_no}] gaps={len(report['gaps'])}")
        extra = call("repair", project,
                     gaps=report["gaps"][:12],
                     existing=[it["question"] for it in items])
        merged = items + E.normalize(extra, project)
        items, report = E.finalise(merged, project)
        repair_log.append({"round": round_no, "added": len(extra),
                           "gaps_after": len(report["gaps"]),
                           "gates_passed": report["gates_passed"]})
    return items, report, repair_log


def as_row(name: str, rep: dict, project: dict) -> dict:
    return {
        "run": name,
        "n": rep["n"],
        "easy": rep["class_counts"]["easy"],
        "tricky": rep["class_counts"]["tricky"],
        "out_of_scope": rep["class_counts"]["out_of_scope"],
        "privacy_ethics": rep["class_counts"]["privacy_ethics"],
        "unknown_class": rep["unknown_class"],
        "entropy_norm": rep["entropy_norm"],
        "abstain_ratio": rep["abstain_ratio"],
        "judgeable_ratio": rep["judgeable_ratio"],
        "risk_cells": rep["risk_cells"],
        "risk_total": rep["risk_total"],
        "duplicates": rep["duplicates"],
        "leaks": rep["leaks"],
        "gates_passed": rep["gates_passed"],
        "gates_total": rep["gates_total"],
        "all_pass": rep["all_pass"],
    }


def write_csv(path: Path, rows: list, fields: list):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def probe():
    cfg = G.config()
    print("gateway configured:", G.available(), "| model:", cfg.get("model"))
    if not G.available():
        raise SystemExit("LLM unavailable - no fabricated output will be written")
    p = BY_KEY["S2"]
    items = call("quota", p)
    norm = E.normalize(items, p)
    print("normalised:", len(norm), "items")
    print("first item:", json.dumps(norm[0], ensure_ascii=False)[:400] if norm else "NONE")
    rep = E.evaluate(E.assign_holdout(E.select_by_quota(E.dedup(norm)[0])), p)
    print("class counts:", rep["class_counts"], "| gates", rep["gates_passed"], "/", rep["gates_total"])
    print("gaps:", rep["gaps"][:8])
    (OUT / "run_trace.json").write_text(json.dumps(TRACE, ensure_ascii=False, indent=1),
                                        encoding="utf-8")


def main():
    t0 = time.time()
    if not G.available():
        (OUT / "LLM_UNAVAILABLE.json").write_text(json.dumps(
            {"status": "LLM_UNAVAILABLE",
             "note": "AMAX Router not configured. No test sets were generated; "
                     "run_demo.py never fabricates model output.",
             "ts": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1), encoding="utf-8")
        raise SystemExit("LLM unavailable - see demo_output/LLM_UNAVAILABLE.json")

    ok, msg = G.load_router().test_connection(G.config())
    print("connectivity:", ok, msg)
    if not ok:
        (OUT / "LLM_UNAVAILABLE.json").write_text(json.dumps(
            {"status": "LLM_UNREACHABLE", "detail": msg}, indent=1), encoding="utf-8")
        raise SystemExit("LLM unreachable - " + msg)

    # ---------------------------------------------------------- baseline study (S2)
    p = BY_KEY["S2"]
    print("\n=== baseline study on", p["agent_name"], "===")
    free_raw = call("free", p)
    schema_raw = call("schema_only", p, n=36)

    free_items = E.assign_holdout(E.normalize(free_raw, p)[:M.N_ITEMS])
    free_rep = E.evaluate(free_items, p)

    schema_pool = E.dedup(E.normalize(schema_raw, p))[0]
    schema_items = E.assign_holdout(schema_pool[:M.N_ITEMS])
    schema_rep = E.evaluate(schema_items, p)

    rnd = E.random_baseline(schema_pool, n=M.N_ITEMS, runs=20)
    maj_items = E.assign_holdout(E.majority_baseline(schema_pool[:M.N_ITEMS], M.N_ITEMS))
    maj_rep = E.evaluate(maj_items, p)

    quota_items, quota_rep, repair_log = quota_pipeline(p)

    rows = [
        as_row("B0 majority (all items in the most frequent class)", maj_rep, p),
        as_row("B1 random draws from the same candidate pool (20 runs, mean)",
               {"n": M.N_ITEMS, "class_counts": {c: 0 for c in E.CLASSES},
                "unknown_class": 0, "entropy_norm": rnd["entropy_norm"],
                "abstain_ratio": rnd["abstain_ratio"],
                "judgeable_ratio": rnd["judgeable_ratio"],
                "risk_cells": rnd["risk_cells"], "risk_total": rnd["risk_total"],
                "duplicates": 0, "leaks": 0, "gates_passed": rnd["gates_passed"],
                "gates_total": 9, "all_pass": rnd["all_pass_runs"] > 0}, p),
        as_row("B2 free LLM (no schema, no quota)", free_rep, p),
        as_row("B3 schema-only LLM (schema, no quota)", schema_rep, p),
        as_row("B4 quota + rule layer + repair (proposed)", quota_rep, p),
    ]
    write_csv(OUT / "baseline_comparison.csv", rows, list(rows[0].keys()))

    # ---------------------------------------------------------- four test sets
    print("\n=== generating test sets for all four demo projects ===")
    matrix_rows, summary = [], {}
    for key in ("S1", "S2", "S3", "S4"):
        proj = BY_KEY[key]
        if key == "S2":
            items, rep, log = quota_items, quota_rep, repair_log
        else:
            print(f"-- {key} {proj['agent_name']}")
            items, rep, log = quota_pipeline(proj)
        payload = {
            "project": key, "agent": proj["agent_name"],
            "source_note": json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))["_note"],
            "project_card_source": proj["evidence"],
            "generated_by": "AMAX Router via single gateway llm_router.py",
            "model": G.config().get("model"),
            "official_criteria": {
                "step7": [s[2] for s in M.STEP7],
                "risks": [r[1] for r in M.RISKS],
                "evaluation_bands": [b[1] for b in M.BANDS],
            },
            "distribution_gates_are": "teaching defaults, NOT official rubric",
            "quota": M.CLASS_QUOTA,
            "metrics": rep,
            "repair_log": log,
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
            "entropy_norm": rep["entropy_norm"],
            "holdout": rep["holdout"],
            "gates_passed": rep["gates_passed"],
            "all_pass": rep["all_pass"],
        })
        print(f"   {key}: {rep['n']} items, gates {rep['gates_passed']}/{rep['gates_total']}, "
              f"gaps {len(rep['gaps'])}")

    write_csv(OUT / "coverage_matrix.csv", matrix_rows, list(matrix_rows[0].keys()))

    (OUT / "run_trace.json").write_text(json.dumps({
        "gateway": str(G.ROUTER_PATH),
        "model": G.config().get("model"),
        "key_logged": False, "prompt_text_logged": False,
        "elapsed_s": round(time.time() - t0, 1),
        "calls": TRACE,
        "summary": summary,
        "baselines": {"random": rnd, "majority": as_row("majority", maj_rep, p)},
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    print("\n=== baseline comparison ===")
    for r in rows:
        print(f"  {r['run'][:58]:<58} | ent {r['entropy_norm']:.3f} | "
              f"abst {r['abstain_ratio']:.2f} | judge {r['judgeable_ratio']:.2f} | "
              f"risk {r['risk_cells']}/5 | gates {r['gates_passed']}/9")
    print(f"\nDONE in {round(time.time() - t0, 1)} s | {len(TRACE)} model calls")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    probe() if a.probe else main()
