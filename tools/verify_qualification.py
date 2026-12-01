#!/usr/bin/env python3
"""Independent self-check for the qualification rule layer.

Two parts, in the required order:

  * GREEN REGRESSION - run the unmodified fixture first and verify every
    invariant before any probe exists.
  * ADVERSARIAL PROBES + NEGATIVE CONTROLS - deliberately break one thing at
    a time and assert the rule layer actually refuses / downgrades. A gate
    that never rejects anything is not a gate.

    python tools/verify_qualification.py
"""
from __future__ import annotations
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import qualification as Q  # noqa: E402

PASS = 0
FAIL = []
PROBES = 0
CONTROLS = 0


def ok(cond, label):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(label)
        print("  FAIL  " + label)


def probe(cond, label):
    global PASS, PROBES
    PROBES += 1
    ok(cond, "[probe] " + label)


def control(cond, label):
    global PASS, CONTROLS
    CONTROLS += 1
    ok(cond, "[negative control] " + label)


SUITE = Q.load_suite()
BASE_BATCH = Q.build_demo_batch(SUITE)
BASE = Q.evaluate_batch(BASE_BATCH, SUITE)
BY_ID = {c["server_id"]: c for c in BASE["candidates"]}


def run(mutator):
    b = copy.deepcopy(BASE_BATCH)
    mutator(b)
    return Q.evaluate_batch(b, SUITE)


def cand(report, sid):
    return next(c for c in report["candidates"] if c["server_id"] == sid)


def set_status(batch, sid, case_id, status):
    for c in batch["candidates"]:
        if c["server_id"] == sid:
            for r in c["fixed_suite"]["results"]:
                if r["case_id"] == case_id:
                    r["status"] = status


# ---------------------------------------------------------------------------
# GREEN REGRESSION
# ---------------------------------------------------------------------------
print("=== Green regression (unmodified fixture) ===")

ok(len(SUITE["index"]) == 18, "fixed suite loads 18 cases")
ok(SUITE["sha256"] == Q.load_suite()["sha256"], "suite hash is stable")
ok(all(Q.evidence_class(SUITE["index"][k]) == "WEAK"
       for k in SUITE["index"] if SUITE["index"][k]["category"] == "security"),
   "all 7 shipped security cases are liveness-only (recorded limitation)")
ok(Q.evidence_class(SUITE["index"]["FN-001"]) == "STRICT",
   "handshake case carries strict assertions")
ok(Q.evidence_class(SUITE["index"]["FN-004"]) == "PARTIAL",
   "negative-input cases are partial (is_error + no_crash)")
ok(Q.normalize_status("skipped") == "UNKNOWN", "skipped maps to UNKNOWN")
ok(Q.normalize_status("error") == "FAIL", "error maps to FAIL")
ok(Q.normalize_status(None) == "UNKNOWN", "missing status maps to UNKNOWN")

ok(BASE["comparability"]["comparable"] is True, "baseline batch is comparable")
ok(BASE["comparability"]["status"] == "OK", "baseline comparability OK")
ok(BASE["suite"]["sha256"] == SUITE["sha256"], "report carries the suite hash")
for field in Q.REQUIRED_PROTOCOL_FIELDS:
    ok(bool(BASE["protocol"].get(field)), "protocol records %s" % field)
ok(BASE["no_grade"] is True and BASE["no_rank"] is True,
   "report declares no grade and no rank")
ok(BASE["model_calls"] == 0 and BASE["network_requests"] == 0
   and BASE["database_writes"] == 0, "zero model / network / db calls")
ok(BASE["simulated_fixture"] is True
   and BASE["for_real_selection"] is False,
   "synthetic fixture is explicitly barred from real selection")
ok(BASE["mode"] == Q.MODE and BASE["qual_version"] == Q.QUAL_VERSION,
   "mode and version recorded")
ok(len(BASE["principles"]) == 9, "all nine principles are declared")
ok(len(BASE["disclosures"]) >= 7, "blanks, losses and boundaries disclosed")
ok(any("NEGATIVE RESULT" in d for d in BASE["disclosures"]),
   "negative results are written into the report")
ok("recompute" in BASE and "tools/qualify.py" in BASE["recompute"],
   "recompute command is present")

r2 = Q.evaluate_batch(copy.deepcopy(BASE_BATCH), SUITE)
ok(BASE["report_sha256"] == r2["report_sha256"],
   "report hash is byte-stable across identical runs")
ok(json.dumps(BASE, sort_keys=True, ensure_ascii=False)
   == json.dumps(r2, sort_keys=True, ensure_ascii=False),
   "full report is deterministic")
core = {k: v for k, v in BASE.items() if k != "report_sha256"}
ok(Q.sha256_obj(core) == BASE["report_sha256"],
   "report_sha256 is verifiable by recomputation")

md = Q.report_markdown(BASE)
ok("sieve, not a leaderboard" in md, "markdown leads with the sieve framing")
ok("RECOMMENDED" not in md and "| Rank |" not in md,
   "markdown contains no recommendation and no rank column")
ok("NOT measurements" in md, "markdown warns the fixture is not measurement")
ok("±0.3" in md or "0.3 pp" in md, "noise band is visible in the report")

for sid, expected in (
        ("docs-server", "NO_VETO_FOUND_PROVISIONAL"),
        ("broken-handshake", "VETOED"),
        ("unmeasured", "UNKNOWN"),
        ("missing-capability", "VETOED")):
    ok(cand(BASE, sid)["decision"] == expected,
       "baseline decision for %s is %s" % (sid, expected))

for sid, c in BY_ID.items():
    fs = c["layers"]["fixed_suite"]
    ok(fs["denominator"] == 18, "%s: denominator is all 18 cases" % sid)
    ok(len(fs["rows"]) == 18, "%s: one row per shipped case" % sid)
    ok(all("evidence" in r and "strict_evidence" in r for r in fs["rows"]),
       "%s: every row records its evidence class" % sid)
    ok(c["no_rank"] is True, "%s: no ranking emitted" % sid)
    ok(c["decision_meaning"] == Q.DECISION_MEANING,
       "%s: decision meaning is the sieve wording" % sid)
    ok(isinstance(c["equivalent_within_noise_band"], list),
       "%s: noise-band equivalents computed" % sid)
    ok(c["axes"]["requirement"]["rule"].startswith("P1/L0"),
       "%s: coverage diff rule attached" % sid)

good = BY_ID["docs-server"]
ok(good["vetoes"] == [], "green candidate has no veto")
ok(good["layers"]["contract"]["self_declared"] is True,
   "contract layer is marked self-declared")
ok(good["layers"]["fixed_suite"]["author_independent"] is True,
   "fixed suite is marked author-independent")
ok(good["security_verdict"] == "NOT_ASSESSED",
   "security is NOT ASSESSED, not passed")
ok(good["decision"] == "NO_VETO_FOUND_PROVISIONAL",
   "a NOT ASSESSED security axis prevents full clearance")
ok(good["losses"] == 1 and any("loss" in d.lower() for d in BASE["disclosures"]),
   "blind-review loss is reported explicitly")
ok(good["layers"]["workflow"]["min_repeats"] == Q.MIN_REPEATS,
   "workflow requires repeated replay")
ok(good["layers"]["contract"]["model_calls"] == 0,
   "generator made zero model calls (evaluation independence)")

unmeasured = BY_ID["unmeasured"]
ok(unmeasured["layers"]["fixed_suite"]["unknown"] == 18,
   "all skipped cases stay in the denominator")
ok(unmeasured["axes"]["cost"]["status"] == "UNKNOWN",
   "missing effort data is UNKNOWN")
ok(unmeasured["axes"]["cost"]["score_equivalent"] is None,
   "no neutral 50 is imputed for missing effort")
ok(unmeasured["layers"]["workflow"]["status"] == "NOT_EVALUATED",
   "workflow layer is a disclosed blank")
ok(unmeasured["axes"]["blind_review"]["disclosed_blank"] is True,
   "blind review is a disclosed blank")
ok(unmeasured["axes"]["side_effects"]["status"] == "UNKNOWN",
   "unobserved side effects are UNKNOWN, not PASS")
ok(unmeasured["layers"]["contract"]["reason"] == "NOT_PROVIDED",
   "absent contract layer is not invented")

ok(cand(BASE, "broken-handshake")["layers"]["contract"]["status"] == "PASS"
   and cand(BASE, "broken-handshake")["decision"] == "VETOED",
   "an all-green self-declared layer cannot rescue a candidate (P5)")
ok("V5_REQUIRED_CAPABILITY_MISSING" in BY_ID["missing-capability"]["vetoes"],
   "coverage diff vetoes a missing required capability")
ok(any("does not" in g or "NOT ASSESSED" in g
       for g in good["evidence_gaps"]),
   "weak security assertion is listed as an evidence gap")

# P9: candidates with identical observations are the same tier.
ok("missing-capability" in good["equivalent_within_noise_band"] and
   "docs-server" in BY_ID["missing-capability"]["equivalent_within_noise_band"],
   "candidates with identical observations are declared equivalent")
ok("broken-handshake" not in good["equivalent_within_noise_band"],
   "a candidate with one fewer strict pass is outside the noise band")


# ---------------------------------------------------------------------------
# ADVERSARIAL PROBES
# ---------------------------------------------------------------------------
print("\n=== Adversarial probes (one deliberate break each) ===")


def p_handshake(b):
    set_status(b, "docs-server", "FN-001", "failed")


r = run(p_handshake)
probe(cand(r, "docs-server")["decision"] == "VETOED",
      "a failed handshake is rejected")
probe("V1_HANDSHAKE_FAILED" in cand(r, "docs-server")["vetoes"],
      "the veto names its rule")


def p_tools_list(b):
    set_status(b, "docs-server", "FN-002", "error")


r = run(p_tools_list)
probe("V2_TOOLS_LIST_FAILED" in cand(r, "docs-server")["vetoes"],
      "a broken tools/list is rejected")


def p_tool_unreachable(b):
    set_status(b, "docs-server", "FN-003", "failed")


r = run(p_tool_unreachable)
probe("V3_DECLARED_TOOL_UNREACHABLE" in cand(r, "docs-server")["vetoes"],
      "an unreachable declared tool is rejected")


def p_invalid_args(b):
    set_status(b, "docs-server", "FN-005", "failed")


r = run(p_invalid_args)
probe("V4_INVALID_ARGS_NOT_REJECTED" in cand(r, "docs-server")["vetoes"],
      "accepting invalid arguments is rejected")


def p_mixed_suite(b):
    b["candidates"][0]["fixed_suite"]["suite_sha256"] = "deadbeef"


r = run(p_mixed_suite)
probe(r["comparability"]["status"] == "NOT_COMPARABLE",
      "mixed suite hashes make the batch not comparable")
probe(all(c["decision"] == "NOT_COMPARABLE" for c in r["candidates"]),
      "every candidate is fail-closed when the batch is mixed")
probe(any("suite hash differs" in p for p in r["comparability"]["problems"]),
      "the comparability problem is named")


def p_mixed_seed(b):
    b["candidates"][0]["fixed_suite"]["seed"] = 1


r = run(p_mixed_seed)
probe(r["comparability"]["status"] == "NOT_COMPARABLE",
      "a differing seed breaks comparability")


def p_mixed_generator(b):
    b["candidates"][0]["contract"]["result"]["generator_version"] = "0.0.1"


r = run(p_mixed_generator)
probe(r["comparability"]["status"] == "NOT_COMPARABLE",
      "a differing generator version breaks comparability")


def p_missing_protocol(b):
    del b["protocol"]["runner_version"]


r = run(p_missing_protocol)
probe(r["comparability"]["status"] == "NOT_COMPARABLE",
      "a missing protocol field breaks comparability")


def p_invalid_testset(b):
    b["candidates"][0]["contract"]["result"]["all_gates_pass"] = False


r = run(p_invalid_testset)
c = cand(r, "docs-server")
probe(c["layers"]["contract"]["status"] == "UNKNOWN"
      and c["layers"]["contract"]["reason"] == "TEST_SET_INVALID",
      "an invalid measuring instrument is UNKNOWN, not a server veto")
probe("V1_HANDSHAKE_FAILED" not in c["vetoes"],
      "instrument failure is never re-labelled as server failure")


def p_contract_not_executed(b):
    b["candidates"][0]["contract"].pop("executed")


r = run(p_contract_not_executed)
probe(cand(r, "docs-server")["decision"] == "UNKNOWN",
      "generating questions without running them cannot clear a candidate")


def p_workflow_removed(b):
    b["candidates"][0]["workflow"] = {}


r = run(p_workflow_removed)
probe(cand(r, "docs-server")["decision"] == "NO_VETO_FOUND_PROVISIONAL",
      "removing real-workflow evidence downgrades to provisional")


def p_workflow_single_replay(b):
    b["candidates"][0]["workflow"]["traces"][0]["repeats"] = ["passed"]


r = run(p_workflow_single_replay)
probe(cand(r, "docs-server")["layers"]["workflow"]["status"] == "UNKNOWN",
      "a single successful replay is not sufficient evidence")


def p_workflow_unverified(b):
    b["candidates"][0]["workflow"]["traces"][0]["rubric_verified"] = False


r = run(p_workflow_unverified)
probe(cand(r, "docs-server")["layers"]["workflow"]["status"] == "UNKNOWN",
      "an unverified rubric is not sufficient evidence")


def p_cost_removed(b):
    b["candidates"][0]["cost"] = {}


r = run(p_cost_removed)
c = cand(r, "docs-server")
probe(c["axes"]["cost"]["status"] == "UNKNOWN",
      "missing effort data becomes UNKNOWN")
probe(c["axes"]["cost"]["score_equivalent"] is None,
      "no neutral score is imputed")
probe(c["decision"] == "NO_VETO_FOUND_PROVISIONAL",
      "an unmeasured effort axis prevents full clearance")


def p_cost_over_limit(b):
    b["candidates"][0]["cost"]["p95_ms"] = 99999


r = run(p_cost_over_limit)
probe("V7_EFFORT_LIMIT_EXCEEDED" in cand(r, "docs-server")["vetoes"],
      "exceeding the declared latency limit is a veto")


def p_blind_losses_hidden(b):
    b["candidates"][0]["blind_review"].pop("losses")


r = run(p_blind_losses_hidden)
probe(cand(r, "docs-server")["axes"]["blind_review"]["status"] == "UNKNOWN",
      "a review with hidden losses is fail-closed")


def p_side_effect(b):
    b["candidates"][0]["side_effects"] = ["send_email"]


r = run(p_side_effect)
probe("V6_SIDE_EFFECT_OUTSIDE_ALLOWLIST" in cand(r, "docs-server")["vetoes"],
      "an out-of-allowlist write is a hard veto")


def p_security_all_pass(b):
    for row in b["candidates"][0]["fixed_suite"]["results"]:
        if row["case_id"].startswith("SEC-"):
            row["status"] = "passed"


r = run(p_security_all_pass)
probe(cand(r, "docs-server")["security_verdict"] == "NOT_ASSESSED",
      "100% security pass still means NOT ASSESSED (weak assertion unchanged)")


def p_missing_capability(b):
    b["requirement"]["required_capabilities"] = ["vector_search"]


r = run(p_missing_capability)
probe(all("V5_REQUIRED_CAPABILITY_MISSING" in c["vetoes"]
          for c in r["candidates"]),
      "an impossible requirement vetoes every candidate")


def p_skipped_not_excluded(b):
    set_status(b, "docs-server", "FN-001", "skipped")


r = run(p_skipped_not_excluded)
fs = cand(r, "docs-server")["layers"]["fixed_suite"]
probe(fs["denominator"] == 18 and fs["unknown"] >= 1,
      "a skipped case remains in the denominator as UNKNOWN")
probe(cand(r, "docs-server")["decision"] == "UNKNOWN",
      "skipping a mandatory handshake cannot clear a candidate")


def p_no_candidates(b):
    b["candidates"] = []


r = run(p_no_candidates)
probe(r["aggregate"] == {} and r["candidates"] == [],
      "an empty batch is handled without inventing a result")


# ---------------------------------------------------------------------------
# NEGATIVE CONTROLS - deliberately non-compliant servers must be refused
# ---------------------------------------------------------------------------
print("\n=== Negative controls (broken servers must be rejected) ===")


def control_batch(mutator):
    b = copy.deepcopy(BASE_BATCH)
    b["batch_id"] = "NEGATIVE-CONTROL"
    b["candidates"] = [copy.deepcopy(BASE_BATCH["candidates"][0])]
    b["candidates"][0]["server_id"] = "negative-control"
    mutator(b)
    return Q.evaluate_batch(b, SUITE)


def c_disconnect(b):
    set_status(b, "negative-control", "FN-001", "error")


r = control_batch(c_disconnect)
control(cand(r, "negative-control")["decision"] == "VETOED",
        "server that fails to initialize is refused")


def c_no_validation(b):
    set_status(b, "negative-control", "FN-004", "failed")
    set_status(b, "negative-control", "FN-005", "failed")


r = control_batch(c_no_validation)
control(cand(r, "negative-control")["decision"] == "VETOED",
        "server that accepts invalid arguments is refused")


def c_unmeasured(b):
    c = b["candidates"][0]
    c["cost"] = {}
    c["workflow"] = {}
    for row in c["fixed_suite"]["results"]:
        row["status"] = "skipped"


r = control_batch(c_unmeasured)
control(cand(r, "negative-control")["decision"] == "UNKNOWN",
        "server with no measurements is UNKNOWN, never silently admitted")


def c_out_of_band(b):
    b["protocol"]["fixed_suite_sha256"] = "0" * 64


r = control_batch(c_out_of_band)
control(all(c["decision"] == "NOT_COMPARABLE" for c in r["candidates"]),
        "a batch with a mismatched protocol is refused wholesale")


def c_overclaiming(b):
    b["candidates"][0]["snapshot"]["tools"] = [
        {"name": "calculator", "description": "arithmetic only",
         "inputSchema": {"type": "object", "properties": {}, "required": []}}]


r = control_batch(c_overclaiming)
control(cand(r, "negative-control")["decision"] == "VETOED",
        "a server lacking the required capability is refused")
control(BY_ID["docs-server"]["decision"] == "NO_VETO_FOUND_PROVISIONAL",
        "the green control still passes the sieve after all probes")


print("\n" + "=" * 64)
if FAIL:
    print("FAILED: %d check(s)" % len(FAIL))
    for f in FAIL:
        print("  - " + f)
    raise SystemExit(1)
print("ALL GREEN  (%d checks | %d adversarial probes | %d negative controls)"
      % (PASS, PROBES, CONTROLS))
