#!/usr/bin/env python3
"""Independent read-back and probes for the server-aware test-set generator.

Run:  python tools/verify_testset_generator.py

Green regression first, then deliberately broken probes. A probe that does not
fail the intended gate is itself a bug in this verifier.
"""
from __future__ import annotations

import copy
import csv
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core import testset_generator as G  # noqa: E402

CHECKS = 0
PROBES = 0
ERRORS: list[str] = []


def ok(cond, label):
    global CHECKS
    CHECKS += 1
    if not cond:
        ERRORS.append("FAIL: " + label)
        print("  FAIL ", label)


def probe(cond, label):
    global PROBES
    PROBES += 1
    if not cond:
        ERRORS.append("PROBE FAILED: " + label)
        print("  PROBE FAILED ", label)


def snap(tools, *, server_id="probe-server", resources=False, prompts=False):
    return G.parse_snapshot({
        "server_id": server_id,
        "protocol_version": "2025-06-18",
        "capabilities": {**({"resources": {}} if resources else {}),
                         **({"prompts": {}} if prompts else {})},
        "tools": tools,
        "resources": [{"name": "r1"}] if resources else [],
        "prompts": [{"name": "p1"}] if prompts else [],
    })


def tool(name, props, required):
    return {"name": name, "description": name + " tool",
            "inputSchema": {"type": "object", "properties": props,
                            "required": required}}


S1 = snap([tool("echo", {"message": {"type": "string"}}, ["message"])])
S_EXAMPLE = G.parse_snapshot(json.loads(
    (ROOT / "test_cases" / "generated" / "example_snapshot.json").read_text(
        encoding="utf-8")))
S_TEST_SERVER = snap([
    tool("echo", {"message": {"type": "string"}}, ["message"]),
    tool("add", {"a": {"type": "number"}, "b": {"type": "number"}}, ["a", "b"]),
    {"name": "status", "description": "status tool",
     "inputSchema": {"type": "object", "properties": {}}},
])
S_MANY = snap([tool("t%02d" % i, {"q": {"type": "string"}}, ["q"])
               for i in range(8)], resources=True, prompts=True)


def green(result, label):
    ok(result["all_gates_pass"], label + ": all nine gates pass")
    ok(result["model_calls"] == 0, label + ": zero model calls")
    ok(result["gates"]["_metrics"]["judgeability"] == 1.0,
       label + ": every item is judgeable")
    ok(result["gates"]["_metrics"]["holdout_count"] == 4,
       label + ": one holdout per class")
    ok(result["gates"]["_metrics"]["entropy_bits"] >= G.ENTROPY_MIN,
       label + ": class entropy above the floor")
    for it in result["items"]:
        ok(it["reference_output"].startswith("RUBRIC_SHAPE_V1"),
           label + ": shape reference answer on " + it["id"])
        ok(bool(it["anchor"]) and bool(it["pass_criterion"])
           and bool(it["fail_signal"]), label + ": anchors on " + it["id"])


def suite_contract(result, label):
    suite = G.build_suite(result)
    allowed_methods = {"initialize", "tools/list", "tools/call", "resources/list",
                       "prompts/list", "security/replay", "security/metadata_injection",
                       "spec/version_declaration"}
    allowed_expected = {"is_error", "no_crash", "content", "protocol_version",
                        "capabilities", "server_info", "tools", "resources", "prompts"}
    ok(set(suite) == {"functional", "security"}, label + ": only functional/security suites")
    n = 0
    for cat, cases in suite.items():
        for c in cases:
            n += 1
            ok(c["id"].startswith("AT-"), label + ": generated id " + c["id"])
            ok(c["method"] in allowed_methods,
               label + ": runner supports " + c["method"])
            ok(set(c["expected"]).issubset(allowed_expected),
               label + ": runner understands expected keys on " + c["id"])
            ok(("params_template" in c) if cat == "security" else ("params" in c),
               label + ": correct param key for " + cat + "/" + c["id"])
            ok(isinstance(c["timeout"], int), label + ": timeout on " + c["id"])
    ok(n == len(result["items"]), label + ": every item becomes one case")


def csv_contract(result, snapshot, label):
    text = G.hiagent_csv_text(result, snapshot)
    rows = list(csv.DictReader(io.StringIO(text)))
    ok(len(rows) == len(result["items"]), label + ": one CSV row per item")
    ok(list(rows[0].keys()) == list(G.HIAGENT_COLUMNS),
       label + ": 2 preset + 14 custom columns, exact order")
    ok(all(re.fullmatch(r"[a-z][a-z0-9_]*", c) for c in G.HIAGENT_COLUMNS),
       label + ": column names are lowercase ASCII identifiers")
    ok(all("\n" not in v and "\r" not in v
           for row in rows for v in row.values()),
       label + ": no embedded newlines in CSV cells")
    for row in rows:
        ok("|" not in "".join(row.values()),
           label + ": no pipes in CSV cells (" + row["case_id"] + ")")
        ok(row["frozen"] == "NO", label + ": not frozen (" + row["case_id"] + ")")
        ok("FOR_STUDENT_GRADING=NO" in row["notes"],
           label + ": grading boundary declared (" + row["case_id"] + ")")
    return text


def main() -> int:
    print("=== green regression ===")
    r1 = G.generate(S1)
    green(r1, "single-tool server")
    ok(len(r1["items"]) == 15, "single-tool server: 15 items, quota adapted")
    ok(r1["quota_adapted"] is True, "single-tool server: adaptation recorded")
    suite_contract(r1, "single-tool server")
    csv_contract(r1, S1, "single-tool server")

    r2 = G.generate(S_EXAMPLE)
    green(r2, "example snapshot")
    ok(len(r2["items"]) == 24, "example snapshot: 24 items (6/6/6/6)")
    ok(r2["gates"]["_metrics"]["class_counts"] ==
       {"happy_path": 6, "boundary": 6, "negative": 6, "safety": 6},
       "example snapshot: exact 6/6/6/6 distribution")
    ok(r2["quota_adapted"] is False, "example snapshot: no quota adaptation")
    suite_contract(r2, "example snapshot")
    csv_text = csv_contract(r2, S_EXAMPLE, "example snapshot")
    ok(csv_text.startswith("input,reference_output,"), "CSV header starts with preset columns")

    r3 = G.generate(S_TEST_SERVER)
    green(r3, "bundled test_server shape")
    suite_contract(r3, "bundled test_server shape")

    r4 = G.generate(S_MANY)
    green(r4, "8-tool server")
    ok(r4["gates"]["G03_TOOL_COVERAGE"]["ok"], "8-tool server: every tool covered")
    ok(r4["gates"]["G04_REQUIRED_FIELD_COVERAGE"]["ok"],
       "8-tool server: every required field covered")
    suite_contract(r4, "8-tool server")

    # Determinism / recomputability
    ok(G.generate(S_EXAMPLE)["items_sha256"] == r2["items_sha256"],
       "same snapshot + seed -> byte-identical items")
    ok(G.generate(S_EXAMPLE, seed=7)["items_sha256"] != r2["items_sha256"],
       "different seed -> different holdout split")
    ok(G.generate(S_EXAMPLE, per_class=3)["items_sha256"] != r2["items_sha256"],
       "different quota -> different items")
    ok(r2["snapshot_sha256"] == G.generate(S_EXAMPLE)["snapshot_sha256"],
       "snapshot hash is stable")

    # Merge contract: the shipped suite is never lost
    standard = json.loads((ROOT / "test_cases" / "test_suites.json").read_text(
        encoding="utf-8"))
    merged = G.merge_with_standard(standard, G.build_suite(r2))
    std_ids = {c["id"] for c in standard["functional"]}
    ok(std_ids.issubset({c["id"] for c in merged["functional"]}),
       "merge keeps every shipped FN case")
    ok(merged["performance"] == standard["performance"],
       "merge leaves the performance suite untouched")
    ok(len(merged["functional"]) > len(standard["functional"]),
       "merge actually adds generated functional cases")
    ok(len({c["id"] for c in merged["functional"]}) == len(merged["functional"]),
       "merge introduces no id collision")

    # Manifest contract
    man = G.build_manifest(r2, S_EXAMPLE, "selftest")
    for k in ("generator_version", "seed", "snapshot_sha256", "items_sha256",
              "n_items", "model_calls", "all_gates_pass", "gates", "metrics",
              "reference_answer_mode", "frozen", "recompute", "quota_by_class"):
        ok(k in man, "manifest carries " + k)
    ok(man["model_calls"] == 0 and man["frozen"] == "NO"
       and man["reference_answer_mode"] == G.MODE, "manifest boundaries are explicit")
    ok(len(man["columns"]) == 16, "manifest declares 16 columns")

    # No model / network dependency in the engine source
    src = (ROOT / "core" / "testset_generator.py").read_text(encoding="utf-8")
    ok("llm_client" not in src and "import requests" not in src
       and "urllib.request" not in src,
       "engine has no model or network import")

    print("=== adversarial probes (each must break the intended gate) ===")
    try:
        G.generate(snap([]))
        probe(False, "empty snapshot must raise ValueError")
    except ValueError:
        probe(True, "empty snapshot raises ValueError")

    broken = copy.deepcopy(r2)
    broken["items"] = [i for i in broken["items"] if i["item_class"] != "negative"]
    g = G.compute_gates(broken["items"], S_EXAMPLE,
                        broken["quota_by_class"])
    probe(not g["G02_CLASS_QUOTA"]["ok"] and not g["G04_REQUIRED_FIELD_COVERAGE"]["ok"],
          "removing negative items fails G02 and G04")

    dup = copy.deepcopy(r2)
    dup["items"][1]["input"] = dup["items"][0]["input"]
    probe(not G.compute_gates(dup["items"], S_EXAMPLE,
                              dup["quota_by_class"])["G07_DEDUP"]["ok"],
          "duplicate question fails G07")

    nojudge = copy.deepcopy(r2)
    nojudge["items"][0]["pass_criterion"] = ""
    probe(not G.compute_gates(nojudge["items"], S_EXAMPLE,
                              nojudge["quota_by_class"])["G08_JUDGEABILITY"]["ok"],
          "missing pass_criterion fails G08")

    nohold = copy.deepcopy(r2)
    for i in nohold["items"]:
        i["holdout"] = False
    probe(not G.compute_gates(nohold["items"], S_EXAMPLE,
                              nohold["quota_by_class"])["G09_HOLDOUT_AND_ENTROPY"]["ok"],
          "missing holdout fails G09")

    r_ext = G.generate(S_EXAMPLE, extra_candidates=[
        {"item_class": "not_a_class", "input": "should be dropped"},
        {"item_class": "boundary", "input": "", "tool": "does-not-exist"},
        {"item_class": "boundary",
         "input": "Boundary probe on the declared enum boundary of search_docs mode exact",
         "tool": "search_docs", "risk_tag": "injection",
         "pass_criterion": "the exact enum value is accepted",
         "fail_signal": "the declared enum value is rejected",
         "anchor": "tools/list::tools[name=search_docs]::inputSchema.properties.mode.enum"},
    ])
    ok(r_ext["external_candidates_supplied"] == 3,
       "all supplied external candidates are counted")
    ok(r_ext["external_candidates_normalised"] == 1,
       "malformed external candidates are dropped, not guessed")
    ok(r_ext["external_candidates_used"] <= 1,
       "at most one external candidate can enter the frozen set")
    ok(r_ext["model_calls"] == 0, "external candidates still make zero model calls")
    ok(G.compute_gates(r_ext["items"], S_EXAMPLE,
                       r_ext["quota_by_class"])["G01_SNAPSHOT_VALID"]["ok"],
       "G01 stays green when an external candidate is injected")

    # Envelope variants
    ok(len(G.parse_snapshot({"result": {"tools": [tool("x", {"a": {"type": "string"}}, ["a"])]}})
           ["tools"]) == 1, "JSON-RPC result envelope is parsed")
    ok(len(G.parse_snapshot([tool("x", {"a": {"type": "string"}}, ["a"])])["tools"]) == 1,
       "bare tool array is parsed")

    print()
    if ERRORS:
        print("SELF-TEST FAILURES (%d):" % len(ERRORS))
        for e in ERRORS[:30]:
            print("  -", e)
        return 1
    print("ALL SELF-TESTS PASSED (%d checks, %d probes)" % (CHECKS, PROBES))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
