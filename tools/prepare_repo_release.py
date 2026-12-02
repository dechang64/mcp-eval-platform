#!/usr/bin/env python3
"""Prepare one goal-derived release check for every applicable repository.

    python tools/prepare_repo_release.py --source-list sources.json \
        --out-root packages/ --summary summary.json
    python tools/prepare_repo_release.py --source-list sources.json --apply

`--apply` copies four files into each applicable repository:
    RELEASE_CHECK.json
    test_cases/release/<project_id>.items.json
    release_check.py            (self-contained verifier)
    RELEASE_GATE.md             (human-readable boundaries)

Repositories judged NOT applicable are left untouched.  No model calls, no
network requests, no database writes, no wall-clock value.
"""
from __future__ import annotations
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import repo_release as R  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERIFY_TEMPLATE = os.path.join(ROOT, "release_gate", "verify_template.py")
RELEASE_FILES = ("RELEASE_CHECK.json", "RELEASE_GATE.md", "release_check.py")


def _write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def prepare_one(entry: dict, out_root: str, apply: bool) -> dict:
    repo = entry["repo"]
    root = entry["path"]
    if not os.path.isdir(root):
        return {"repo": repo, "status": "MISSING_LOCAL_COPY", "path": root}
    profile = R.profile_repo(root, repo, entry.get("remote", ""))
    applicable = R.classify(profile)
    rec = {"repo": repo, "remote": entry.get("remote", ""),
           "kind": entry.get("kind", "public"), "path": root,
           "applicable": applicable["applicable"],
           "project_type": applicable["project_type"],
           "reason": applicable["reason"],
           "head": profile["head"], "branch": profile["branch"],
           "n_tracked_files": profile["n_tracked_files"],
           "goal_source": profile["goal"]["path"],
           "n_capabilities": len(profile["capabilities"]),
           "n_as_built": len(profile["as_built"])}
    if not applicable["applicable"]:
        rec["status"] = "NOT_APPLICABLE"
        return rec

    testset = R.build_testset(profile, applicable)
    manifest = R.build_manifest(profile, applicable, testset)
    readme = R.build_readme(profile, applicable, manifest)
    files = {
        "RELEASE_CHECK.json": _json(manifest),
        "test_cases/release/%s.items.json" % repo: _json(testset),
        "RELEASE_GATE.md": readme,
        "release_check.py": open(VERIFY_TEMPLATE, "r", encoding="utf-8").read(),
    }
    pkg = os.path.join(out_root, repo)
    for rel, text in files.items():
        _write(os.path.join(pkg, rel), text)
    if apply:
        for rel, text in files.items():
            _write(os.path.join(root, rel), text)
    rec.update({
        "status": "PREPARED" if not apply else "PREPARED_AND_APPLIED",
        "n_items": len(testset["items"]),
        "item_classes": testset["item_classes"],
        "risks": testset["risks"],
        "testset_sha256": manifest["testset"]["sha256"],
        "goal_sha256": profile["goal"]["source_sha256"],
        "holdout": testset["holdout_count"],
        "gates_all_green": all(g["ok"] for g in testset["gates"]),
        "files": sorted(files),
    })
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-list", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    with open(a.source_list, "r", encoding="utf-8-sig") as f:
        entries = json.load(f)
    with open(VERIFY_TEMPLATE, "r", encoding="utf-8") as f:
        template = f.read()

    recs = []
    for e in sorted(entries, key=lambda x: x["repo"]):
        rec = prepare_one(e, a.out_root, a.apply)
        recs.append(rec)
        print("%-42s %-24s items=%-4s %s" %
              (rec["repo"], rec["status"], rec.get("n_items", "-"),
               rec.get("reason", "")[:70]))

    applicable = [r for r in recs if r.get("applicable")]
    hashes = [r["testset_sha256"] for r in applicable]
    summary = {
        "generator_version": R.RR_VERSION,
        "principles_sha256": R.PRINCIPLES_SHA256,
        "testset_law": R.TESTSET_LAW,
        "seed": R.SEED,
        "frozen_on": R.FROZEN_ON,
        "apply": a.apply,
        "n_repositories_scanned": len(recs),
        "n_applicable": len(applicable),
        "n_not_applicable": len(recs) - len(applicable),
        "unique_testset_hashes": len(set(hashes)),
        "hash_collision": len(set(hashes)) != len(hashes),
        "all_gates_green": all(r.get("gates_all_green") for r in applicable),
        "repositories": recs,
        "model_calls": 0, "network_requests": 0, "database_writes": 0,
        "cross_project_common_suite": False,
        "cross_project_comparison": "NOT_APPLICABLE",
    }
    _write(a.summary, _json(summary))
    print("\nscanned=%d applicable=%d not_applicable=%d unique_hashes=%d/%d "
          "gates_green=%s" % (summary["n_repositories_scanned"],
                              summary["n_applicable"],
                              summary["n_not_applicable"],
                              summary["unique_testset_hashes"], len(hashes),
                              summary["all_gates_green"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
