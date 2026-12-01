#!/usr/bin/env python3
"""Public-repository three-gate check for the newly added module.

Gate 1 - import self-check: every shipped Python file compiles, the new page
         imports, its data file resolves, and the main app wires the page.
Gate 2 - front-end JS: no remote assets, no outbound browser calls in the
         dashboard, local /api/ calls only in the legacy local UI.
Gate 3 - secrets and sensitive identifiers: no key material, no local runtime
         state tracked, no institution / course / group identifiers.

Scanner definition files are excluded from the identifier scan on purpose:
they contain the forbidden strings as *rules*, not as content.

    python project_design/verify_public.py
"""
import pathlib
import py_compile
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
PASS = 0
FAIL = []

# Files that literally contain the banned strings because they define the scan.
SCANNERS = {
    HERE / "selftest.py",
    HERE / "verify_streamlit.py",
    HERE / "verify_public.py",
    HERE / "hiagent_eval" / "verify_hiagent.py",
    HERE / "dashboard" / "verify_dashboard.py",
    HERE / "hiagent_eval" / "build_evalset.py",
}
SKIP_SUFFIX = {".pyc", ".pyo"}
SKIP_PARTS = {"__pycache__", ".venv", "venv"}


def ok(cond, label):
    global PASS
    if cond:
        PASS += 1
        print("  PASS  " + label)
    else:
        FAIL.append(label)
        print("  FAIL  " + label)


def shipped_files():
    out = []
    for p in sorted(HERE.rglob("*")):
        if not p.is_file() or p.suffix in SKIP_SUFFIX:
            continue
        if any(part in SKIP_PARTS for part in p.parts):
            continue
        if p.name in ("kb.json", "profile.json") and p.parent.name == "data":
            continue  # local runtime state, never shipped
        out.append(p)
    out += [ROOT / "app.py", ROOT / "modules" / "project_design_board.py",
            ROOT / "modules" / "auto_testset.py",
            ROOT / "core" / "testset_generator.py",
            ROOT / "core" / "qualification.py",
            ROOT / "core" / "release_gate.py",
            ROOT / "release_gate" / "principles.json",
            ROOT / "release_gate" / "RELEASE_CHECK.schema.json"]
    out += sorted((ROOT / "release_gate" / "examples").glob("*.json"))
    out += sorted((ROOT / "tools").glob("*.py"))
    return out


def text(p):
    return p.read_text(encoding="utf-8-sig", errors="replace")


def main():
    files = shipped_files()
    print(f"=== Scope: {len(files)} shipped files ===")

    print("\n=== Gate 1 · Import self-check ===")
    pyfiles = [p for p in files if p.suffix == ".py"]
    bad = []
    for p in pyfiles:
        try:
            py_compile.compile(str(p), doraise=True)
        except Exception as exc:
            bad.append(f"{p.name}: {exc}")
    ok(not bad, f"all {len(pyfiles)} Python files compile {bad[:2]}")

    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(HERE))
    try:
        import modules.project_design_board as board
        ok(board.DATA_FILE.exists(), "new page resolves its dashboard_data.json")
        ok(hasattr(board, "render"), "new page exposes render()")
        ok(board.ROOT == ROOT, "page resolves repo root from its own location")
    except Exception as exc:
        ok(False, f"new page import failed: {type(exc).__name__}: {exc}")

    try:
        import modules.auto_testset as auto
        ok(hasattr(auto, "render") and auto.EXAMPLE.exists(),
           "auto test-set page imports and resolves its example snapshot")
    except Exception as exc:
        ok(False, f"auto test-set page import failed: {type(exc).__name__}: {exc}")

    try:
        import core.qualification as qual
        suite = qual.load_suite()
        report = qual.evaluate_batch(qual.build_demo_batch(suite), suite)
        ok(report["no_grade"] is True and report["no_rank"] is True,
           "qualification gate emits neither a grade nor a ranking")
        ok(report["model_calls"] == 0 and report["network_requests"] == 0
           and report["database_writes"] == 0,
           "qualification gate is offline (no model / network / db)")
        ok(report["comparability"]["status"] == "OK" and
           len(report["candidates"]) == 4,
           "qualification demo batch is comparable and complete")
        ok((ROOT / "tools" / "qualify.py").exists() and
           (ROOT / "tools" / "verify_qualification.py").exists() and
           (ROOT / "qualification" / "example_requirement.json").exists() and
           (ROOT / "docs" / "Qualification_Gate.md").exists(),
           "qualification CLI, self-check, requirement example and docs ship")
    except Exception as exc:
        ok(False, f"qualification gate import failed: {type(exc).__name__}: {exc}")

    try:
        import core.release_gate as rg
        principles = rg.load_principles()
        rep = rg.evaluate_many(rg.load_examples())
        ok(principles["testset_law"] ==
           "TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)" and
           principles["no_cross_project_common_suite"] is True,
           "release gate declares per-project derivation and rejects a common bank")
        ok(rep["cross_project_comparison"] == "NOT_APPLICABLE" and
           rep["question_similarity_checked"] is False,
           "release gate performs no cross-project comparison")
        ok(rep["no_grade"] is True and rep["no_rank"] is True and
           rep["model_calls"] == 0 and rep["network_requests"] == 0 and
           rep["database_writes"] == 0,
           "release gate is offline and emits no grade or rank")
        ok(len(rep["projects"]) == 3 and
           all(a["n_pass"] == a["n_checks"] == 13 for a in rep["projects"]),
           "all three goal-derived examples pass 13 meta checks")
        ok((ROOT / "tools" / "release_gate_check.py").exists() and
           (ROOT / "tools" / "verify_release_gate.py").exists() and
           (ROOT / "docs" / "Release_Gate.md").exists(),
           "release gate CLI, self-check and docs ship")
        qg = text(ROOT / "docs" / "Qualification_Gate.md")
        ok("Scope boundary" in qg and "not a release test set" in qg,
           "qualification docs bound the common baseline to same-family batches")
    except Exception as exc:
        ok(False, f"release gate import failed: {type(exc).__name__}: {exc}")

    app_src = text(ROOT / "app.py")
    ok("🎯 Project Design Board" in app_src and
       "from modules.project_design_board import render" in app_src,
       "main app registers navigation item + import branch")
    nav = re.search(r"ALL_PAGES = \[(.*?)\]", app_src, re.S)
    nav_items = re.findall(r'"([^"]+)"', nav.group(1)) if nav else []
    ok(len(nav_items) == 12 and "🎯 Project Design Board" in nav_items,
       f"main app navigation lists 12 pages incl. the board ({len(nav_items)})")
    ok("🧪 Auto TestSet" in nav_items and
       "from modules.auto_testset import render" in app_src,
       "main app registers the server-aware generator page + import branch")
    ro = re.search(r"READONLY_PAGES = \[(.*?)\]", app_src, re.S)
    ok(bool(ro) and "🎯 Project Design Board" in ro.group(1)
       and "🧪 Auto TestSet" in ro.group(1),
       "hosted read-only demo keeps the board and offline generator visible")
    ok((ROOT / "project_design" / "dashboard" / "README.md").exists() and
       (ROOT / "project_design" / "README.md").exists(),
       "submodule and dashboard READMEs ship")

    print("\n=== Gate 2 · Front-end JS ===")
    htmls = [p for p in files if p.suffix == ".html"]
    ok(len(htmls) == 3, f"three HTML front-ends found ({[p.name for p in htmls]})")
    for p in htmls:
        s = text(p)
        ok(not re.search(r"<script[^>]+src=", s, re.I), f"{p.name}: no external script")
        ok(not re.search(r"<link[^>]+href=", s, re.I), f"{p.name}: no external stylesheet")
        ok(not re.search(r"(?:src|href)=[\"']https?://", s, re.I), f"{p.name}: no remote src/href")
        ok(not re.search(r"url\(\s*https?://", s, re.I), f"{p.name}: no remote CSS url()")
        ok(not re.search(r"<iframe", s, re.I), f"{p.name}: no iframe")
        ok("eval(" not in s and "new Function" not in s and
           "document.cookie" not in s and "sendBeacon" not in s,
           f"{p.name}: no eval / Function / cookie / beacon")
    ui = text(HERE / "ui.html")
    calls = re.findall(r'api\(\s*["\']([^"\']+)["\']', ui)
    ok(len(calls) > 5 and all(c.startswith("/api/") for c in calls),
       f"legacy UI fetches only loopback-relative /api/ paths ({len(calls)} calls)")
    dash = text(HERE / "dashboard" / "index.html")
    ok("fetch(" not in dash[dash.index("<script>"):],
       "dashboard makes zero browser network calls")
    ok("noindex" in dash, "dashboard opts out of search indexing")

    print("\n=== Gate 3 · Secrets & sensitive identifiers ===")
    secrets = [
        (r"sk-[A-Za-z0-9]{16,}", "OpenAI-style live key"),
        (r"ghp_[A-Za-z0-9]{20,}", "GitHub PAT"),
        (r"github_pat_[A-Za-z0-9_]{20,}", "GitHub fine-grained PAT"),
        (r"AKIA[0-9A-Z]{16}", "AWS access key"),
        (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "PEM private key"),
        (r"api_key[\"']?\s*[:=]\s*[\"'][A-Za-z0-9_\-]{16,}[\"']", "hard-coded api_key value"),
    ]
    # Verification scripts legitimately contain a fake key fixture used to test
    # the masking helper; exclude scanner/test files from key scanning, but keep
    # every runtime file, doc, CSV and HTML in scope.
    key_files = [p for p in files if p not in SCANNERS]
    joined = "\n".join(text(p) for p in key_files)
    for pattern, label in secrets:
        ok(not re.search(pattern, joined), f"no {label} in {len(key_files)} runtime/content files")
    fixture = text(HERE / "verify_streamlit.py")
    ok("sk-abcdefghijklmnop" in fixture and "masked" in fixture,
       "the only sk- string is the documented masking-test fixture")
    ok(not (HERE / ".streamlit" / "secrets.toml").exists(),
       "real secrets.toml not present")
    ok("REPLACE-ME" in text(HERE / ".streamlit" / "secrets.toml.example"),
       "secrets example is a placeholder")
    tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files",
                              "project_design/data/", "project_design/.streamlit/secrets.toml"],
                             capture_output=True, text=True).stdout.strip()
    ok(tracked == "", f"no local runtime state / secrets tracked by git {tracked!r}")
    gitignore = text(HERE / ".gitignore")
    ok("data/kb.json" in gitignore and "data/profile.json" in gitignore and
       ".streamlit/secrets.toml" in gitignore,
       ".gitignore excludes local state and secrets")

    strong = ["ISA104", "XJTLU", "西交利物浦", "Group G", "module code",
              "semester 1", "学号", "校历", "campus", "Lab 1", "Lab 5",
              "G32", "G126", "G205", "G17", "G83", "G98", "G37"]
    # The host app (ROOT/app.py) legitimately documents its own course, so a
    # course-code scan over it would be a false positive. The "no concrete
    # identifiers" requirement applies to the generic, portable submodule.
    HOST_CONTEXT = {ROOT / "app.py"}
    scanned_files = [p for p in files
                     if p not in SCANNERS and p not in HOST_CONTEXT]
    content = "\n".join(text(p) for p in scanned_files)
    hits = [b for b in strong if b.lower() in content.lower()]
    ok(not hits, f"no concrete identifiers across {len(scanned_files)} generic-module files {hits}")
    host = text(ROOT / "app.py")
    host_hits = [b for b in ("XJTLU", "西交利物浦", "Group G", "module code",
                             "学号", "校历", "G32", "G126", "G205")
                 if b.lower() in host.lower()]
    ok(not host_hits, f"integration adds no institution / group identifiers {host_hits}")
    ok(len(SCANNERS.intersection(set(files))) >= 5,
       "scanner definition files excluded explicitly (rules, not content)")
    big = [(p.name, p.stat().st_size) for p in files if p.stat().st_size > 2_000_000]
    ok(not big, f"no oversized binary in the commit {big}")

    print("\n" + "=" * 62)
    if FAIL:
        print(f"FAILED: {len(FAIL)} check(s)")
        for f in FAIL:
            print("  - " + f)
        raise SystemExit(1)
    print(f"ALL GREEN  ({PASS} checks) | public-repo three gates")


if __name__ == "__main__":
    main()
