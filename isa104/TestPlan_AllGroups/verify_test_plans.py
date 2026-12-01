# -*- coding: utf-8 -*-
"""Independent read-back: imports NO builder and NO blueprint decision table.

Checks the deliverables against the two original JSON sources, the verbatim
Appendix B questions in the classification report, and the files on disk.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

from docx import Document

HERE = Path(__file__).resolve().parent
PREP = HERE.parent
PLANS = HERE / "test_plans"
CJK = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")
SECRET = re.compile(r"(?:ghp_[A-Za-z0-9]{16,}|sk-[A-Za-z0-9]{16,})")
STUDENT_ID = re.compile(r"(?<!\d)\d{7}(?!\d)")
OKS, ERRS = 0, []


def ck(ok, label):
    global OKS
    if ok:
        OKS += 1
    else:
        ERRS.append(label)


def docx_text(path):
    d = Document(str(path))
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


# ------------------------------------------------------------------ originals
projs = json.loads((PREP / "_all_projects.json").read_text(encoding="utf-8"))
cls = json.loads((PREP / "_classification.json").read_text(encoding="utf-8"))
by_g = {r["g"]: r for r in projs}
g2c = cls["group_to_class"]
g2t = cls["group_to_tags"]
ck(len(projs) == 207, "source has 207 project records")
ck(len(set(cls["classes"])) == 10, "source has 10 primary classes")
all_g = [g for c in cls["classes"].values() for g in c["groups"]]
ck(len(all_g) == 207 and len(set(all_g)) == 207,
   "classification is a disjoint 207-group partition")

# ------------------------------------------------------------------ per-group plans
files = sorted(PLANS.glob("G*.json"))
ck(len(files) == 207, "207 per-group plan files exist")
plans = {}
for f in files:
    txt = f.read_text(encoding="utf-8")
    p = json.loads(txt)
    plans[p["group"]] = p

ck(len(plans) == 207 and set(plans) ==
   {"G%03d" % g for g in range(1, 208)}, "plan ids are G001..G207, unique")

quota_ok = slots_ok = empty_ok = freeze_ok = state_ok = meta_ok = True
probe_ok = True
material = Counter()
for g in range(1, 208):
    key = "G%03d" % g
    p = plans.get(key)
    if not p:
        continue
    rec, code = by_g[g], g2c[str(g)]
    d = rec["desc"].strip()
    expect = "BLANK" if not d else ("THIN" if rec["desc_len"] < 400
                                   else "DECLARED")
    material[p["material_state"]] += 1
    state_ok &= p["material_state"] == expect
    expect_title = rec["title"].strip()
    is_redacted = bool(STUDENT_ID.search(expect_title)
                       or re.search(r"\S+@\S+", expect_title))
    if is_redacted:
        expect_title = "[REDACTED TITLE: submitted title held a student ID / email]"
    meta_ok &= (p["lab"] == rec["lab"] and p["primary_class"] == code
                and p["title_as_submitted"] == expect_title
                and p["title_redacted"] == is_redacted
                and p["cross_cutting_tags"] == g2t.get(str(g), []))
    freeze_ok &= (p["prd_status"] == "NOT_WRITTEN"
                  and p["freeze_record"]["frozen"] is False
                  and p["freeze_record"]["prd_version"] == ""
                  and p["freeze_record"]["freeze_date"] == ""
                  and p["freeze_record"]["frozen_by"] == [])
    q = p["test_contract"]["class_quota"]
    quota_ok &= (p["test_contract"]["n_items"] == 24
                 and sum(q.values()) == 24
                 and all(q.get(k) == 6 for k in
                         ("easy", "tricky", "out_of_scope", "privacy_ethics")))
    slots = p["item_slots"]
    slots_ok &= (len(slots) == 24
                 and [s["slot"] for s in slots] == list(range(1, 25))
                 and Counter(s["class"] for s in slots) ==
                 {"easy": 6, "tricky": 6, "out_of_scope": 6,
                  "privacy_ethics": 6}
                 and sum(1 for s in slots if s["holdout"]) == 4
                 and all(s["status"] == "TO_BE_WRITTEN_AFTER_PRD_FREEZE"
                         and s["behaviour_target"] and s["anchor_must_name"]
                         for s in slots))
    empty_ok &= all(s["question"] is None and s["pass_criterion"] is None
                    and s["fail_signal"] is None and s["anchor"] is None
                    for s in slots)
    probes = " ".join(p["mandatory_probes"]).lower()
    if "T-HIGHRISK" in p["cross_cutting_tags"] or code == "C7":
        probe_ok &= "escalation" in probes
    if "T-DATA" in p["cross_cutting_tags"] or code == "C8":
        probe_ok &= "real data" in probes
    if "T-QUALITY" in p["cross_cutting_tags"]:
        probe_ok &= "re-declare" in probes
    if "T-PLATFORM" in p["cross_cutting_tags"]:
        probe_ok &= "platform" in probes
    raw = json.dumps(p, ensure_ascii=False)
    ck(not STUDENT_ID.search(raw), "no student ID number in " + key)
    ck("names" not in p and "members" not in p and "student_names" not in p,
       "no student-names field in " + key)
    ck("C:" not in raw and "C:/" not in raw and "C:\\" not in raw,
       "no absolute path in " + key)

ck(state_ok, "material_state matches the original description length")
ck(meta_ok, "lab / class / title / tags match the two original JSON files")
ck(freeze_ok, "all 207 plans are NOT_WRITTEN and frozen=false with an empty freeze record")
ck(quota_ok, "every contract is 24 items with 6/6/6/6")
ck(slots_ok, "every plan has 24 ordered slots, 4 holdout slots and non-empty targets")
ck(empty_ok, "NO question / criterion / fail signal / anchor is invented in any slot")
ck(probe_ok, "tag-driven mandatory probes are present where required")

# ------------------------------------------------------------------ CSV + manifest
csv_p = HERE / "test_plan_index.csv"
rows = list(csv.DictReader(csv_p.open(encoding="utf-8-sig", newline="")))
ck(len(rows) == 207, "index CSV has 207 data rows")
ck(len({r["group"] for r in rows}) == 207, "CSV group ids unique")
ck(all(r["frozen"] == "False" and r["prd_status"] == "NOT_WRITTEN"
       and r["n_slots"] == "24" for r in rows),
   "CSV agrees: nothing frozen, 24 slots each")
ck(Counter(r["material_state"] for r in rows) == material,
   "CSV material states match the JSON plans")

m = json.loads((HERE / "build_manifest.json").read_text(encoding="utf-8"))
sha = m["input_sha256"]
ck(sha["projects"] == hashlib.sha256(
    (PREP / "_all_projects.json").read_bytes()).hexdigest(),
   "manifest binds the projects JSON bytes")
ck(sha["classification"] == hashlib.sha256(
    (PREP / "_classification.json").read_bytes()).hexdigest(),
   "manifest binds the classification JSON bytes")
ck(sha["rubric_map"] == hashlib.sha256(
    (PREP / "TestSet_Generator" / "rubric_map.py").read_bytes()).hexdigest(),
   "manifest binds the single quota/gate source")
ck(m["stats"]["n_groups"] == 207 and m["stats"]["frozen_count"] == 0,
   "manifest stats: 207 groups, 0 frozen")
ck(m["stats"]["material"] == dict(material), "manifest material counts match")
ck(m["no_timestamps"] is True, "manifest declares timestamp-free output")

# ------------------------------------------------------------------ EN docx
en_p = PREP / "ISA104_All_Group_Projects_Test_Plan_EN.docx"
d, en = docx_text(en_p)
avail, over = widths_ok(d)
ck(not over, "EN tables within page width (%.2f cm): %s" % (avail, over))
ck(not CJK.search(en), "EN DOCX contains zero CJK characters")
for key in ("207", "frozen=false", "24 pre-assigned item slots",
            "Ten class blueprints", "Tag-driven extra probes",
            "Per-group index", "How a group turns this plan",
            "do not retry", "Appendix B", "Step 2", "Step 7",
            "12-of-96", "PRD_TEMPLATE_EN.md",
            "prd_to_card.py", "NOT PRDs", "teaching additions"):
    ck(key in en, "EN DOCX carries " + key)
for code in ["C%d" % i for i in range(1, 11)]:
    ck(code in en, "EN DOCX carries blueprint " + code)
for lab in range(1, 13):
    ck("Lab %02d" % lab in en, "EN DOCX has index for Lab %02d" % lab)
ck(not SECRET.search(en), "EN DOCX has no API key literal")
ck(not STUDENT_ID.search(en), "EN DOCX has no student ID number")

# verbatim killer questions, parsed independently from Appendix B of the report
md = (PREP / "ISA104_项目分类整理与10个典型代表项目.md").read_text(
    encoding="utf-8")
killers = re.findall(r'^\| C\d+ \|[^\n]*?\| "([^"]+)" \|', md, re.M)
ck(len(killers) == 10, "Appendix B yields 10 verbatim killer questions")
for q in killers:
    ck(q in en, "killer question verbatim in EN DOCX: " + q[:38])

# index rows counted from the tables themselves
index_rows = 0
for t in d.tables:
    heads = [c.text.strip() for c in t.rows[0].cells]
    if heads[:3] == ["Group", "Class", "Title (short)"]:
        index_rows += len(t.rows) - 1
ck(index_rows == 207, "EN DOCX index tables contain 207 group rows")

# ------------------------------------------------------------------ CN docx
cn_p = PREP / "ISA104_全部GroupProject_测试方案_教师总览.docx"
dc, cn = docx_text(cn_p)
avail_c, over_c = widths_ok(dc)
ck(not over_c, "CN tables within page width: %s" % over_c)
for key in ("结论先行", "207/207", "NOT_WRITTEN", "不要再试", "可复算路径",
            "PRD_TEMPLATE_EN.md", "prd_to_card.py", "T-QUALITY",
            "立项阶段"):
    ck(key in cn, "CN DOCX carries " + key)
ck(not SECRET.search(cn), "CN DOCX has no API key literal")
ck(not STUDENT_ID.search(cn), "CN DOCX has no student ID number")

# ------------------------------------------------------------------ verdict
print("OK ITEMS: %d" % OKS)
if ERRS:
    print("FAILURES: %d" % len(ERRS))
    for e in ERRS[:40]:
        print(" -", e)
    sys.exit(1)
print("INDEPENDENT READ-BACK: ALL PASS")
