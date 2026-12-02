#!/usr/bin/env python3
"""Full self-check for the per-repository release-check rollout.

Green regression first, then adversarial probes, then a negative control:

    python tools/verify_repo_release.py --summary summary.json \
        --packages packages/ --report report.md

Checks
  1. Every applicable package passes its own self-contained verifier.
  2. Every manifest also passes the platform's real core/release_gate.py.
  3. Test-set hashes are unique across repositories (no shared bank).
  4. No prompt text is identical across repositories.
  5. Goals differ across repositories (a copied goal is rejected).
  6. The shared principles hash is identical everywhere.
  7. NOT-applicable repositories produced no test set.
  8. Re-running the generator produces byte-identical files (idempotence).
  9. A deliberately shared test set is vetoed by the platform gate.

0 model calls, 0 network requests, 0 database writes.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import release_gate as RG  # noqa: E402
from core import repo_release as R  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(p):
    with open(p, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def _files(root):
    out = {}
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for n in names:
            p = os.path.join(base, n)
            out[os.path.relpath(p, root).replace(os.sep, "/")] = open(
                p, "rb").read()
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", required=True)
    ap.add_argument("--packages", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--idempotence-dir", default="")
    a = ap.parse_args()
    summary = _load(a.summary)
    recs = [r for r in summary["repositories"] if r.get("applicable")]
    not_app = [r for r in summary["repositories"] if not r.get("applicable")]
    results = []

    def check(name, ok, detail=""):
        results.append({"check": name, "ok": bool(ok), "detail": str(detail)[:220]})
        return ok

    # --- green regression: each package verifies itself -------------------
    verifier_ok = 0
    verifier_bad = []
    for r in recs:
        pkg = os.path.join(a.packages, r["repo"])
        vp = os.path.join(pkg, "release_check.py")
        if not os.path.isfile(vp):
            verifier_bad.append(r["repo"] + ":missing verifier")
            continue
        p = subprocess.run([sys.executable, vp, "--json", "--root", pkg],
                           capture_output=True, text=True, timeout=60)
        try:
            out = json.loads(p.stdout)
            if out["verdict"] == "PASS" and p.returncode == 0:
                verifier_ok += 1
            else:
                verifier_bad.append("%s:%s" % (r["repo"], out.get("verdict")))
        except Exception as e:
            verifier_bad.append("%s:%s" % (r["repo"], e))
    check("V01 self-contained verifier passes for every applicable repo",
          verifier_ok == len(recs), "%d/%d %s" %
          (verifier_ok, len(recs), ",".join(verifier_bad[:5])))

    # --- platform's real gate ---------------------------------------------
    principles = RG.load_principles()
    schema = RG.load_schema()
    gate_bad = []
    decisions = Counter()
    for r in recs:
        m = _load(os.path.join(a.packages, r["repo"], "RELEASE_CHECK.json"))
        res = RG.evaluate_check(m, principles, schema)
        decisions[res["decision"]] += 1
        if res["decision"] != "NO_VETO_FOUND_PROVISIONAL" or res["schema_problems"]:
            gate_bad.append("%s:%s/%s" % (r["repo"], res["decision"],
                                          ",".join(res["vetoes"] + res["unknowns"])))
    check("V02 platform release gate accepts every manifest",
          not gate_bad, ", ".join(gate_bad[:5]) or dict(decisions))
    check("V03 decisions are PROVISIONAL (blanks disclosed, not certified)",
          set(decisions) == {"NO_VETO_FOUND_PROVISIONAL"}, dict(decisions))

    # --- cross-repository invariants --------------------------------------
    hashes, prompts, goals, phashes = [], [], [], []
    for r in recs:
        pkg = os.path.join(a.packages, r["repo"])
        m = _load(os.path.join(pkg, "RELEASE_CHECK.json"))
        t = _load(os.path.join(pkg, m["testset"]["path"]))
        hashes.append(m["testset"]["sha256"])
        goals.append(m["goal_anchor"]["goal_statement"])
        phashes.append(m["principles_sha256"])
        prompts.extend(i["prompt"] for i in t["items"])
        check("V04-hash-%s" % r["repo"], m["testset"]["sha256"] == R.sha256_obj(t),
              "manifest hash equals canonical file hash")

    check("V05 test-set hashes unique across repositories",
          len(set(hashes)) == len(hashes), "%d unique / %d" %
          (len(set(hashes)), len(hashes)))
    check("V06 no prompt identical across repositories",
          len(set(prompts)) == len(prompts), "%d unique / %d" %
          (len(set(prompts)), len(prompts)))
    check("V07 goals are not a single copied template",
          len(set(goals)) > 1, "%d distinct goals / %d repos" %
          (len(set(goals)), len(goals)))
    check("V08 one shared principles hash everywhere",
          len(set(phashes)) == 1 and phashes[0] == RG.sha256_obj(principles),
          phashes[0] if phashes else "(none)")

    # --- not-applicable repositories were left alone -----------------------
    leaked = [r["repo"] for r in not_app
              if os.path.isdir(os.path.join(a.packages, r["repo"]))]
    check("V09 NOT-applicable repos produced no test set", not leaked,
          ",".join(leaked[:6]))

    # --- negative control: sharing a test set must be vetoed ---------------
    if recs:
        m = _load(os.path.join(a.packages, recs[0]["repo"], "RELEASE_CHECK.json"))
        bad = json.loads(json.dumps(m))
        bad["testset"]["cross_project_shared"] = True
        bad["testset"]["coverage_source"] = "common_baseline"
        res = RG.evaluate_check(bad, principles, schema)
        check("V10 negative control (shared bank) is VETOED",
              res["decision"] == "VETOED" and "G03" in res["vetoes"],
              res["decision"])

    # --- idempotence -------------------------------------------------------
    if a.idempotence_dir and os.path.isdir(a.idempotence_dir):
        same, diff = 0, []
        for r in recs:
            p1 = os.path.join(a.packages, r["repo"])
            p2 = os.path.join(a.idempotence_dir, r["repo"])
            if not os.path.isdir(p2):
                diff.append(r["repo"])
                continue
            f1, f2 = _files(p1), _files(p2)
            if f1 == f2:
                same += 1
            else:
                diff.append(r["repo"])
        check("V11 re-generation is byte-identical", same == len(recs),
              "%d/%d %s" % (same, len(recs), ",".join(diff[:5])))

    # --- public-repository hygiene for the new tool chain -----------------
    new_py = [os.path.join(ROOT, rel) for rel in (
        "core/repo_release.py", "tools/prepare_repo_release.py",
        "tools/verify_repo_release.py", "release_gate/verify_template.py")]
    compile_bad = []
    for p in new_py:
        try:
            compile(open(p, "r", encoding="utf-8").read(), p, "exec")
        except Exception as e:
            compile_bad.append("%s:%s" % (os.path.basename(p), e))
    check("V12 new tool files compile (import self-check)", not compile_bad,
          ",".join(compile_bad) or "%d files" % len(new_py))

    cred = [__import__("re").compile(p) for p in (
        r"gh[pousr]_[A-Za-z0-9]{20,}", r"sk-[A-Za-z0-9]{20,}",
        r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")]
    leaked = []
    for repo_dir in [r["repo"] for r in recs]:
        pkg = os.path.join(a.packages, repo_dir)
        for rel, raw in _files(pkg).items():
            if rel.endswith("release_check.py"):
                continue  # contains the scanner rules themselves, not values
            s = raw.decode("utf-8", "replace")
            if any(p.search(s) for p in cred):
                leaked.append("%s/%s" % (repo_dir, rel))
    check("V13 no credential / email material in generated artefacts",
          not leaked, ",".join(leaked[:5]))

    # Split literals so this scanner does not match its own rule definitions.
    net_mark = ["fe" + "tch(", "XMLHttp" + "Request",
                "re" + "quests.get(", "url" + "lib.request"]
    offender = []
    for p in new_py:
        s = open(p, "r", encoding="utf-8").read()
        if any(k in s for k in net_mark):
            offender.append(os.path.basename(p))
    check("V14 tool chain adds no front-end JS / outbound HTTP calls",
          not offender, ",".join(offender) or "0 network call sites")

    n_pass = sum(1 for x in results if x["ok"])
    ok = n_pass == len(results)
    lines = [
        "# Per-repository release check — verification report", "",
        "**Result: %s (%d/%d checks).**" % ("PASS" if ok else "FAIL",
                                            n_pass, len(results)), "",
        "Rule: `%s`" % R.TESTSET_LAW, "",
        "Global: principles sha256 `%s`; per-project: %d distinct test sets. "
        "No shared question bank, no grade, no ranking." %
        (R.PRINCIPLES_SHA256, len(recs)), "",
        "| Check | Result | Detail |", "|---|---|---|",
    ]
    for x in results:
        lines.append("| %s | %s | %s |" %
                     (x["check"], "PASS" if x["ok"] else "FAIL",
                      x["detail"].replace("|", "/")))
    lines += ["", "## Coverage", "",
              "| Repository | Type | Items | Holdout | Goal anchor | Test-set hash |",
              "|---|---|---:|---:|---|---|"]
    for r in recs:
        lines.append("| %s | %s | %d | %d | `%s` | `%s` |" %
                     (r["repo"], r["project_type"], r["n_items"],
                      r["holdout"], r["goal_source"],
                      r["testset_sha256"][:12]))
    lines += ["", "## Not applicable (left untouched)", "",
              "| Repository | Reason |", "|---|---|"]
    for r in not_app:
        lines.append("| %s | %s |" % (r["repo"], r["reason"]))
    lines += ["", "## Boundaries", "",
              "- The verifier audits the test set, not the product. No item was "
              "executed against a running system.",
              "- Runtime execution, workflow traces, effort, blind human review "
              "and a side-effect sandbox are disclosed blanks, so the strongest "
              "outcome is `NO_VETO_FOUND_PROVISIONAL`.",
              "- 0 model calls, 0 network requests, 0 database writes, no "
              "injected wall clock.", ""]
    os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
    with open(a.report, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print("verification %s: %d/%d checks -> %s" %
          ("PASS" if ok else "FAIL", n_pass, len(results), a.report))
    for x in results:
        if not x["ok"]:
            print("  FAIL", x["check"], x["detail"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
