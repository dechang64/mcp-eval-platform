#!/usr/bin/env python3
"""CLI for the goal-derived release gate.

    python tools/release_gate_check.py --demo
    python tools/release_gate_check.py --check path/to/RELEASE_CHECK.json
    python tools/release_gate_check.py --dir path/to/manifests --fail-on-veto

The gate audits whether each project's test set was derived from that
project's own goal and is reproducible. It does NOT compare questions across
projects, emit a grade or rank projects.

Global measurement grammar: release_gate/principles.json
Per-project manifest:       RELEASE_CHECK.json (schema in release_gate/)

Offline and deterministic: 0 model calls, 0 network requests, 0 database
writes, no injected wall-clock timestamp. Identical inputs produce
byte-identical report files.
"""
from __future__ import annotations
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import release_gate as R  # noqa: E402

DEFAULT_OUT = os.path.join(ROOT, "test_cases", "generated", "release-gate-demo")


def write_reports(report: dict, out_dir: str,
                  inputs: list[dict] | None = None) -> list:
    os.makedirs(out_dir, exist_ok=True)
    pairs = [
        ("release_gate_report.json",
         json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"),
        ("release_gate_report.md", R.report_markdown(report)),
    ]
    if inputs is not None:
        pairs.append(("release_gate_inputs.json",
                      json.dumps(inputs, ensure_ascii=False, indent=2,
                                 sort_keys=True) + "\n"))
    paths = []
    for name, content in pairs:
        p = os.path.join(out_dir, name)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        paths.append(p)
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", help="path to one RELEASE_CHECK.json")
    ap.add_argument("--dir", help="directory of RELEASE_CHECK manifests")
    ap.add_argument("--demo", action="store_true",
                    help="use the built-in synthetic examples (not measurements)")
    ap.add_argument("--out", default=None, help="output directory")
    ap.add_argument("--fail-on-veto", action="store_true",
                    help="exit 2 if any project is VETOED or NOT_COMPARABLE")
    args = ap.parse_args()

    if not (args.check or args.dir or args.demo):
        ap.error("provide --check <file>, --dir <directory> or --demo")

    if args.demo:
        checks, src = R.load_examples(), "built-in synthetic examples"
        simulated = True
    elif args.check:
        checks, src = [R.load_check(args.check)], args.check
        simulated = False
    else:
        checks = [R.load_check(os.path.join(args.dir, n))
                  for n in sorted(os.listdir(args.dir)) if n.endswith(".json")]
        src, simulated = args.dir, False

    report = R.evaluate_many(checks, simulated_fixture=simulated)
    if args.out:
        out_dir = args.out
    elif args.demo:
        out_dir = DEFAULT_OUT
    elif args.check:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(args.check)),
                               "release_gate")
    else:
        out_dir = os.path.join(os.path.abspath(args.dir), "release_gate")
    paths = write_reports(report, out_dir, checks if args.demo else None)

    print("release gate         :", report["mode"], "v" + report["generator_version"])
    print("principles           :", report["principles_version"],
          "sha=" + report["principles_sha256"][:16])
    print("test-set law         :", report["testset_law"])
    print("source               :", src)
    print("projects             :", len(report["projects"]))
    print("decisions            :", report["aggregate"] or "(none)")
    for a in report["projects"]:
        print("  - %-26s %-30s vetoes=%s unknowns=%s" %
              (a["project_id"], a["decision"],
               ",".join(a["vetoes"]) or "-",
               ",".join(a["unknowns"]) or "-"))
    print("cross-project compare:", report["cross_project_comparison"])
    print("question similarity  :", "NOT CHECKED" if not
          report["question_similarity_checked"] else "CHECKED (unexpected)")
    print("grade / rank         :", report["no_grade"], "/", report["no_rank"])
    print("model/network/db     :", report["model_calls"], "/",
          report["network_requests"], "/", report["database_writes"])
    print("report sha256        :", report["report_sha256"])
    for p in paths:
        print("wrote                :", os.path.relpath(p, ROOT))
    if simulated:
        print("NOTE: synthetic examples only. These are NOT measurements of "
              "any real repository.")

    if args.fail_on_veto and any(
            a["decision"] in ("VETOED", "NOT_COMPARABLE")
            for a in report["projects"]):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
