#!/usr/bin/env python3
"""CLI for the measurement-first MCP qualification gate.

    python tools/qualify.py --demo
    python tools/qualify.py --batch my_batch.json --out out_dir
    python tools/qualify.py --batch my_batch.json --fail-on-veto

The command is offline and deterministic: identical inputs produce
byte-identical report files. No model call, no network request, no database
write. It never injects a wall-clock timestamp; the execution time comes from
the batch protocol, so a missing time is reported as UNSPECIFIED.

A batch is a JSON object with::

    {
      "batch_id": "...",
      "protocol": {"seed": ..., "fixed_suite_sha256": "...",
                   "runner_version": "...", "generator_version": "...",
                   "executed_at": "..."},
      "requirement": {"required_capabilities": [...], ...},
      "candidates": [
        {"server_id": "...",
         "snapshot": {"tools": [...], ...},
         "fixed_suite": {"suite_sha256": "...",
                         "results": [{"case_id": "FN-001", "status": "passed"}]},
         "contract": {"result": {...}, "executed": [...]},
         "workflow": {"traces": [...]},
         "cost": {"p95_ms": ..., "tool_calls": ..., "tokens": ...},
         "blind_review": {"conducted": true, "wins": ..., "ties": ...,
                          "losses": ..., "loss_notes": [...]},
         "side_effects": []}
      ]
    }

Use ``--demo`` to see a fully worked synthetic example. Its results are
fabricated and must never be used to select a real server.
"""
from __future__ import annotations
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import qualification as Q  # noqa: E402

DEFAULT_OUT = os.path.join(ROOT, "test_cases", "generated",
                           "qualification-demo")


def write_reports(report: dict, out_dir: str, batch: dict | None = None) -> list:
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    pairs = [
        ("qualification_report.json",
         json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"),
        ("qualification_report.md", Q.report_markdown(report)),
    ]
    if batch is not None:
        pairs.append(("qualification_batch.json",
                      json.dumps(batch, ensure_ascii=False, indent=2,
                                 sort_keys=True) + "\n"))
    for name, content in pairs:
        p = os.path.join(out_dir, name)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        paths.append(p)
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch", help="path to a batch JSON collected from real runs")
    ap.add_argument("--suite", help="override the fixed suite JSON path")
    ap.add_argument("--out", default=None, help="output directory")
    ap.add_argument("--demo", action="store_true",
                    help="use the built-in synthetic fixture (not real measurements)")
    ap.add_argument("--fail-on-veto", action="store_true",
                    help="exit 2 if any candidate is VETOED or NOT_COMPARABLE")
    args = ap.parse_args()

    if not args.batch and not args.demo:
        ap.error("provide --batch <file> or --demo")

    suite = Q.load_suite(args.suite)
    if args.demo:
        batch = Q.build_demo_batch(suite)
        batch_source = "built-in synthetic fixture"
    else:
        with open(args.batch, "r", encoding="utf-8-sig") as f:
            batch = json.load(f)
        batch_source = args.batch

    report = Q.evaluate_batch(batch, suite)
    out_dir = args.out or (DEFAULT_OUT if args.demo else
                           os.path.join(os.path.dirname(os.path.abspath(args.batch)),
                                        "qualification"))
    paths = write_reports(report, out_dir, batch if args.demo else None)

    print("qualification gate   :", Q.MODE, "v" + Q.QUAL_VERSION)
    print("batch source         :", batch_source)
    print("batch / comparability:", report["batch_id"],
          "/", report["comparability"]["status"])
    if report["comparability"]["problems"]:
        for p in report["comparability"]["problems"]:
            print("  !", p)
    print("suite                :", report["suite"]["path"],
          "(" + str(report["suite"]["n_cases"]) + " cases)",
          "sha=" + report["suite"]["sha256"][:16])
    print("decisions            :", report["aggregate"] or "(no candidates)")
    for c in report["candidates"]:
        print("  - %-22s %-28s vetoes=%s" %
              (c["server_id"], c["decision"], ",".join(c["vetoes"]) or "-"))
    print("disclosures          :", len(report["disclosures"]),
          "(blanks, losses, boundaries)")
    print("model/network/db     :", report["model_calls"], "/",
          report["network_requests"], "/", report["database_writes"])
    print("report sha256        :", report["report_sha256"])
    for p in paths:
        print("wrote                :", os.path.relpath(p, ROOT))
    if report["simulated_fixture"]:
        print("NOTE: synthetic fixture only. These are NOT measurements of "
              "any real server.")

    if args.fail_on_veto and any(
            c["decision"] in ("VETOED", "NOT_COMPARABLE")
            for c in report["candidates"]):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
