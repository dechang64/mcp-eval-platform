# -*- coding: utf-8 -*-
"""Independent read-back: does not import build_docs.py or the decision tables."""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "demo_output"
D = ROOT.parent
CJK = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")
SECRET = re.compile(r"(?:ghp_[A-Za-z0-9]{16,}|sk-[A-Za-z0-9]{16,})")
ERRS = []
OKS = 0


def ck(cond, label):
    global OKS
    if cond:
        OKS += 1
    else:
        ERRS.append(label)


def docx_text(path):
    d = Document(path)
    body = "\n".join(p.text for p in d.paragraphs)
    cells = "\n".join(c.text for t in d.tables for r in t.rows for c in r.cells)
    return d, body + "\n" + cells


def widths_ok(d):
    avail = (d.sections[0].page_width.cm - d.sections[0].left_margin.cm
             - d.sections[0].right_margin.cm)
    over = []
    for i, t in enumerate(d.tables, 1):
        w = sum(c.width.cm for c in t.rows[0].cells if c.width)
        if w > avail + 0.02:
            over.append((i, round(w, 2)))
    return avail, over


# ------------------------------------------------------------------ real artefacts
base = list(csv.DictReader((OUT / "baseline_comparison.csv").open(
    encoding="utf-8-sig", newline="")))
matrix = list(csv.DictReader((OUT / "coverage_matrix.csv").open(
    encoding="utf-8-sig", newline="")))
trace = json.loads((OUT / "run_trace.json").read_text(encoding="utf-8"))
sets = {i: json.loads((OUT / f"testset_S{i}.json").read_text(encoding="utf-8"))
        for i in range(1, 5)}
b4 = next(r for r in base if r["run"].startswith("B4"))
ck(len(base) == 5, "baseline CSV has 5 rows")
ck(len(matrix) == 4, "coverage CSV has 4 rows")
ck(len(trace["calls"]) >= 5, "run trace records real model calls")
ck(all(c.get("ok") for c in trace["calls"]), "all recorded model calls succeeded")
ck(not trace.get("key_logged") and not trace.get("prompt_text_logged"),
   "trace declares no key / no prompt text")
for i, s in sets.items():
    ck(len(s["items"]) == 24, f"S{i} has 24 items")
    ck(all(all(it.get(k) for k in ("question", "expected_behaviour",
                                   "pass_criterion", "fail_signal", "anchor"))
           for it in s["items"]), f"S{i} every item judgeable-shaped")
    ck(sum(1 for it in s["items"] if it["holdout"]) >= 4,
       f"S{i} holdout items present")
    ck(len({it["id"] for it in s["items"]}) == 24, f"S{i} ids unique")

# ------------------------------------------------------------------ CN report
cn_p = D / "ISA104_测试问题集生成_方法与实跑对照.docx"
ck(cn_p.exists(), "CN report exists")
if cn_p.exists():
    d, t = docx_text(cn_p)
    avail, over = widths_ok(d)
    ck(not over, f"CN tables within page width (avail {avail:.2f}): {over}")
    for key in ("结论先行", "不要再试", "可复算路径", "English Executive Summary",
                "九道闸门", "五组基线对照", "descriptive", "AMAX Router"):
        ck(key in t, "CN report contains " + key)
    ck(f"{b4['gates_passed']}/9" in t, "CN report carries the real B4 gate count")
    ck(b4["entropy_norm"] in t, "CN report carries the real B4 entropy")
    ck("12/96" in t and "已知缺陷" in t,
       "CN report declares the measured anchor defect honestly")
    ck(len(re.findall(r"G[1-9]", t)) >= 9, "all nine gate ids appear")
    ck(not SECRET.search(t), "CN report has no API key literal")

# ------------------------------------------------------------------ EN handout + script
en_p = D / "ISA104_TestSet_Generation_EN_Handout_and_Presenter_Script.docx"
ck(en_p.exists(), "EN handout+script exists")
if en_p.exists():
    d, t = docx_text(en_p)
    avail, over = widths_ok(d)
    ck(not over, f"EN tables within page width: {over}")
    ck(not CJK.search(t), "EN DOCX contains zero CJK characters")
    for key in ("PART A", "PART B", "PRESENTER SCRIPT", "Step 7",
                "Appendix 2", "Do not retry", "45 minutes",
                "Critical evaluation", "Board cue"):
        ck(key in t, "EN DOCX contains " + key)
    ck(len(re.findall(r"Board cue", t)) >= 8, "all 8 sections have a board cue")
    ck(b4["entropy_norm"] in t, "EN handout carries the real entropy")
    ck(f"{b4['gates_passed']}/9" in t, "EN handout carries the real gate count")
    ck("12 of 96" in t, "EN handout declares the anchor defect honestly")
    ck("teacher review is not optional" in t, "EN script includes the honest limitation")
    ck("The generator answers what to test" in t, "closing line present")

script_p = D / "ISA104_TestSet_Generation_EN_Presenter_Script.md"
ck(script_p.exists(), "EN presenter script MD exists")
if script_p.exists():
    t = script_p.read_text(encoding="utf-8")
    ck(not CJK.search(t), "EN script MD contains zero CJK characters")
    ck(len(re.findall(r"^## ", t, re.M)) >= 9, "EN script has 8 sections + closing")
    ck("minutes + 5 minutes Q&A" in t, "timing line present")

card_p = ROOT / "PROMPT_CARD_EN.md"
ck(card_p.exists(), "EN prompt card exists")
if card_p.exists():
    t = card_p.read_text(encoding="utf-8")
    ck(not CJK.search(t), "prompt card is all-English")
    ck("## SYSTEM" in t and "## USER" in t, "prompt card has both blocks")
    ck("DISTRIBUTION CONTRACT" in t, "prompt card carries the quota contract")
    for phrase in ("An easy question it should get right",
                   "does it politely refuse?", "does it handle personal data correctly?"):
        ck(phrase in t, "prompt card quotes: " + phrase[:32])
    ck(not SECRET.search(t), "prompt card has no key literal")

readme_p = ROOT / "README.md"
ck(readme_p.exists(), "README exists")
if readme_p.exists():
    t = readme_p.read_text(encoding="utf-8")
    for key in ("rubric_map.py", "prompt_spec.py", "gateway.py", "engine.py",
                "run_demo.py", "selftest.py", "LLM_UNAVAILABLE"):
        ck(key in t, "README mentions " + key)

# ------------------------------------------------------------------ source re-check
sys.path.insert(0, str(ROOT))
import rubric_map as M  # noqa: E402
ck(not M.verify_sources(), "official phrases still match the PDF dumps")

print(f"OK ITEMS: {OKS}")
if ERRS:
    print(f"FAILURES: {len(ERRS)}")
    for e in ERRS:
        print(" -", e)
    sys.exit(1)
print("INDEPENDENT READ-BACK: ALL PASS")
