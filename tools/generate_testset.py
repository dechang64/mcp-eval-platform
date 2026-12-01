#!/usr/bin/env python3
"""Generate a server-aware MCP test set from a tools/list snapshot.

Offline by default: no server connection, no model call, no database write.
The generated suite is directly consumable by core/test_runner.py, and the
CSV is importable into HiAgent (UTF-8 BOM, 2 preset + 14 custom columns).

Examples
--------
  python tools/generate_testset.py --demo
  python tools/generate_testset.py --snapshot my_server.json --out out/
  python tools/generate_testset.py --snapshot my_server.json --merge --seed 20261201
  python tools/generate_testset.py --snapshot my_server.json --extra llm_candidates.json

To capture a real server first:
  python tools/snapshot_mcp.py --name test-echo --command python \
      --args test_server.py --out test_cases/generated/test-echo.snapshot.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core import testset_generator as G  # noqa: E402

STANDARD_SUITE = ROOT / "test_cases" / "test_suites.json"
DEFAULT_OUT = ROOT / "test_cases" / "generated"
EXAMPLE_SNAPSHOT = DEFAULT_OUT / "example_snapshot.json"


def load_json(path: Path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snapshot", help="tools/list snapshot JSON (see example_snapshot.json)")
    ap.add_argument("--demo", action="store_true", help="use the checked-in example snapshot")
    ap.add_argument("--snapshot-text", help="inline JSON snapshot instead of a file")
    ap.add_argument("--server-id", default="", help="override the snapshot's server id")
    ap.add_argument("--seed", type=int, default=G.DEFAULT_SEED)
    ap.add_argument("--per-class", type=int, default=None,
                    help="target items per class (default: max(6, n_tools), capped by the pool)")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--extra", help="optional external candidate JSON (model-produced or hand-written)")
    ap.add_argument("--merge", action="store_true",
                    help="also write <id>.merged.json = shipped suite + generated cases")
    ap.add_argument("--fail-on-gate", action="store_true",
                    help="exit 2 if any gate fails (default: report and still write)")
    args = ap.parse_args(argv)

    if sum(bool(x) for x in (args.snapshot, args.demo, args.snapshot_text)) != 1:
        ap.error("choose exactly one of --snapshot / --demo / --snapshot-text")

    if args.demo:
        raw, source = load_json(EXAMPLE_SNAPSHOT), "checked-in example_snapshot.json"
    elif args.snapshot:
        path = Path(args.snapshot)
        raw, source = load_json(path), str(path)
    else:
        raw, source = json.loads(args.snapshot_text), "inline --snapshot-text"

    snapshot = G.parse_snapshot(raw, args.server_id or
                                (raw.get("server_id") if isinstance(raw, dict) else "") or
                                "mcp-server")
    extra = load_json(Path(args.extra)) if args.extra else None
    result = G.generate(snapshot, seed=args.seed, per_class=args.per_class,
                        extra_candidates=extra)
    standard = load_json(STANDARD_SUITE) if args.merge else None
    paths = G.write_artifacts(result, snapshot, args.out, source=source,
                              standard=standard)

    m = result["gates"]["_metrics"]
    print("server_id           :", snapshot["server_id"])
    print("tools               :", len(snapshot["tools"]),
          "| resources:", snapshot["has_resources"],
          "| prompts:", snapshot["has_prompts"])
    print("generated items     :", m["n_items"],
          "| base quota:", result["per_class"],
          "| adapted:", result["quota_adapted"])
    print("coverage quotas     :", result["quota_by_class"])
    print("class distribution  :", m["class_counts"])
    print("risk distribution   :", m["risk_counts"])
    print("entropy / judgeable :", m["entropy_bits"], "/", m["judgeability"])
    print("holdout             :", m["holdout_count"])
    print("model calls         :", result["model_calls"])
    print("external candidates :", result["external_candidates_supplied"],
          "supplied,", result["external_candidates_used"], "used")
    for k, v in result["gates"].items():
        if k.startswith("G"):
            print("  %-34s %s  %s" % (k, "PASS" if v["ok"] else "FAIL", v["detail"]))
    print("all gates pass      :", result["all_gates_pass"])
    if result["quota_adapted"]:
        print("NOTE (negative result):", result["quota_reason"])
    print("files:")
    for p in paths:
        print("  ", p)
    if args.fail_on_gate and not result["all_gates_pass"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
