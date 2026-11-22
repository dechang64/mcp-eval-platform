#!/usr/bin/env python3
"""Verification gate for the ten-project dashboard.

Checks: data integrity against the real evaluation set and offline run,
inlined-HTML consistency, front-end safety, generic-content rules, and a live
Streamlit render of the new main-app page.

    python project_design/dashboard/verify_dashboard.py
"""
import csv
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
PKG = HERE.parent                     # project_design/
ROOT = PKG.parent                     # repo root
EVAL = PKG / "hiagent_eval"
PASS = 0
FAIL = []


def ok(cond, label):
    global PASS
    if cond:
        PASS += 1
        print("  PASS  " + label)
    else:
        FAIL.append(label)
        print("  FAIL  " + label)


def read_csv(name):
    with (EVAL / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    print("=== 1. Data integrity ===")
    data = json.loads((HERE / "dashboard_data.json").read_text(encoding="utf-8"))
    evalset = read_csv("evalset.csv")
    offline = read_csv("results_offline.csv")
    manifest = json.loads((EVAL / "manifest.json").read_text(encoding="utf-8"))

    cases = data["cases"]
    archs = data["archetypes"]
    ok(len(cases) == 40, "40 evaluation cases")
    ok(len(archs) == 10, "10 project prototypes")
    ok(len(data["matrix"]) == 10, "10 coverage-matrix rows")
    ok(len(data["kpis"]) == 6, "6 KPI cards")
    ok(len(data["order"]["dimensions"]) == 5 and len(data["order"]["turns"]) == 4,
       "5 feedback dimensions x 4 turn types")
    ok(data["meta"]["engine_sha256"] == manifest["engine_sha256"],
       "engine hash matches the frozen baseline")
    ok(data["meta"]["offline"] is True, "dashboard declares offline data")

    ev = {r["case_id"]: r for r in evalset}
    off = {r["case_id"]: r for r in offline}
    mismatch = []
    for c in cases:
        e, o = ev.get(c["case_id"]), off.get(c["case_id"])
        if not e or not o:
            mismatch.append(c["case_id"])
            continue
        if (c["archetype"], c["turn_type"], c["dimension"], c["risk_tier"],
            c["expected_generation"], c["expected_branch"],
            c["expected_evidence_state"], c["requires_human_review"]) != (
                e["archetype"], e["turn_type"], e["dimension"], e["risk_tier"],
                e["expected_generation"], e["expected_branch"],
                e["expected_evidence_state"], e["requires_human_review"]):
            mismatch.append(c["case_id"])
        if c["generation_allowed"] != o["generation_allowed"]:
            mismatch.append(c["case_id"] + " (actual)")
    ok(not mismatch, f"every case matches evalset + offline run {mismatch[:3]}")

    ids = [c["case_id"] for c in cases]
    ok(len(set(ids)) == 40, "case ids unique")
    arch_ids = []
    for a in archs:
        arch_ids += a["case_ids"]
        ok(len(a["case_ids"]) == 4, f"{a['id']}: 4 case references")
    ok(sorted(arch_ids) == sorted(ids), "prototype references cover all 40 cases exactly once")
    ok(all(len(row["cells"]) == 4 and all(c["case_id"] for c in row["cells"])
           for row in data["matrix"]), "matrix is a complete 10 x 4 grid")

    ch = data["charts"]
    ok(sum(ch["by_dimension"].values()) == 40, "dimension chart totals 40")
    ok(sum(ch["by_risk"].values()) == 40, "risk chart totals 40")
    ok(sum(ch["by_turn_type"].values()) == 40, "turn chart totals 40")
    ok(sum(ch["by_evidence"].values()) == 40, "evidence chart totals 40")
    ok(ch["by_generation"]["BLOCK"] + ch["by_generation"]["ALLOW"] == 40,
       "generation chart totals 40")
    ok(ch["by_generation"]["BLOCK"] == manifest["blocked"] == 31,
       "31 generation-before-model blocks")
    ok(sum(c["requires_human_review"] == "YES" for c in cases) == 16,
       "16 cases require human review")
    ok(sum(c["llm_used"] == "YES" for c in cases) == 0,
       "zero model calls in the offline baseline")
    ok(all(a["name_zh"] and a["one_line_zh"] and a["decision"] and a["forward_q"]
           and a["not_built"] and a["sources"] for a in archs),
       "every prototype card has decision / question / boundaries / anchors")

    print("\n=== 2. Inlined HTML consistency ===")
    html = (HERE / "index.html").read_text(encoding="utf-8")
    m = re.search(r"const DATA = (.*?);\nconst L", html, re.S)
    ok(m is not None, "inlined JSON block found")
    if m:
        inline = json.loads(m.group(1).replace("<\\/", "</"))
        ok(inline == data, "HTML inlines exactly the same data as the JSON file")
    ok("__DASHBOARD_DATA__" not in html, "template placeholder fully replaced")
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    ok("__DASHBOARD_DATA__" in tpl, "template still carries its placeholder")

    print("\n=== 3. Front-end safety (no network, no key, no external asset) ===")
    script = html[html.index("<script>"):]
    ok(not re.search(r"<script[^>]+src=", html, re.I), "no external script tag")
    ok(not re.search(r"<link[^>]+href=", html, re.I), "no external stylesheet")
    ok(not re.search(r"(?:src|href)=[\"']https?://", html, re.I), "no remote src/href")
    ok(not re.search(r"url\(\s*https?://", html, re.I), "no remote CSS url()")
    for token in ("eval(", "new Function", "fetch(", "XMLHttpRequest",
                  "localStorage", "document.cookie", "navigator.sendBeacon"):
        ok(token not in script, f"JS does not use {token}")
    ok(not re.search(r"sk-[A-Za-z0-9]{16,}", html), "no real-looking API key in HTML")
    ok("example.org" in html, "entry-point placeholders remain generic examples")
    ok("noindex" in html, "static page opts out of indexing")

    print("\n=== 4. Generic content (no institution / course / group identifiers) ===")
    strong = ["ISA104", "XJTLU", "西交利物浦", "Group G", "module code",
              "semester 1", "学号", "校历", "campus", "Lab 1", "Lab 5",
              "G32", "G126", "G205", "G17", "G83", "G98", "G37"]
    scan_files = [HERE / "dashboard_data.json", HERE / "index.html",
                  HERE / "template.html", HERE / "build_dashboard.py",
                  ROOT / "modules" / "project_design_board.py"]
    scan_files += [HERE / "README.md"] if (HERE / "README.md").exists() else []
    scanned = "".join(p.read_text(encoding="utf-8") for p in scan_files)
    hits = [b for b in strong if b.lower() in scanned.lower()]
    ok(not hits, f"no concrete identifiers in dashboard files {hits}")

    print("\n=== 5. Live Streamlit render of the new main-app page ===")
    sys.path.insert(0, str(ROOT))
    try:
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90)
        at.run()
        ok(len(at.exception) == 0, f"main app first render: {len(at.exception)} exception(s)")
        nav = at.radio[0]
        options = list(nav.options)
        ok("🎯 Project Design Board" in options, "new page appears in navigation")
        nav.set_value("🎯 Project Design Board").run()
        ok(len(at.exception) == 0,
           f"new page renders without exception {[str(x.value)[:120] for x in at.exception]}")
        titles = [t.value for t in at.title]
        ok(any("Project Design Board" in t for t in titles), "page title is rendered")
        ok(len(at.metric) == 6, "6 KPI metrics rendered")
        ok(len(at.dataframe) >= 1, "case table rendered")
        # The host app ships a permanent sidebar "DEMO ONLY" notice and a
        # read-only demo info banner. They are expected on every page; only
        # banners produced by the dashboard itself count as failures.
        expected_host = ("DEMO ONLY", "READ-ONLY DEMO MODE")
        banners = [w.value for w in at.warning] + [e.value for e in at.error]
        unexpected = [b for b in banners
                      if not any(tag in b for tag in expected_host)]
        ok(len(at.error) == 0 and not unexpected,
           f"no unexpected warning / error banners on default view {unexpected[:1]}")
    except Exception as exc:  # pragma: no cover - environment guard
        ok(False, f"AppTest unavailable or failed: {type(exc).__name__}: {exc}")

    print("\n" + "=" * 62)
    if FAIL:
        print(f"FAILED: {len(FAIL)} check(s)")
        for f in FAIL:
            print("  - " + f)
        raise SystemExit(1)
    print(f"ALL GREEN  ({PASS} checks) | dashboard + main-app page")


if __name__ == "__main__":
    main()
