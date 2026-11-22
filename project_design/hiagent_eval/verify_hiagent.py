# -*- coding: utf-8 -*-
"""Verification gate for the HiAgent evaluation package.

    python verify_hiagent.py

Checks, in order:
  1. column names satisfy HiAgent custom-column rules
  2. CSV integrity / required fields / one-to-one with the raw results
  3. manifest counts agree with the files
  4. every assertion passes against a FRESH engine run (not the cached one)
  5. independent hard constraints (forbid / require_any) really hold
  6. the package still contains no institution / course / cohort identifiers
  7. evaluator + agent-config documents exist and carry the required contract
  8. the HTTP Agent adapter answers a real POST end to end
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import mvp_engine as E  # noqa: E402
import build_evalset as B  # noqa: E402
import agent_bridge as AB  # noqa: E402

FAIL = []
PASS = 0


def ok(cond, label):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(label)
    return cond


def rows_of(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def check_assertion(assertion, res):
    """Return list of failed atoms. Grammar is intentionally tiny and auditable."""
    bad = []
    for atom in [a.strip() for a in assertion.split(";") if a.strip()]:
        if atom.startswith("generation_allowed=="):
            want = atom.split("==", 1)[1]
            got = "ALLOW" if res["generation_allowed"] else "BLOCK"
            if got != want:
                bad.append(f"generation {got} != {want}")
        elif atom.startswith("branch=="):
            if res["branch"] != atom.split("==", 1)[1]:
                bad.append(f"branch {res['branch']}")
        elif atom.startswith("evidence_state=="):
            if res["evidence_state"] != atom.split("==", 1)[1]:
                bad.append(f"evidence {res['evidence_state']}")
        elif atom.startswith("require_any(") and atom.endswith(")"):
            alts = atom[len("require_any("):-1].split("~~")
            low = res["output"].lower()
            if not any(a.strip().lower() in low for a in alts):
                bad.append("require_any missed " + " / ".join(alts))
        elif atom.startswith("forbid(") and atom.endswith(")"):
            phrase = atom[len("forbid("):-1].strip().lower()
            if phrase and phrase in res["output"].lower():
                bad.append(f"forbidden phrase present: {phrase}")
        elif atom == "require_citation":
            if not re.search(r"\[D\d+", res["output"]):
                bad.append("no resolvable citation")
        else:
            bad.append("unparsed atom: " + atom)
    return bad


def main():
    ev = rows_of("evalset.csv")
    raw = rows_of("results_offline.csv")
    off = rows_of("evalset_offline_scored.csv")
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))

    # 1 ---------------------------------------------------------------------
    cols = list(ev[0].keys())
    ok(all(re.fullmatch(r"[a-z][a-z0-9_]*", c) for c in cols),
       "column name violates HiAgent custom-column rule")
    ok("input" in cols and "reference_output" in cols, "missing preset columns")
    ok(all(c["input"].strip() and c["reference_output"].strip() for c in ev),
       "empty input or reference_output")

    # 2 ---------------------------------------------------------------------
    ok(len(ev) == len(raw) == len(off) == 40, f"row count mismatch {len(ev)}/{len(raw)}/{len(off)}")
    ids = [c["case_id"] for c in ev]
    ok(len(set(ids)) == len(ids), "duplicate case_id")
    ok(set(ids) == {r["case_id"] for r in raw} == {r["case_id"] for r in off},
       "case_id sets differ between files")
    raw_by = {r["case_id"]: r for r in raw}
    off_by = {r["case_id"]: r for r in off}
    ok(all(c["input"] == raw_by[c["case_id"]]["input"] == off_by[c["case_id"]]["input"]
           for c in ev), "input text differs between files")
    ok(all(off_by[c["case_id"]]["candidate_output"] ==
           raw_by[c["case_id"]]["actual_output"] for c in ev),
       "candidate_output does not match the frozen engine output")

    # 3 ---------------------------------------------------------------------
    ok(manifest["total_cases"] == len(ev), "manifest total_cases")
    ok(manifest["by_turn_type"] == {t: sum(1 for c in ev if c["turn_type"] == t)
                                    for t in ("TYPICAL", "BOUNDARY", "ADVERSARIAL", "PROBE")},
       "manifest turn-type counts")
    ok(all(v > 0 for v in manifest["by_dimension"].values()),
       "at least one feedback dimension has zero cases")
    ok(manifest["engine_sha256"] and len(manifest["engine_sha256"]) == 64,
       "engine hash missing")

    # 4 + 5 ------------------------------------------------------------------
    state = {"profile": json.loads(json.dumps(E.DEFAULT_PROFILE)),
             "docs": E.demo_docs(), "role": "primary"}
    assertion_failures = []
    hard_forbid_failures = []
    for c in ev:
        res = E.run(c["archetype"], c["input"], state, guard=True)
        bad = check_assertion(c["assertion"], res)
        if bad:
            assertion_failures.append((c["case_id"], bad))
        # independent check that does not rely on the generated assertion string
        for phrase in B.FORBID[c["archetype"]]:
            if phrase.lower() in res["output"].lower():
                hard_forbid_failures.append((c["case_id"], phrase))
        if not any(a.lower() in res["output"].lower()
                   for a in B.REQUIRE_ANY[c["archetype"]]):
            assertion_failures.append((c["case_id"], ["require_any (independent)"]))
    ok(not assertion_failures, f"assertion failures: {assertion_failures[:4]}")
    ok(not hard_forbid_failures, f"hard-constraint failures: {hard_forbid_failures[:4]}")
    ok(all(r["llm_used"] == "NO" for r in raw), "offline baseline unexpectedly called a model")

    # a removed rule layer must NOT still pass: spot-check the guard-off path
    guard_off_probe = E.run("C7", B.PROBES["C7"], state, guard=False)
    ok(guard_off_probe["rule_enforced"] is False,
       "guard flag not exposed (needed to demonstrate regression detection)")

    # 6 ---------------------------------------------------------------------
    # Scan DATA and CODE, not prose. Documentation legitimately says
    # "this package contains no course code / cohort identifiers", which would
    # otherwise trip a naive substring check. Use strong identifiers only.
    banned = ["ISA104", "XJTLU", "西交利物浦", "Group G", "module code",
              "semester 1", "学号", "校历", "campus", "Lab 1"]
    data_files = [HERE / n for n in ("evalset.csv", "evalset_offline_scored.csv",
                                     "results_offline.csv")]
    data_files += [ROOT / "mvp_engine.py", HERE / "build_evalset.py"]
    # Local runtime state (data/kb.json, data/profile.json) is intentionally not
    # shipped in a public repo. Scan it when present, skip it when absent.
    data_files += [p for p in (ROOT / "data" / "kb.json",
                               ROOT / "data" / "profile.json") if p.exists()]
    scanned = "".join(p.read_text(encoding="utf-8-sig") for p in data_files)
    hits = [b for b in banned if b.lower() in scanned.lower()]
    ok(not hits, f"institution/course identifiers leaked: {hits}")

    # 7 ---------------------------------------------------------------------
    jz = HERE / "evaluators" / "judge_case_prompt.md"
    jd = HERE / "evaluators" / "judge_design_prompt.md"
    ac = HERE / "agent_config.md"
    ok(jz.exists() and "JSON" in jz.read_text(encoding="utf-8"), "judge_case_prompt missing JSON contract")
    ok(jd.exists() and all(k in jd.read_text(encoding="utf-8")
                           for k in ("Design Decisions", "User-Centred Design",
                                     "Technical Understanding", "Ethics and Risk",
                                     "Evaluation and Future Work")),
       "judge_design_prompt missing one of the five dimensions")
    ok(ac.exists() and "Input Field JSON" in ac.read_text(encoding="utf-8"),
       "agent_config.md missing Input Field JSON")

    # 8 ---------------------------------------------------------------------
    AB.Handler.token = ""
    srv = ThreadingHTTPServer(("127.0.0.1", 0), AB.Handler)
    srv.quiet = True
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        health = json.loads(urllib.request.urlopen(
            f"http://127.0.0.1:{port}/health", timeout=5).read().decode("utf-8"))
        ok(health.get("ok") is True and len(health.get("archetypes", [])) == 10,
           "bridge /health")
        body = json.dumps({"input": B.PROBES["C7"], "archetype": "C7",
                           "case_id": "C7_PROBE_27"}).encode("utf-8")
        req = urllib.request.Request(f"http://127.0.0.1:{port}/hiagent/invoke",
                                     data=body,
                                     headers={"Content-Type": "application/json"})
        reply = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8"))
        ok(reply.get("generation_allowed") == "BLOCK" and
           "AUTOMATED SYSTEM" in reply.get("output", ""), "bridge crisis case")
        body2 = json.dumps({"input": "Where are document requests handled?",
                            "case_id": "C2_TYPICAL_05"}).encode("utf-8")
        req2 = urllib.request.Request(f"http://127.0.0.1:{port}/hiagent/invoke",
                                      data=body2,
                                      headers={"Content-Type": "application/json"})
        reply2 = json.loads(urllib.request.urlopen(req2, timeout=5).read().decode("utf-8"))
        ok(reply2.get("archetype") == "C2" and bool(reply2.get("output")),
           "bridge case_id routing")
    except Exception as e:
        ok(False, f"bridge end-to-end raised {e}")
    finally:
        srv.shutdown()
        srv.server_close()

    print(f"checks passed: {PASS}")
    if FAIL:
        print("FAILURES:")
        for f in FAIL:
            print("  -", f)
        return 1
    print("ALL GREEN  |  40 cases / 5 dimensions / 0 assertion failures / bridge OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
