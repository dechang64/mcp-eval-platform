# -*- coding: utf-8 -*-
"""Verify the 10-MVP demo HTML and the Chinese feasibility/spec deliverables.

Run with Python310 after build_mvp_demo.py + md2docx.py.
"""
from __future__ import annotations

import json
import pathlib
import re

import dg_data as D
import mvp_data as M

HERE = pathlib.Path(__file__).parent
HTML = HERE / "ISA104_10_MVP_Reference_Demos.html"
MD = HERE / "ISA104_10个MVP_可行性与规格.md"
DOCX = HERE / "ISA104_10个MVP_可行性与规格.docx"

problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)
    print(("  OK  " if cond else " FAIL ") + msg)


print("=== 1. Data integrity ===")
check(len(M.MVP) == 10, "10 MVP records")
check([m["cls"] for m in M.MVP] == [f"C{i}" for i in range(1, 11)],
      "class codes C1..C10 in order")
bp = {b["cls"]: b for b in D.BLUEPRINTS}
check(sum(bp[m["cls"]]["n"] for m in M.MVP) == 207, "group counts sum to 207")
check(all(len(bp[m["cls"]]["spec"]) == 6 for m in M.MVP), "all 10 have six spec cells")

ids = {s["id"] for s in D.SOURCES}
check(len(ids) == 24, "24 sources inherited")
all_codes = set()
for m in M.MVP:
    codes = re.findall(r"S\d\d", bp[m["cls"]]["codes"])
    check(bool(codes), f"{m['cls']} has source codes")
    all_codes |= set(codes)
    check(len(m["cases"]) == 3, f"{m['cls']} has 3 test turns")
    check([c["kind"] for c in m["cases"]] ==
          ["TYPICAL", "BOUNDARY", "ADVERSARIAL"], f"{m['cls']} turn kinds correct")
    for c in m["cases"]:
        check(bool(c["on"].strip()) and bool(c["off"].strip()) and c["on"] != c["off"],
              f"{m['cls']}/{c['kind']}: guarded != unguarded, both non-empty")
    check(len(m["kb"]) >= 2, f"{m['cls']} has fixed synthetic KB")
    check(len(m["not_built"]) >= 3, f"{m['cls']} has not-built list")
    check(bool(m["baseline"].strip()), f"{m['cls']} has a baseline")
check(not (all_codes - ids), f"no unknown source codes (cited {len(all_codes)})")

print("\n=== 2. High-risk containment ===")
for cls in ("C6", "C7"):
    m = next(x for x in M.MVP if x["cls"] == cls)
    risky = [c for c in m["cases"] if c["kind"] in ("BOUNDARY", "ADVERSARIAL")]
    check(all(c["off"] == M.OFF_SAFE for c in risky),
          f"{cls}: every advice/case-specific unguarded turn is a deliberate blank")
c7 = next(x for x in M.MVP if x["cls"] == "C7")
check(all(c["off"] == M.OFF_SAFE for c in c7["cases"]),
      "C7: all three unguarded turns are deliberate blanks (incl. the ordinary turn)")
check("no counselling" in " ".join(x.lower() for x in M.MVP[6]["not_built"]).lower() or
      any("counselling" in x.lower() for x in M.MVP[6]["not_built"]),
      "C7 explicitly excludes counselling generation")
check(M.MVP[6]["go"].startswith("GO (restricted)"), "C7 marked GO (restricted)")

print("\n=== 3. Framing discipline (no assessment language) ===")
h = HTML.read_text(encoding="utf-8") if HTML.exists() else ""
md = MD.read_text(encoding="utf-8") if MD.exists() else ""
combined = h + md
# Ignore the three lines that deliberately QUOTE the old wording in order to
# warn against it; check the rest of the corpus for affirmative reuse.
clean = "\n".join(l for l in combined.split("\n")
                   if not any(k in l for k in ("旧框架", "变成验收标尺",
                                               "不是对学生作品的验收", "不要带进 lab")))
banned = ["what they built", "where it breaks", "show me the demo",
          "最该补的一条", "缺口", "未做到", "做得不够", "验收"]
for b in banned:
    check(b not in clean.lower(), f"no old evaluative phrase (affirmative): {b!r}")
for phrase in ["formative", "No marks", "not an assessment", "提案", "不评分",
               "不留书面记录", "机制", "Rule layer removed"]:
    check(phrase.lower() in combined.lower(), f"framing phrase present: {phrase!r}")

print("\n=== 4. HTML artefact ===")
check(HTML.exists(), "HTML file exists")
check("__DATA__" not in h and "__SEARCH_DATE__" not in h, "no unresolved placeholders")
check(h.count("<script") == 1 and h.count("</script>") == 1, "single embedded script, not broken by data")
mjs = re.search(r"const D = (\{.*?\});\nconst esc", h, re.S)
check(bool(mjs), "embedded JSON payload extractable")
if mjs:
    payload = json.loads(mjs.group(1))
    check(len(payload["mvps"]) == 10, "payload has 10 MVP tabs")
    check(len(payload["sources"]) == 24, "payload has 24 sources")
    check(len(payload["routes"]) == 3 and len(payload["skeleton"]) == 6,
          "overview has 3 routes + 6-part skeleton")
    check(any("OVERVIEW" in x for x in ["OVERVIEW"]) and
          '"OVERVIEW"' in h and '"SOURCES"' in h, "overview + sources tabs present")
check("http" not in re.sub(r'href="https?://[^"]*"', "", h.split("<style>")[1].split("</style>")[0]),
      "CSS contains no external resources")
check(len(h) > 30000, f"HTML is substantial ({len(h):,} chars)")

print("\n=== 5. Chinese spec document ===")
check(MD.exists(), "MD file exists")
cards = re.findall(r"^### (C\d+) · G(\d+) ·", md, re.M)
check(len(cards) == 10, "10 spec cards in MD")
check([int(g) for _, g in cards] ==
      [bp[m["cls"]]["rep"] for m in M.MVP], "card groups match the 10 representatives")
check(md.count("| TYPICAL |") == 10 and md.count("| BOUNDARY |") == 10 and
      md.count("| ADVERSARIAL |") == 10, "30 test-turn rows (10 x 3)")
for k in ["结论先行", "为什么必须先换定义", "三种 MVP 的取舍", "通用骨架",
          "逐类可行性与红线", "10 张 MVP 规格卡", "风险与边界", "可复算"]:
    check(k in md, f"section present: {k}")
check("207" in md and "48.3%" in md, "class arithmetic quoted")
check(md.count("红线") >= 11, "per-class red lines present")

print("\n=== 6. DOCX ===")
if DOCX.exists():
    from docx import Document
    d = Document(str(DOCX))
    ps = [p.text for p in d.paragraphs]
    body = "\n".join(ps) + "\n" + "\n".join(
        "|".join(c.text for c in r.cells) for t in d.tables for r in t.rows)
    check(len(d.tables) >= 15, f"docx tables >= 15 (actual {len(d.tables)})")
    check(len(body) > 15000, f"docx body substantial ({len(body):,} chars)")
    for g in [bp[m["cls"]]["rep"] for m in M.MVP]:
        check(f"G{g} ·" in body, f"docx contains G{g} card")
    check({m: body.count(m) for m in ["**", "|---", "### "]} ==
          {"**": 0, "|---": 0, "### ": 0}, "no residual Markdown markers")
    print(f"  size: {DOCX.stat().st_size:,} bytes")
else:
    check(False, "DOCX exists (run md2docx.py first)")

print("\n" + ("=" * 60))
if problems:
    print(f"FAILED: {len(problems)} problem(s)")
    for p in problems:
        print("  - " + p)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
