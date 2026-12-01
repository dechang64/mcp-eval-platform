#!/usr/bin/env python3
"""Independent self-check for the goal-derived release gate.

Order matters: a full green regression runs FIRST, before any broken fixture
is constructed. Then adversarial probes break exactly one invariant each and
assert the gate actually refuses. A gate that never rejects is not a gate.

    python tools/verify_release_gate.py
"""
from __future__ import annotations
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import release_gate as R  # noqa: E402

PASS = 0
PROBES = 0
FAIL: list[str] = []


def ok(cond, label):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(label)
        print("  FAIL  " + label)


def probe(cond, label):
    global PROBES
    PROBES += 1
    ok(cond, "probe: " + label)


def check_ids(a: dict) -> set:
    return {c["id"] for c in a["checks"]}


def broken(base: dict, mutate) -> dict:
    c = copy.deepcopy(base)
    mutate(c)
    return R.evaluate_check(c, PRINCIPLES, SCHEMA)


def main() -> int:
    global PRINCIPLES, SCHEMA
    PRINCIPLES = R.load_principles()
    SCHEMA = R.load_schema()
    examples = R.load_examples()
    base = R.load_check(os.path.join(R.EXAMPLES_DIR, "mcp_platform.json"))
    ok(base["project_id"] == "example-mcp-platform",
       "green baseline is the executable example with measured effort and review")

    print("=== Green regression (must run before any probe) ===")
    ok(PRINCIPLES["mode"] == R.MODE, "principles file matches the rule-layer mode")
    ok(PRINCIPLES["testset_law"] == "TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)",
       "test-set law states per-project derivation")
    ok(PRINCIPLES["no_cross_project_common_suite"] is True and
       PRINCIPLES["no_question_similarity_check"] is True,
       "no common question bank, no question-similarity check")
    declared = {r["id"] for r in PRINCIPLES["meta_gate_checks"]}
    ok(declared == {"G01", "G02", "G03", "G04", "M01", "M02", "M03", "M04",
                    "M05", "M06", "M07", "M08", "M09"},
       "13 meta-gate checks declared (4 goal + 9 principles)")
    ok(len({r["maps_to"] for r in PRINCIPLES["meta_gate_checks"]}) == 9,
       "all nine measurement principles are mapped to a check")
    ok(len(examples) == 3, "three goal-specific example manifests ship")
    ok(all(R.validate_schema(c, SCHEMA) == [] for c in examples),
       "every example validates against the per-project schema")

    report = R.evaluate_many(examples)
    ok(len(report["projects"]) == 3, "report audits all three projects")
    for a in report["projects"]:
        ok(a["n_pass"] == a["n_checks"] == 13,
           "%s: all 13 meta checks green" % a["project_id"])
        ok(a["decision"] == "NO_VETO_FOUND_PROVISIONAL",
           "%s: disclosed blanks keep the outcome provisional" % a["project_id"])
        ok(check_ids(a) == declared, "%s: exactly the declared checks ran" % a["project_id"])
        ok(a["comparability"] == "NOT_APPLICABLE",
           "%s: cross-project comparability not applicable" % a["project_id"])
        ok(a["vetoes"] == [] and a["unknowns"] == [],
           "%s: no hidden veto or unknown" % a["project_id"])
    ok(report["cross_project_comparison"] == "NOT_APPLICABLE",
       "report never compares projects")
    ok(report["question_similarity_checked"] is False,
       "report never compares question similarity")
    ok(report["no_grade"] is True and report["no_rank"] is True,
       "no grade and no rank")
    ok(report["model_calls"] == 0 and report["network_requests"] == 0 and
       report["database_writes"] == 0, "rule layer is fully offline")
    ok(R.evaluate_many(examples) == report,
       "recompute is byte-stable (no injected wall clock)")
    ok("TestSet_i = f(" in R.report_markdown(report),
       "markdown report states the per-project derivation law")

    qual_src = open(os.path.join(ROOT, "core", "qualification.py"),
                    encoding="utf-8").read()
    vocab = set(PRINCIPLES["decision_vocabulary"])
    ok({"VETOED", "NO_VETO_FOUND", "NO_VETO_FOUND_PROVISIONAL", "UNKNOWN",
        "NOT_COMPARABLE"}.issubset(vocab),
       "decision vocabulary contains every qualification-gate decision")
    ok(all(w in qual_src for w in ("VETOED", "NO_VETO_FOUND", "UNKNOWN",
                                   "NOT_COMPARABLE")),
       "the same vocabulary is implemented by the qualification gate")
    ok("NOT_EVALUATED" in vocab,
       "release gate adds NOT_EVALUATED for declared snapshot blanks")
    ok(os.path.exists(os.path.join(ROOT, "tools", "release_gate_check.py")) and
       os.path.exists(os.path.join(ROOT, "docs", "Release_Gate.md")),
       "CLI and design document ship")

    print("\n=== Adversarial probes (one broken invariant each) ===")

    def expect(mutate, decision, cid, label):
        a = broken(base, mutate)
        probe(a["decision"] == decision and (cid is None or cid in a["vetoes"] +
              a["unknowns"]), "%s -> %s" % (label, decision))

    expect(lambda c: c.pop("goal_anchor"), "VETOED", "G01", "goal anchor removed")
    expect(lambda c: c["goal_anchor"].update(goal_statement="x"),
           "VETOED", "G01", "goal statement too short")
    expect(lambda c: c["goal_anchor"].update(source_sha256="abc"),
           "VETOED", "G01", "goal hash malformed")
    expect(lambda c: c["goal_anchor"].update(frozen_on="yesterday"),
           "VETOED", "G01", "frozen date malformed")
    expect(lambda c: c["testset"].update(generated_from_goal=False),
           "VETOED", "G02", "test set not declared goal-derived")
    expect(lambda c: c["testset"].update(derivation_trace=[]),
           "VETOED", "G02", "no derivation trace")
    expect(lambda c: c["testset"].update(
               derivation_trace=["copied from the generic template"]),
           "VETOED", "G02", "trace cites no goal text")
    expect(lambda c: c["testset"].update(coverage_source="common_baseline"),
           "VETOED", "G02", "coverage copied from a common baseline")
    expect(lambda c: c["testset"].update(cross_project_shared=True),
           "VETOED", "G03", "one shared test set across projects")
    expect(lambda c: c["testset"].update(
               common_baseline={"used": True, "same_goal_family": False,
                                "purpose": "generic"}),
           "VETOED", "G03", "common baseline used outside a same-family batch")
    expect(lambda c: c["testset"].update(sha256=c["goal_anchor"]["source_sha256"]),
           "VETOED", "G04", "test-set hash is a copy of the goal hash")
    expect(lambda c: c["verification"].update(recompute_hash="0" * 64),
           "VETOED", "G04", "recompute hash disagrees")
    expect(lambda c: c["layers"].update(combined_score=85),
           "VETOED", "M09", "layers folded into a single score")
    expect(lambda c: c.update(grade="A+"), "VETOED", "M09", "grade introduced")
    expect(lambda c: c.update(rank=1), "VETOED", "M09", "ranking introduced")
    expect(lambda c: c["testset"].update(self_declared_only=True),
           "VETOED", "M05", "self-declared test set only")
    expect(lambda c: c["testset"].update(author_independent_probe=False),
           "VETOED", "M05", "no author-independent probe")
    expect(lambda c: c["testset"].update(judgeable_rate=0.5),
           "UNKNOWN", "M04", "judgeable rate below threshold")
    expect(lambda c: c["testset"].update(reference_outputs="NONE"),
           "UNKNOWN", "M04", "no reference outputs")
    expect(lambda c: c["verification"].update(repeats=1),
           "UNKNOWN", "M04", "single replay")
    expect(lambda c: c["testset"]["holdout"].update(count=0),
           "UNKNOWN", "M04", "no holdout")
    expect(lambda c: c["verification"].update(injects_wall_clock=True),
           "UNKNOWN", "M03", "wall clock injected")
    expect(lambda c: c.update(effort=None), "UNKNOWN", "M06",
           "effort missing and not disclosed")
    expect(lambda c: c["human_review"].update(losses=2, loss_notes=[]),
           "UNKNOWN", "M07", "review losses hidden")
    expect(lambda c: c["verification"]["negative_control"].update(
               rejected_by_gate=False), "UNKNOWN", "M08",
           "negative control never rejected")
    expect(lambda c: c["disclosures"].append({"name": "x"}),
           "UNKNOWN", "M08", "malformed disclosure")
    expect(lambda c: c.update(comparability={"scope": "cross_project_ranking"}),
           "NOT_COMPARABLE", None, "cross-project ranking requested")
    expect(lambda c: c.update(project_type="unknown"),
           "UNKNOWN", None, "invalid project type")
    expect(lambda c: c["layers"].update(reported_separately=False),
           "UNKNOWN", "M01", "layers combined")

    snapshot = broken(base, lambda c: c.update(
        project_type="snapshot", measurement_declared_blank=True))
    probe(snapshot["decision"] == "NOT_EVALUATED",
          "snapshot declaring its measurement blank -> NOT_EVALUATED")

    clean = broken(base, lambda c: (
        c.update(disclosures=[]),
        c.update(human_review={"conducted": True, "wins": 0, "ties": 0,
                               "losses": 0, "loss_notes": []})))
    probe(clean["decision"] == "NO_VETO_FOUND",
          "fully measured project -> NO_VETO_FOUND")

    def unrelated_questions(c):
        c["testset"]["derivation_trace"] = [
            "goal_anchor.goal_statement 'declared tool reachable' -> alpha probe"]
        c["testset"]["item_classes"] = ["alpha", "beta"]
        c["testset"]["risks"] = ["unrelated_risk"]
        c["testset"]["n_items"] = 7
    odd = broken(base, unrelated_questions)
    probe(odd["decision"] != "VETOED" and
          "G02" not in odd["vetoes"],
          "completely different questions are accepted, not similarity-checked")

    print("\n=== Negative control: a repository with no goal of its own ===")
    bad = copy.deepcopy(base)
    bad["project_id"] = "negative-control-no-goal"
    bad["goal_anchor"] = {"goal_statement": "generic best practices",
                          "source": "TEMPLATE.md",
                          "source_sha256": "1" * 64,
                          "frozen_on": "2026-12-01"}
    bad["testset"]["generated_from_goal"] = False
    bad["testset"]["derivation_trace"] = ["copied from a question bank"]
    bad["testset"]["coverage_source"] = "common_baseline"
    bad["testset"]["cross_project_shared"] = True
    bad["testset"]["self_declared_only"] = True
    bad_res = R.evaluate_check(bad, PRINCIPLES, SCHEMA)
    probe(bad_res["decision"] == "VETOED",
          "template repository with no own goal is vetoed")
    probe({"G02", "G03", "M05"}.issubset(set(bad_res["vetoes"])),
          "veto names the goal-derivation, common-bank and self-declaration rules")

    print("\n" + "=" * 62)
    if FAIL:
        print("FAILED: %d check(s)" % len(FAIL))
        for f in FAIL:
            print("  - " + f)
        return 1
    print("ALL GREEN  (%d checks | %d adversarial probes | 1 negative control)"
          % (PASS, PROBES))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
