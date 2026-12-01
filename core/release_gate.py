from __future__ import annotations
"""Goal-derived release gate: shared measurement grammar, per-project tests.

Purpose
-------
This module audits **the quality of a project's own test set**, not the
project itself and not the similarity of questions across projects.

The rule that generated this module:

    TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)

What is global (``release_gate/principles.json``): P1-P9 measurement
discipline, the decision vocabulary, evidence classes, fail-closed blanks,
the noise band and the report protocol. What is per-project (``RELEASE_CHECK``
in each repository): the goal anchor, a test set derived from that goal, its
hash, its verification command and its disclosed blanks.

A common question bank is **never** required across projects. The MCP
18-case fixed suite is a comparison protocol for one batch of same-family
candidates; here ``comparability`` is NOT_APPLICABLE across projects. The
gate never compares one project's questions with another's.

Decisions are sieve outcomes, not grades:
  VETOED                      a goal-derivation or measurement-integrity veto
  NO_VETO_FOUND               all checks green, no disclosed blanks
  NO_VETO_FOUND_PROVISIONAL   no veto, but at least one blank disclosed
  UNKNOWN                     insufficient evidence, fail-closed
  NOT_EVALUATED               snapshot project declaring a measurement blank
  NOT_COMPARABLE              a cross-project comparison was requested

The rule layer is a pure function of its inputs: 0 model calls, 0 network
requests, 0 database writes. It never injects a wall-clock timestamp, so
identical inputs produce byte-identical reports.
"""
import hashlib
import json
import os
import re
from collections import Counter

RG_VERSION = "1.0.0"
MODE = "GOAL_DERIVED_RELEASE_GATE_V1"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRINCIPLES_PATH = os.path.join(ROOT, "release_gate", "principles.json")
SCHEMA_PATH = os.path.join(ROOT, "release_gate", "RELEASE_CHECK.schema.json")
EXAMPLES_DIR = os.path.join(ROOT, "release_gate", "examples")

HEX64 = re.compile(r"^[0-9a-f]{64}$")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
WORD = re.compile(r"[a-z]{4,}")


# ---------------------------------------------------------------------------
# Deterministic helpers
# ---------------------------------------------------------------------------
def _canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))


def sha256_obj(obj) -> str:
    return hashlib.sha256(_canonical(obj).encode("utf-8")).hexdigest()


def _load(path: str) -> dict:
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def load_principles(path: str | None = None) -> dict:
    return _load(path or PRINCIPLES_PATH)


def load_schema(path: str | None = None) -> dict:
    return _load(path or SCHEMA_PATH)


def load_check(path: str) -> dict:
    return _load(path)


def load_examples() -> list[dict]:
    out = []
    for name in sorted(os.listdir(EXAMPLES_DIR)):
        if name.endswith(".json"):
            out.append(_load(os.path.join(EXAMPLES_DIR, name)))
    return out


# ---------------------------------------------------------------------------
# Lightweight schema reader: required fields, scalar types, enums, patterns.
# No third-party dependency; returns a list of human-readable problems.
# ---------------------------------------------------------------------------
def validate_schema(obj, schema: dict, where: str = "$") -> list[str]:
    problems: list[str] = []
    if not isinstance(schema, dict):
        return problems
    types = schema.get("type")
    if types is not None:
        allowed = [types] if isinstance(types, str) else list(types)
        ok_type = False
        for t in allowed:
            if t == "null" and obj is None:
                ok_type = True
            elif t == "object" and isinstance(obj, dict):
                ok_type = True
            elif t == "array" and isinstance(obj, list):
                ok_type = True
            elif t == "string" and isinstance(obj, str):
                ok_type = True
            elif t == "integer" and isinstance(obj, int) and not isinstance(obj, bool):
                ok_type = True
            elif t == "number" and isinstance(obj, (int, float)) and not isinstance(obj, bool):
                ok_type = True
            elif t == "boolean" and isinstance(obj, bool):
                ok_type = True
        if not ok_type:
            problems.append("%s: expected %s, got %s" %
                            (where, "/".join(allowed), type(obj).__name__))
            return problems
    if obj is None:
        return problems
    if isinstance(obj, dict):
        for key in schema.get("required", []):
            if key not in obj:
                problems.append("%s.%s: missing required field" % (where, key))
        for key, sub in schema.get("properties", {}).items():
            if key in obj:
                problems.extend(validate_schema(obj[key], sub, where + "." + key))
    if isinstance(obj, list):
        if len(obj) < schema.get("minItems", 0):
            problems.append("%s: fewer than %d items" %
                            (where, schema["minItems"]))
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for i, item in enumerate(obj):
                problems.extend(validate_schema(item, item_schema,
                                                "%s[%d]" % (where, i)))
    if isinstance(obj, str):
        if len(obj) < schema.get("minLength", 0):
            problems.append("%s: shorter than %d chars" %
                            (where, schema["minLength"]))
        pattern = schema.get("pattern")
        if pattern and not re.search(pattern, obj):
            problems.append("%s: does not match %s" % (where, pattern))
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        if "minimum" in schema and obj < schema["minimum"]:
            problems.append("%s: below minimum %s" % (where, schema["minimum"]))
        if "maximum" in schema and obj > schema["maximum"]:
            problems.append("%s: above maximum %s" % (where, schema["maximum"]))
    if "enum" in schema and obj not in schema["enum"]:
        problems.append("%s: %r not in %s" % (where, obj, schema["enum"]))
    return problems


# ---------------------------------------------------------------------------
# Meta-gate checks
# ---------------------------------------------------------------------------
def _result(cid: str, passed: bool, detail: str, on_fail: str,
            evidence: str = "STRICT") -> dict:
    return {"id": cid, "ok": bool(passed),
            "status": "PASS" if passed else on_fail,
            "on_fail": on_fail, "detail": detail,
            "evidence_class": evidence}


def _names(disclosures) -> set:
    return {str((d or {}).get("name", "")).lower()
            for d in (disclosures or []) if isinstance(d, dict)}


def evaluate_check(check: dict, principles: dict | None = None,
                   schema: dict | None = None) -> dict:
    """Audit one project's RELEASE_CHECK against the global principles."""
    p = principles or load_principles()
    s = schema if schema is not None else load_schema()
    ind = {r["id"]: r for r in p["meta_gate_checks"]}

    ga = check.get("goal_anchor") or {}
    ts = check.get("testset") or {}
    layers = check.get("layers") or {}
    ver = check.get("verification") or {}
    hold = ts.get("holdout") or {}
    cb = ts.get("common_baseline") or {}
    eff = check.get("effort")
    rev = check.get("human_review")
    disc = check.get("disclosures") or []
    comp = check.get("comparability")
    nc = ver.get("negative_control") or {}

    schema_problems = validate_schema(check, s)
    checks: list[dict] = []

    def add(cid, passed, detail, evidence="STRICT"):
        checks.append(_result(cid, passed, detail, ind[cid]["on_fail"], evidence))

    # --- G group: is this really the project's own, goal-derived test set? ---
    g01 = (len(str(ga.get("goal_statement") or "")) >= 8 and
           bool(ga.get("source")) and
           bool(HEX64.match(str(ga.get("source_sha256") or ""))) and
           bool(ISO_DATE.match(str(ga.get("frozen_on") or ""))))
    add("G01", g01, "goal anchor fields: statement / source / sha256 / frozen date")

    goal_words = set(WORD.findall(str(ga.get("goal_statement") or "").lower()))
    trace = [str(t) for t in (ts.get("derivation_trace") or [])]
    linked = [t for t in trace
              if "goal_anchor" in t and any(w in t.lower() for w in goal_words)]
    g02 = (ts.get("generated_from_goal") is True and
           len(linked) >= 1 and
           ts.get("coverage_source") == "goal_anchor")
    add("G02", g02,
        "generated_from_goal=true; %d/%d trace lines cite goal text; coverage_source=%s"
        % (len(linked), len(trace), ts.get("coverage_source")))

    g03 = (ts.get("cross_project_shared") is False and
           ts.get("coverage_source") != "common_baseline")
    if cb.get("used") is True:
        g03 = g03 and (cb.get("same_goal_family") is True and
                       (comp or {}).get("scope") == "same_goal_family_batch")
    add("G03", g03,
        "cross_project_shared=%s; common_baseline.used=%s"
        % (ts.get("cross_project_shared"), cb.get("used", False)))

    tsh = str(ts.get("sha256") or "")
    rh = str(ver.get("recompute_hash") or "")
    g04 = (bool(HEX64.match(tsh)) and bool(HEX64.match(rh)) and tsh == rh and
           tsh != str(ga.get("source_sha256") or ""))
    add("G04", g04,
        "testset hash == recompute hash, both 64-hex, and distinct from goal hash")

    # --- M group: one check per shared measurement principle ---
    m01 = (layers.get("reported_separately") is True and
           layers.get("combined_score") is None and
           len(layers.get("names") or []) > 0)
    add("M01", m01, "P1 layers reported separately; no combined score")

    m02 = (comp is None or comp == {} or
           (comp or {}).get("scope") in ("NOT_APPLICABLE", "same_goal_family_batch"))
    add("M02", m02, "P2 comparability scope=%s (cross-project stays NOT_APPLICABLE)"
        % ((comp or {}).get("scope", "NOT_APPLICABLE")))

    m03 = (bool(ver.get("command")) and bool(ver.get("runner_version")) and
           ver.get("injects_wall_clock") is False)
    add("M03", m03, "P3 protocol: command / runner version / no injected clock")

    rate = ts.get("judgeable_rate")
    m04 = (isinstance(rate, (int, float)) and
           rate >= p["min_judgeable_rate"] and
           ts.get("reference_outputs") in ("STRICT", "PARTIAL") and
           isinstance(ver.get("repeats"), int) and
           ver.get("repeats") >= p["min_repeats"] and
           hold.get("count", 0) >= 1 and
           hold.get("excluded_from_scoring") is True and
           (ts.get("n_items") or 0) >= 1 and
           len(ts.get("item_classes") or []) > 0 and
           len(ts.get("risks") or []) > 0)
    add("M04", m04,
        "P4 judgeable_rate=%s, refs=%s, repeats=%s, holdout=%s" %
        (rate, ts.get("reference_outputs"), ver.get("repeats"),
         hold.get("count")))

    m05 = (ts.get("self_declared_only") is False and
           ts.get("author_independent_probe") is True)
    add("M05", m05, "P5 self_declared_only=%s; author_independent_probe=%s"
        % (ts.get("self_declared_only"), ts.get("author_independent_probe")))

    eff_names = _names(disc)
    if eff is None:
        m06 = any("effort" in n for n in eff_names)
    elif eff.get("measured") is True:
        m06 = all(eff.get(k) is not None for k in ("p95_ms", "tool_calls", "tokens"))
    else:
        m06 = any("effort" in n for n in eff_names)
    add("M06", m06, "P6 effort measured or disclosed as a blank (never imputed)")

    if rev is None:
        m07 = any("review" in n for n in eff_names)
    elif rev.get("conducted") is True:
        losses = rev.get("losses", 0)
        m07 = (losses >= 0 and
               (losses == 0 or len(rev.get("loss_notes") or []) > 0))
    else:
        m07 = any("review" in n for n in eff_names)
    add("M07", m07, "P7 human-review losses explicitly listed or blank disclosed")

    well_formed = all(isinstance(d, dict) and d.get("name") and d.get("reason")
                      for d in disc)
    m08 = (well_formed and nc.get("present") is True and
           nc.get("rejected_by_gate") is True)
    add("M08", m08,
        "P8 disclosures well formed; negative control present and rejected")

    m09 = (check.get("grade") is None and check.get("rank") is None and
           p.get("no_grade") is True and p.get("no_rank") is True and
           p.get("noise_band_pct") is not None and
           layers.get("combined_score") is None)
    add("M09", m09, "P9 no grade / no rank / noise band declared", "STRICT")

    vetoes = [c["id"] for c in checks if not c["ok"] and c["on_fail"] == "VETOED"]
    unknowns = [c["id"] for c in checks if not c["ok"] and c["on_fail"] == "UNKNOWN"]
    if schema_problems:
        unknowns.append("M00_SCHEMA")

    blanks = [d.get("name") for d in disc if isinstance(d, dict)]
    if (check.get("project_type") == "snapshot" and
            check.get("measurement_declared_blank") is True):
        decision = "NOT_EVALUATED"
    elif comp is not None and (comp or {}).get("scope") not in (
            None, "NOT_APPLICABLE", "same_goal_family_batch"):
        decision = "NOT_COMPARABLE"
    elif vetoes:
        decision = "VETOED"
    elif unknowns:
        decision = "UNKNOWN"
    elif blanks:
        decision = "NO_VETO_FOUND_PROVISIONAL"
    else:
        decision = "NO_VETO_FOUND"

    return {
        "project_id": check.get("project_id", "<unnamed>"),
        "project_type": check.get("project_type", "<unspecified>"),
        "decision": decision,
        "vetoes": vetoes,
        "unknowns": unknowns,
        "checks": checks,
        "n_checks": len(checks),
        "n_pass": sum(1 for c in checks if c["ok"]),
        "goal_sha256": ga.get("source_sha256"),
        "testset_sha256": ts.get("sha256"),
        "testset_law": p["testset_law"],
        "disclosed_blanks": blanks,
        "schema_problems": schema_problems[:10],
        "comparability": "NOT_APPLICABLE" if comp is None else
                         (comp or {}).get("scope", "NOT_APPLICABLE"),
    }


def evaluate_many(checks: list[dict], principles: dict | None = None,
                  simulated_fixture: bool = True) -> dict:
    """Audit a set of projects without ranking them or comparing questions."""
    p = principles or load_principles()
    s = load_schema()
    audited = [evaluate_check(c, p, s) for c in checks]
    body = {
        "mode": MODE,
        "generator_version": RG_VERSION,
        "principles_version": p["principles_version"],
        "principles_sha256": sha256_obj(p),
        "testset_law": p["testset_law"],
        "decision_vocabulary": p["decision_vocabulary"],
        "no_grade": True,
        "no_rank": True,
        "cross_project_comparison": "NOT_APPLICABLE",
        "question_similarity_checked": False,
        "no_cross_project_common_suite": p["no_cross_project_common_suite"],
        "aggregate": dict(Counter(a["decision"] for a in audited)),
        "projects": audited,
        "model_calls": 0,
        "network_requests": 0,
        "database_writes": 0,
        "simulated_fixture": simulated_fixture,
        "for_real_release_decision": False if simulated_fixture else None,
    }
    body["report_sha256"] = sha256_obj(body)
    return body


def report_markdown(report: dict) -> str:
    lines = [
        "# Release gate report",
        "",
        "Mode: `%s` v%s · principles `%s`" %
        (report["mode"], report["generator_version"],
         report["principles_version"]),
        "",
        "Rule: `%s`" % report["testset_law"],
        "",
        "Measurement principles are global; each test set is derived from its "
        "own project goal. No common question bank, no grade, no ranking, and "
        "no cross-project comparison of questions.",
        "",
        "Decisions: `%s`" % (report["aggregate"] or "(no projects)"),
        "",
        "| Project | Type | Decision | Vetoes | Unknowns | Blanks |",
        "|---|---|---|---|---|---|",
    ]
    for a in report["projects"]:
        lines.append("| %s | %s | `%s` | %s | %s | %d |" %
                     (a["project_id"], a["project_type"], a["decision"],
                      ",".join(a["vetoes"]) or "-",
                      ",".join(a["unknowns"]) or "-",
                      len(a["disclosed_blanks"])))
    lines += ["", "## Per-check detail", ""]
    for a in report["projects"]:
        lines += ["### %s — `%s`" % (a["project_id"], a["decision"]), "",
                  "| Check | Result | Detail |", "|---|---|---|"]
        for c in a["checks"]:
            lines.append("| %s | %s | %s |" %
                         (c["id"], "PASS" if c["ok"] else c["status"],
                          str(c["detail"]).replace("|", "/")))
        if a["schema_problems"]:
            lines += ["", "Schema problems: " + "; ".join(a["schema_problems"])]
        if a["disclosed_blanks"]:
            lines += ["", "Disclosed blanks: " + ", ".join(a["disclosed_blanks"])]
        lines.append("")
    lines += [
        "## Boundaries",
        "",
        "- A decision here audits the test set, not the product. It is not a "
        "certification or a recommendation.",
        "- The MCP 18-case fixed suite is a same-family comparison protocol; "
        "it must never be copied here as a release test set.",
        "- `NO_VETO_FOUND_PROVISIONAL` is the strongest outcome while any "
        "blank (workflow traces, effort, human review, side effects) remains.",
        "- This rule layer made 0 model calls, 0 network requests and 0 "
        "database writes; no wall-clock timestamp is injected.",
        "",
        "Report sha256: `%s`" % report["report_sha256"],
        "",
    ]
    return "\n".join(lines)
