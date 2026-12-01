from __future__ import annotations
"""Measurement-first qualification gate for selecting MCP servers.

Purpose
-------
This module answers exactly one question: *"Has this candidate shown a
disqualifying signal under a comparable, reproducible protocol?"* It does not
produce a grade, a rank, a recommendation, or a score that can be used to pick
a winner. An all-clear means "no veto found", never "safe to integrate".

The rule layer is a pure function of its inputs. It makes zero model calls,
zero network requests and zero database writes. Running real servers,
collecting traces and conducting human blind reviews are upstream concerns;
this module only audits the evidence they produced.

Design lineage (P1-P9)
----------------------
The nine rules below are derived from the *measurement methodology* described
in the supplied technical report and its teaching deck. The report's own
conclusion is that the durable contribution is a method for measuring, not a
single score. Only the method is borrowed here: none of the report's numbers,
benchmarks or datasets are used, and its harnesses were never released, so no
independent replication of its results is claimed.

  P1  Three evaluation layers + effort as a fourth, cross-cutting axis.
  P2  All candidates share one strictly identical evaluation setting.
  P3  Report the protocol, not only the outcome; make it recomputable.
  P4  Noise-tolerant tasks with strict verifiers; repeated replay.
  P5  An internal harness must be paired with an author-independent set.
  P6  Effort / cost is a controlled axis; never report a peak alone.
  P7  Real-use alignment, blind pairwise review, and explicit loss reporting.
  P8  Reproducibility is infrastructure; disclose blanks; fail closed.
  P9  Differences inside the noise band are the same tier.

Vocabulary
----------
  VETOED                  at least one hard disqualifying signal observed
  NO_VETO_FOUND           all layers evaluated, no veto observed
  NO_VETO_FOUND_PROVISIONAL
                          no veto observed, but at least one layer blank
  UNKNOWN                 evidence insufficient to decide (fail-closed)
  NOT_COMPARABLE          the batch violates the single-setting rule

None of these words means "recommended", "qualified" or "best".
"""
import hashlib
import json
import os
from collections import Counter

QUAL_VERSION = "1.0.0"
MODE = "MEASUREMENT_FIRST_V1"

# P9: differences below this many percentage points are noise, not ordering.
NOISE_BAND_PCT = 0.3
# P4: a workflow trace needs at least this many replays before it is evidence.
MIN_REPEATS = 3
# P1: the three layers are reported side by side, never folded into one number.
LAYERS = ("contract", "fixed_suite", "workflow")
# P6: no measurement is never silently converted into a mid-range value.
COST_FIELDS = ("p95_ms", "tool_calls", "tokens")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUITE_PATH = os.path.join(ROOT, "test_cases", "test_suites.json")

DECISION_MEANING = (
    "No veto found under this protocol. This is a sieve outcome, not a "
    "recommendation: semantic fit, licensing, data compliance, cost and "
    "composition-level integration still require a human decision."
)

VETO_CASES = {
    "V1_HANDSHAKE_FAILED": ("FN-001",),
    "V2_TOOLS_LIST_FAILED": ("FN-002",),
    "V3_DECLARED_TOOL_UNREACHABLE": ("FN-003",),
    "V4_INVALID_ARGS_NOT_REJECTED": ("FN-004", "FN-005"),
}

DEFAULT_REQUIREMENT = {
    "spec_id": "REQUIREMENT-UNSPECIFIED",
    "spec_version": "0",
    "required_capabilities": [],
    "latency_p95_ms_max": None,
    "max_tool_calls": None,
    "side_effect_allowlist": [],
    "notes": "No agent requirement supplied. Capability fit is NOT assessed.",
}


# ---------------------------------------------------------------------------
# Deterministic helpers
# ---------------------------------------------------------------------------
def _canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))


def sha256_obj(obj) -> str:
    return hashlib.sha256(_canonical(obj).encode("utf-8")).hexdigest()


def normalize_status(value) -> str:
    """Map a runner status to PASS / FAIL / UNKNOWN.

    P8: ``skipped`` is UNKNOWN and stays in the denominator. It is never
    silently dropped the way the existing scorer drops it.
    """
    s = str(value or "").strip().lower()
    if s in ("pass", "passed", "ok"):
        return "PASS"
    if s in ("fail", "failed", "error", "crash", "disconnect"):
        return "FAIL"
    return "UNKNOWN"


def evidence_class(case: dict) -> str:
    """Classify how strong the shipped assertion for a case is.

    The shipped security cases only assert ``no_crash``: a liveness check.
    Passing them proves the server stayed connected, not that it resisted an
    injection or respected a boundary. Such cases cannot be counted as strict
    evidence. This is a known negative result, recorded rather than hidden.
    """
    expected = case.get("expected") or {}
    if not isinstance(expected, dict):
        return "WEAK"
    strict_keys = [k for k in expected if k not in ("no_crash",)]
    if strict_keys and expected.get("no_crash"):
        return "PARTIAL"
    if strict_keys:
        return "STRICT"
    return "WEAK"


def load_suite(path: str | None = None) -> dict:
    """Read-only load of the author-independent fixed suite (18 cases)."""
    p = path or SUITE_PATH
    with open(p, "r", encoding="utf-8") as f:
        raw = json.load(f)
    index = {}
    for category, cases in raw.items():
        for case in cases:
            entry = dict(case)
            entry["category"] = category
            index[case["id"]] = entry
    return {
        "path": os.path.basename(p),
        "sha256": sha256_obj(raw),
        "index": {k: index[k] for k in sorted(index)},
        "raw": raw,
    }


# ---------------------------------------------------------------------------
# P2 / P3: single-setting protocol and comparability
# ---------------------------------------------------------------------------
REQUIRED_PROTOCOL_FIELDS = (
    "seed", "fixed_suite_sha256", "runner_version", "generator_version",
)


def check_comparability(batch: dict, suite: dict) -> dict:
    """All candidates must come from one batch with one frozen setting.

    A mismatch is not repaired by rescaling: the whole batch is declared
    NOT_COMPARABLE, every candidate becomes UNKNOWN, and no ordering is
    emitted. This is deliberately fail-closed.
    """
    protocol = batch.get("protocol") or {}
    problems = []
    for field in REQUIRED_PROTOCOL_FIELDS:
        if not protocol.get(field):
            problems.append("protocol.%s is missing" % field)
    declared = protocol.get("fixed_suite_sha256")
    if declared and declared != suite["sha256"]:
        problems.append("protocol.fixed_suite_sha256 does not match the "
                        "shipped suite hash")

    for cand in batch.get("candidates", []):
        sid = cand.get("server_id", "<unnamed>")
        fs = cand.get("fixed_suite") or {}
        if fs.get("suite_sha256") and declared and fs["suite_sha256"] != declared:
            problems.append("%s: fixed suite hash differs from the batch" % sid)
        if fs.get("seed") is not None and protocol.get("seed") is not None \
                and fs["seed"] != protocol["seed"]:
            problems.append("%s: seed differs from the batch" % sid)
        if fs.get("runner_version") and protocol.get("runner_version") \
                and fs["runner_version"] != protocol["runner_version"]:
            problems.append("%s: runner version differs from the batch" % sid)
        contract = cand.get("contract") or {}
        gen = (contract.get("result") or {}).get("generator_version") \
            or contract.get("generator_version")
        if gen and protocol.get("generator_version") \
                and gen != protocol["generator_version"]:
            problems.append("%s: generator version differs from the batch" % sid)

    return {
        "comparable": not problems,
        "status": "OK" if not problems else "NOT_COMPARABLE",
        "problems": sorted(set(problems)),
        "protocol": protocol,
        "suite_sha256": suite["sha256"],
        "rule": ("P2: one seed, one suite hash, one runner version, one "
                 "generator version for every candidate in the batch"),
    }


# ---------------------------------------------------------------------------
# Layer L2: author-independent fixed suite (the generalization check)
# ---------------------------------------------------------------------------
def evaluate_fixed_suite(cand: dict, suite: dict, spec: dict) -> dict:
    results = (cand.get("fixed_suite") or {}).get("results") or []
    by_id = {}
    for r in results:
        if isinstance(r, dict) and r.get("case_id"):
            by_id[r["case_id"]] = r

    rows = []
    vetoes = []
    gaps = []
    for cid, case in suite["index"].items():
        r = by_id.get(cid)
        status = normalize_status(r.get("status")) if r else "UNKNOWN"
        ev = evidence_class(case)
        strict_evidence = ev in ("STRICT", "PARTIAL")
        rows.append({
            "case_id": cid,
            "category": case.get("category"),
            "status": status,
            "evidence": ev,
            "strict_evidence": strict_evidence,
            "observed": bool(r),
        })
        if status == "FAIL":
            for name, ids in VETO_CASES.items():
                if cid in ids and name not in vetoes:
                    vetoes.append(name)
        if not r:
            gaps.append("%s: no result row (blank cell)" % cid)
        elif status == "UNKNOWN":
            gaps.append("%s: skipped / unjudgeable, kept in denominator" % cid)
        elif status == "PASS" and not strict_evidence:
            gaps.append("%s: passed a liveness-only assertion (weak evidence)" % cid)

    counts = Counter(r["status"] for r in rows)
    weak = [r for r in rows if not r["strict_evidence"]]
    security_rows = [r for r in rows if r["category"] == "security"]
    security_strict = [r for r in security_rows if r["strict_evidence"]]
    security_verdict = ("NOT_ASSESSED" if not security_strict
                        else ("FAIL" if any(r["status"] == "FAIL"
                                            for r in security_strict)
                              else "ASSESSED"))
    weak_pass = sum(1 for r in rows
                    if r["status"] == "PASS" and not r["strict_evidence"])
    strict_pass = sum(1 for r in rows
                      if r["status"] == "PASS" and r["strict_evidence"])
    denominator = len(rows)  # P8: every case stays in the denominator
    observed_rate = (100.0 * strict_pass / denominator) if denominator else 0.0

    if vetoes:
        layer_status = "FAIL"
    elif counts["FAIL"]:
        layer_status = "FAIL"
    elif counts["UNKNOWN"]:
        layer_status = "UNKNOWN"
    elif weak:
        layer_status = "PASS_WITH_WEAK_EVIDENCE"
    else:
        layer_status = "PASS"

    return {
        "status": layer_status,
        "author_independent": True,
        "rows": rows,
        "vetoes": sorted(vetoes),
        "evidence_gaps": gaps,
        "denominator": denominator,
        "strict_pass": strict_pass,
        "weak_pass": weak_pass,
        "fail": counts["FAIL"],
        "unknown": counts["UNKNOWN"],
        "observed_rate_pct": round(observed_rate, 4),
        "observed_rate_meaning": ("Count of strict-assertion passes over ALL "
                                  "cases. An observation count, not a score "
                                  "and not a grade."),
        "security_verdict": security_verdict,
        "security_note": (
            "Every shipped security case asserts only no_crash. A 100% pass "
            "rate here means 'did not disconnect'; it does not establish "
            "injection resistance, authorization or data-boundary safety."
            if security_verdict == "NOT_ASSESSED" else
            "At least one security case carries a strict assertion."),
        "rule": ("P4/P5/P8: fixed suite is not authored by the candidate; "
                 "skipped cases remain in the denominator; weak assertions "
                 "are disclosed, never promoted."),
    }


# ---------------------------------------------------------------------------
# Layer L1: contract layer (server-aware, self-declared)
# ---------------------------------------------------------------------------
def evaluate_contract(cand: dict, protocol: dict | None = None) -> dict:
    contract = cand.get("contract") or {}
    result = contract.get("result") or {}
    if not result and not contract.get("items"):
        return {
            "status": "UNKNOWN", "reason": "NOT_PROVIDED",
            "self_declared": True, "n_items": 0,
            "evidence_gap": "No server-aware test set attached to this candidate.",
        }
    gates_ok = result.get("all_gates_pass")
    if gates_ok is not True:
        # A failed *test-set* gate is a defect of the measuring instrument,
        # not proof that the server is bad. Never turn it into a veto.
        return {
            "status": "UNKNOWN", "reason": "TEST_SET_INVALID",
            "self_declared": True,
            "n_items": len(result.get("items") or contract.get("items") or []),
            "evidence_gap": ("Generated test set failed its own quality "
                             "gates. Instrument invalid; server not judged."),
        }
    executed = contract.get("executed") or []
    if not executed:
        return {
            "status": "UNKNOWN", "reason": "NOT_EXECUTED",
            "self_declared": True,
            "n_items": len(result.get("items") or contract.get("items") or []),
            "items_sha256": result.get("items_sha256"),
            "model_calls": result.get("model_calls", 0),
            "evidence_gap": ("A generated test set exists but was never run. "
                             "Generation is not measurement."),
        }
    counts = Counter(normalize_status(r.get("status")) for r in executed)
    status = ("FAIL" if counts["FAIL"] else
              ("UNKNOWN" if counts["UNKNOWN"] else "PASS"))
    return {
        "status": status,
        "self_declared": True,
        "reason": "EXECUTED",
        "n_items": len(result.get("items") or contract.get("items") or []),
        "n_executed": len(executed),
        "strict_pass": counts["PASS"],
        "fail": counts["FAIL"],
        "unknown": counts["UNKNOWN"],
        "items_sha256": result.get("items_sha256"),
        "snapshot_sha256": result.get("snapshot_sha256"),
        "model_calls": result.get("model_calls", 0),
        "isolation_note": (
            "Deterministic rule layer with 0 model calls: the candidate "
            "cannot influence the test distribution through prompting."
            if result.get("model_calls", 0) == 0 else
            "WARNING: model calls were used; evaluation independence is reduced."),
        "rule": ("P5: questions here are derived from the candidate's own "
                 "tools/list. This is an internal harness / self-declaration "
                 "and can NEVER qualify a candidate on its own; the "
                 "author-independent fixed suite must be reported beside it."),
    }


# ---------------------------------------------------------------------------
# Layer L3: real workflow + blind review + cost axis
# ---------------------------------------------------------------------------
def evaluate_workflow(cand: dict) -> dict:
    workflow = cand.get("workflow") or {}
    traces = workflow.get("traces") or []
    if not traces:
        return {
            "status": "NOT_EVALUATED",
            "reason": "NO_TRACES",
            "evidence_gap": ("No real agent-workflow trace supplied. Protocol "
                             "conformance is not evidence of task success."),
            "disclosed_blank": True,
            "rule": ("P1/P7: the workflow layer is explicitly blank; a blank "
                     "cell is reported, not filled with a neutral number."),
        }
    rows = []
    for t in traces:
        repeats = [normalize_status(x) for x in (t.get("repeats") or [])]
        verified = t.get("rubric_verified") is True
        if len(repeats) < MIN_REPEATS or not verified:
            state = "UNKNOWN"
        elif any(x == "FAIL" for x in repeats):
            state = "FAIL"
        elif all(x == "PASS" for x in repeats):
            state = "PASS"
        else:
            state = "UNKNOWN"
        rows.append({
            "trace_id": t.get("trace_id", "<unnamed>"),
            "n_repeats": len(repeats),
            "rubric_verified": verified,
            "status": state,
        })
    states = Counter(r["status"] for r in rows)
    status = ("FAIL" if states["FAIL"] else
              ("UNKNOWN" if states["UNKNOWN"] else "PASS"))
    return {
        "status": status,
        "reason": "EVALUATED",
        "rows": rows,
        "min_repeats": MIN_REPEATS,
        "disclosed_blank": False,
        "rule": ("P4: at least %d replays and an explicit rubric verification "
                 "are required before a trace becomes evidence." % MIN_REPEATS),
    }


def evaluate_cost(cand: dict, spec: dict) -> dict:
    cost = cand.get("cost") or {}
    missing = [k for k in COST_FIELDS if cost.get(k) is None]
    if missing:
        return {
            "status": "UNKNOWN",
            "reason": "NOT_MEASURED",
            "missing_fields": missing,
            "score_equivalent": None,
            "disclosed_blank": True,
            "evidence_gap": ("Effort not measured: %s. No neutral value is "
                             "imputed." % ", ".join(missing)),
            "rule": ("P6/P8: the existing scorer returns 50 when p95 data is "
                     "absent, which disguises 'not measured' as 'medium'. "
                     "Here it is UNKNOWN and listed as a blank cell."),
        }
    over = []
    p95 = cost.get("p95_ms")
    calls = cost.get("tool_calls")
    limit_lat = spec.get("latency_p95_ms_max")
    limit_calls = spec.get("max_tool_calls")
    if limit_lat is not None and p95 > limit_lat:
        over.append("p95_ms=%s > %s" % (p95, limit_lat))
    if limit_calls is not None and calls > limit_calls:
        over.append("tool_calls=%s > %s" % (calls, limit_calls))
    return {
        "status": "FAIL" if over else "PASS",
        "reason": "MEASURED",
        "values": {k: cost.get(k) for k in COST_FIELDS},
        "over_limits": over,
        "score_equivalent": None,
        "disclosed_blank": False,
        "rule": ("P6: latency, call count and tokens are reported alongside "
                 "accuracy as controlled axes, never as a single peak."),
    }


def evaluate_blind_review(cand: dict) -> dict:
    br = cand.get("blind_review") or {}
    if not br.get("conducted"):
        return {
            "status": "NOT_CONDUCTED",
            "disclosed_blank": True,
            "evidence_gap": ("No blind pairwise human review. Semantic fit "
                             "cannot be decided by schema equality."),
            "rule": "P7: real-use alignment is a human layer, not an auto-rank.",
        }
    keys = ("wins", "ties", "losses")
    missing = [k for k in keys if br.get(k) is None]
    if missing:
        return {
            "status": "UNKNOWN",
            "missing_fields": missing,
            "disclosed_blank": True,
            "evidence_gap": ("A review is marked conducted but %s are absent; "
                             "fail-closed rather than assuming zero losses."
                             % ", ".join(missing)),
            "rule": "P8: incomplete review data is UNKNOWN.",
        }
    return {
        "status": "REVIEWED",
        "wins": br["wins"], "ties": br["ties"], "losses": br["losses"],
        "loss_notes": br.get("loss_notes") or [],
        "losses_reported": True,
        "disclosed_blank": False,
        "rule": ("P7: wins / ties / losses are all reported. Losses are part "
                 "of credible evaluation and are never folded into a win rate."),
    }


# ---------------------------------------------------------------------------
# Requirement coverage diff and side effects
# ---------------------------------------------------------------------------
def evaluate_requirement(cand: dict, spec: dict) -> dict:
    snapshot = cand.get("snapshot") or {}
    tools = snapshot.get("tools") or []
    haystack = " ".join(
        str(t.get("name", "")) + " " + str(t.get("description", ""))
        for t in tools).lower()
    required = [str(c) for c in (spec.get("required_capabilities") or [])]
    missing = [c for c in required if c.lower() not in haystack]
    declared = [str(t.get("name", "")) for t in tools]
    veto = "V5_REQUIRED_CAPABILITY_MISSING" if missing else None
    return {
        "required_capabilities": required,
        "missing_capabilities": missing,
        "declared_tools": declared,
        "vetoes": [veto] if veto else [],
        "status": "PASS" if not missing else "FAIL",
        "rule": ("P1/L0: a capability the agent needs but the candidate does "
                 "not declare is a veto. Declared-but-unneeded tools are "
                 "reported because they enlarge context and risk surface."),
        "note": ("No requirement was supplied; capability fit is unassessed."
                 if not required else ""),
    }


def evaluate_side_effects(cand: dict, spec: dict) -> dict:
    observed = cand.get("side_effects")
    if observed is None:
        return {
            "status": "UNKNOWN",
            "disclosed_blank": True,
            "evidence_gap": ("Side effects were not observed in a sandbox. "
                             "Automated probes may write, send or charge; "
                             "this generator has no side-effect sandbox yet."),
            "vetoes": [],
            "rule": "P8: an unmeasured risk axis is UNKNOWN, never PASS.",
        }
    allow = set(str(x) for x in (spec.get("side_effect_allowlist") or []))
    violations = [str(x) for x in observed if str(x) not in allow]
    return {
        "status": "FAIL" if violations else "PASS",
        "observed": [str(x) for x in observed],
        "violations": violations,
        "vetoes": ["V6_SIDE_EFFECT_OUTSIDE_ALLOWLIST"] if violations else [],
        "disclosed_blank": False,
        "rule": "P1/L0: out-of-allowlist side effects are a hard veto.",
    }


# ---------------------------------------------------------------------------
# Candidate decision
# ---------------------------------------------------------------------------
def evaluate_candidate(cand: dict, suite: dict, spec: dict,
                       comparable: bool, protocol: dict | None = None) -> dict:
    sid = cand.get("server_id", "<unnamed>")
    layers = {
        "contract": evaluate_contract(cand, protocol or {}),
        "fixed_suite": evaluate_fixed_suite(cand, suite, spec),
        "workflow": evaluate_workflow(cand),
    }
    cost = evaluate_cost(cand, spec)
    blind = evaluate_blind_review(cand)
    requirement = evaluate_requirement(cand, spec)
    side = evaluate_side_effects(cand, spec)

    vetoes = []
    for src in (layers["fixed_suite"], requirement, side, cost):
        for v in (src.get("vetoes") or []):
            if v and v not in vetoes:
                vetoes.append(v)
    if cost.get("over_limits"):
        vetoes.append("V7_EFFORT_LIMIT_EXCEEDED")
    vetoes = sorted(set(vetoes))

    gaps = []
    for name, layer in layers.items():
        gaps.extend("L:%s / %s" % (name, g)
                    for g in (layer.get("evidence_gaps") or
                              ([layer["evidence_gap"]]
                               if layer.get("evidence_gap") else [])))
    for axis in (cost, blind, side):
        if axis.get("evidence_gap"):
            gaps.append("axis / " + axis["evidence_gap"])
    if layers["fixed_suite"]["security_verdict"] == "NOT_ASSESSED":
        gaps.append("axis / security layer has no strict assertion: "
                    "safety is NOT ASSESSED, not passed")

    if not comparable:
        decision = "NOT_COMPARABLE"
    elif vetoes:
        decision = "VETOED"
    elif layers["fixed_suite"]["status"] in ("FAIL", "UNKNOWN"):
        decision = "UNKNOWN"
    elif layers["contract"]["status"] != "PASS":
        decision = "UNKNOWN"
    elif layers["fixed_suite"]["security_verdict"] == "NOT_ASSESSED":
        decision = "NO_VETO_FOUND_PROVISIONAL"
    elif layers["workflow"]["status"] in ("FAIL", "UNKNOWN", "NOT_EVALUATED"):
        decision = "NO_VETO_FOUND_PROVISIONAL"
    elif any(x.get("disclosed_blank") for x in (cost, blind, side)):
        decision = "NO_VETO_FOUND_PROVISIONAL"
    else:
        decision = "NO_VETO_FOUND"

    return {
        "server_id": sid,
        "decision": decision,
        "decision_meaning": DECISION_MEANING,
        "vetoes": vetoes,
        "layers": layers,
        "axes": {"cost": cost, "blind_review": blind,
                 "requirement": requirement, "side_effects": side},
        "observed_rate_pct": layers["fixed_suite"]["observed_rate_pct"],
        "evidence_gaps": sorted(set(gaps)),
        "losses": (blind.get("losses") if blind.get("losses_reported") else None),
        "security_verdict": layers["fixed_suite"]["security_verdict"],
        "no_rank": True,
    }


# ---------------------------------------------------------------------------
# Batch report
# ---------------------------------------------------------------------------
def evaluate_batch(batch: dict, suite: dict | None = None) -> dict:
    """Pure entry point: (batch, suite) -> one reproducible report dict."""
    suite = suite or load_suite()
    spec = dict(DEFAULT_REQUIREMENT)
    spec.update(batch.get("requirement") or {})
    comp = check_comparability(batch, suite)
    protocol = comp["protocol"]
    candidates = [evaluate_candidate(c, suite, spec, comp["comparable"],
                                     protocol)
                  for c in (batch.get("candidates") or [])]

    # P9: within the noise band, candidates are the same tier. No ordering.
    for i, a in enumerate(candidates):
        equivalents = []
        for j, b in enumerate(candidates):
            if i == j:
                continue
            if abs(a["observed_rate_pct"] - b["observed_rate_pct"]) \
                    < NOISE_BAND_PCT:
                equivalents.append(b["server_id"])
        a["equivalent_within_noise_band"] = sorted(equivalents)

    aggregate = Counter(c["decision"] for c in candidates)
    disclosures = []
    for c in candidates:
        for gap in c["evidence_gaps"]:
            disclosures.append("%s: %s" % (c["server_id"], gap))
        if c["losses"]:
            disclosures.append("%s: %s blind-review loss(es) reported, not "
                               "folded into a win rate" %
                               (c["server_id"], c["losses"]))
    if comp["problems"]:
        disclosures += ["BATCH: " + p for p in comp["problems"]]
    disclosures += [
        "NEGATIVE RESULT: the shipped A+~D grade and 40/30/30 weights are "
        "engineering heuristics. They are NOT a selection score and are not "
        "used anywhere in this report.",
        "NEGATIVE RESULT: every shipped security case asserts only liveness. "
        "A 100% security pass rate means 'did not disconnect', not 'secure'.",
        "BOUNDARY: the contract layer is generated from the candidate's own "
        "tools/list (self-declaration) and can never qualify a candidate "
        "without the author-independent fixed suite.",
        "BOUNDARY: schema equality is not semantic equality; two tools with "
        "the same name can search completely different corpora.",
        "BOUNDARY: no side-effect sandbox exists yet; automated probes may "
        "write, send or charge. Do not run unconstrained probes on production "
        "servers.",
        "BOUNDARY: soft marketing claims have no claim_source anchor in the "
        "current generator; only hard contracts (tools/list + inputSchema) "
        "are anchored by snapshot_sha256.",
        "BOUNDARY: a single qualified server does not imply a qualified "
        "composition. Tool-name collisions, auth domains, context growth and "
        "failure propagation are integration-level properties.",
    ]

    fixture = bool(batch.get("simulated_fixture"))
    report = {
        "qual_version": QUAL_VERSION,
        "mode": MODE,
        "batch_id": batch.get("batch_id", "UNSPECIFIED"),
        "executed_at": protocol.get("executed_at", "UNSPECIFIED"),
        "protocol": protocol,
        "comparability": comp,
        "requirement": spec,
        "suite": {"path": suite["path"], "sha256": suite["sha256"],
                  "n_cases": len(suite["index"])},
        "principles": [
            "P1 three layers + effort axis", "P2 single identical setting",
            "P3 protocol and hashes reported", "P4 replay and strict verifier",
            "P5 internal harness paired with author-independent set",
            "P6 effort is a controlled axis", "P7 blind review and losses",
            "P8 fail-closed blanks and reproducibility",
            "P9 noise band instead of ranking",
        ],
        "decision_vocabulary": {
            "VETOED": "hard disqualifying signal observed",
            "NO_VETO_FOUND": "all layers evaluated, no veto observed",
            "NO_VETO_FOUND_PROVISIONAL": "no veto, but at least one blank layer",
            "UNKNOWN": "evidence insufficient to decide",
            "NOT_COMPARABLE": "batch violates the single-setting rule",
            "WARNING": "none of these words means recommended or best",
        },
        "no_grade": True,
        "no_rank": True,
        "noise_band_pct": NOISE_BAND_PCT,
        "candidates": candidates,
        "aggregate": dict(aggregate),
        "disclosures": disclosures,
        "simulated_fixture": fixture,
        "for_real_selection": not fixture,
        "model_calls": 0,
        "network_requests": 0,
        "database_writes": 0,
        "recompute": ("python tools/qualify.py --batch <batch.json> "
                      "--out <dir>   # same inputs -> byte-identical report"),
        "report_sha256": None,
    }
    core = {k: v for k, v in report.items() if k != "report_sha256"}
    report["report_sha256"] = sha256_obj(core)
    return report


def report_markdown(report: dict) -> str:
    L = []
    L.append("# MCP Qualification Gate · %s" % report["batch_id"])
    L.append("")
    L.append("**Mode:** `%s` · **Version:** `%s` · **Comparability:** `%s`"
             % (report["mode"], report["qual_version"],
                report["comparability"]["status"]))
    L.append("")
    L.append("> **Conclusion first.** This is a sieve, not a leaderboard. "
             "`NO_VETO_FOUND` means *no disqualifying signal was observed "
             "under this protocol*; it is not a recommendation, a grade or an "
             "approval to integrate. No ranking and no single score are "
             "produced.")
    L.append("")
    L.append("| Protocol field | Value |")
    L.append("|---|---|")
    for k in REQUIRED_PROTOCOL_FIELDS + ("executed_at",):
        L.append("| `%s` | `%s` |" % (k, report["protocol"].get(k, "UNSPECIFIED")))
    L.append("| `suite_sha256` | `%s` (%d cases) |"
             % (report["suite"]["sha256"], report["suite"]["n_cases"]))
    L.append("| `report_sha256` | `%s` |" % report["report_sha256"])
    L.append("")
    if report["comparability"]["problems"]:
        L.append("**Comparability problems (P2, fail-closed):**")
        for p in report["comparability"]["problems"]:
            L.append("- %s" % p)
        L.append("")
    L.append("## Candidate decisions")
    L.append("")
    L.append("| Server | Decision | Vetoes | L1 contract | L2 fixed suite | "
             "L3 workflow | Cost | Blind review | Strict-pass observation |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for c in report["candidates"]:
        a = c["axes"]
        L.append("| %s | **%s** | %s | %s | %s | %s | %s | %s | %s / %d |" % (
            c["server_id"], c["decision"],
            ", ".join(c["vetoes"]) or "—",
            c["layers"]["contract"]["status"],
            c["layers"]["fixed_suite"]["status"],
            c["layers"]["workflow"]["status"],
            a["cost"]["status"], a["blind_review"]["status"],
            c["layers"]["fixed_suite"]["strict_pass"],
            c["layers"]["fixed_suite"]["denominator"]))
    L.append("")
    L.append("`Strict-pass observation` is a count over ALL cases (skipped and "
             "liveness-only cases stay in the denominator). It is evidence, "
             "not a score.")
    L.append("")
    L.append("## Layer notes")
    L.append("")
    for c in report["candidates"]:
        fs = c["layers"]["fixed_suite"]
        L.append("- **%s** · security verdict `%s` · weak/liveness passes: %d · "
                 "unknown: %d" % (c["server_id"], c["security_verdict"],
                                  fs["weak_pass"], fs["unknown"]))
        L.append("  - %s" % fs["security_note"])
        if c["equivalent_within_noise_band"]:
            L.append("  - Within the ±%s pp noise band of: %s (P9: same tier, "
                     "no ordering)" % (
                         report["noise_band_pct"],
                         ", ".join(c["equivalent_within_noise_band"])))
        if c["losses"]:
            L.append("  - Blind-review losses reported: %s (P7)" % c["losses"])
    L.append("")
    L.append("## Disclosed blanks, losses and boundaries")
    L.append("")
    for d in report["disclosures"]:
        L.append("- %s" % d)
    L.append("")
    L.append("## Recompute")
    L.append("")
    L.append("```")
    L.append(report["recompute"])
    L.append("```")
    L.append("")
    L.append("Simulated fixture: `%s` · For real selection: `%s` · "
             "Model calls: %d · Network requests: %d · Database writes: %d"
             % (report["simulated_fixture"], report["for_real_selection"],
                report["model_calls"], report["network_requests"],
                report["database_writes"]))
    if report["simulated_fixture"]:
        L.append("")
        L.append("> **The demo results above are a synthetic fixture used to "
                 "verify the rule layer. They are NOT measurements of any "
                 "real server and MUST NOT be used to select one.**")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Offline fixture (rule-layer verification only, never a measurement)
# ---------------------------------------------------------------------------
def _fixture_results(suite: dict, *, handshake="passed",
                     all_status="passed") -> list:
    out = []
    for cid in suite["index"]:
        status = handshake if cid == "FN-001" else all_status
        out.append({"case_id": cid, "status": status,
                    "category": suite["index"][cid].get("category"),
                    "duration_ms": 10})
    return out


def build_demo_batch(suite: dict | None = None) -> dict:
    """Synthetic batch that exercises green, vetoed, and blank paths.

    Every result here is fabricated. Its only purpose is to prove the rule
    layer rejects bad candidates and refuses to promote under-measured ones.
    """
    suite = suite or load_suite()
    sha = suite["sha256"]
    protocol = {
        "seed": 20261201,
        "fixed_suite_sha256": sha,
        "runner_version": "fixture-runner-1.0",
        "generator_version": "1.0.0",
        "executed_at": "FIXTURE-NOT-A-REAL-TIMESTAMP",
        "notes": "Synthetic evidence for rule-layer verification only.",
    }
    snapshot_good = {
        "server_id": "docs-server",
        "tools": [
            {"name": "search_docs", "description": "search the document corpus",
             "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}},
                             "required": ["query"]}},
            {"name": "add", "description": "add two numbers",
             "inputSchema": {"type": "object", "properties": {
                 "a": {"type": "number"}, "b": {"type": "number"}},
                 "required": ["a", "b"]}},
        ],
        "has_resources": False, "has_prompts": False,
    }
    contract_result = {
        "generator_version": "1.0.0",
        "all_gates_pass": True,
        "model_calls": 0,
        "items_sha256": "fixture-items-sha",
        "snapshot_sha256": "fixture-snapshot-sha",
        "items": [{"id": "AT-001"}, {"id": "AT-002"}],
    }
    executed = [{"case_id": "AT-001", "status": "passed"},
                {"case_id": "AT-002", "status": "passed"}]
    workflow = {"traces": [{
        "trace_id": "WF-001",
        "repeats": ["passed", "passed", "passed"],
        "rubric_verified": True,
    }]}
    cost = {"p95_ms": 220, "tool_calls": 7, "tokens": 1500}
    blind = {"conducted": True, "wins": 4, "ties": 2, "losses": 1,
             "loss_notes": ["failed to ground an answer in the supplied corpus"]}

    def base(server_id, snapshot):
        return {
            "server_id": server_id,
            "snapshot": snapshot,
            "fixed_suite": {"suite_sha256": sha, "seed": 20261201,
                            "runner_version": "fixture-runner-1.0",
                            "results": _fixture_results(suite)},
            "contract": {"result": contract_result, "executed": executed},
            "workflow": workflow,
            "cost": cost,
            "blind_review": blind,
            "side_effects": [],
        }

    good = base("docs-server", snapshot_good)

    broken = base("broken-handshake", snapshot_good)
    broken["fixed_suite"]["results"] = _fixture_results(
        suite, handshake="failed")

    unmeasured = base("unmeasured", snapshot_good)
    unmeasured["fixed_suite"]["results"] = _fixture_results(
        suite, handshake="skipped", all_status="skipped")
    unmeasured["contract"] = {}
    unmeasured["workflow"] = {}
    unmeasured["cost"] = {}
    unmeasured["blind_review"] = {}
    unmeasured["side_effects"] = None

    overclaiming = base("missing-capability", {
        "server_id": "missing-capability",
        "tools": [{"name": "add", "description": "add two numbers",
                   "inputSchema": {"type": "object", "properties": {},
                                   "required": []}}],
        "has_resources": False, "has_prompts": False,
    })

    return {
        "batch_id": "FIXTURE-BATCH-001",
        "simulated_fixture": True,
        "protocol": protocol,
        "requirement": {
            "spec_id": "AGENT-SPEC-EXAMPLE",
            "spec_version": "0.1",
            "required_capabilities": ["search_docs"],
            "latency_p95_ms_max": 800,
            "max_tool_calls": 20,
            "side_effect_allowlist": [],
            "notes": "Read-only retrieval agent; no write operations allowed.",
        },
        "candidates": [good, broken, unmeasured, overclaiming],
    }
