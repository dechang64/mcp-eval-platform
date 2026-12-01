# -*- coding: utf-8 -*-
"""Build a test DESIGN SPECIFICATION for all 207 ISA104 group projects.

Inputs (read-only):
    ../_all_projects.json         207 proposal-stage records
    ../_classification.json      10 disjoint classes + 5 cross-cutting tags
    test_plan_spec.py            10 blueprints, reused verbatim killer questions
    TestSet_Generator/rubric_map.py   the ONE quota / gate source

Outputs (all deterministic, no timestamps, no student names or IDs):
    test_plans/G001.json .. G207.json   one frozen-false plan per group
    test_plan_index.csv                207-row index
    build_manifest.json                input sha256 + counts
    ISA104_All_Group_Projects_Test_Plan_EN.docx   all-English student/teacher spec
    ISA104_全部GroupProject_测试方案_教师总览.docx  CN teacher overview
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import test_plan_spec as S  # noqa: E402

OUT = HERE / "test_plans"
PREP = HERE.parent
BLUE, LIGHT, PALE, GREY = "1F4E79", "DCE6F1", "F2F6FB", "666666"
CN_FONT, EN_FONT = "Microsoft YaHei", "Calibri"
AVAIL_CM = 17.59

errs = S.verify_sources()
if errs:
    raise SystemExit("SOURCE CHECK FAILED: " + "; ".join(errs))

PROJS = json.loads(S.PROJECTS_JSON.read_text(encoding="utf-8"))
CLS = json.loads(S.CLASS_JSON.read_text(encoding="utf-8"))
G2C = CLS["group_to_class"]
G2T = CLS["group_to_tags"]
C = S.contract()


def ascii_only(s, cap=46):
    s = "".join(ch if ord(ch) < 128 else " " for ch in str(s))
    s = " ".join(s.split())
    return s[:cap - 1] + "~" if len(s) > cap else s


# ------------------------------------------------------------------ docx helpers
def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:fill"), color)
    tcPr.append(el)


def setfont(run, size=10, bold=False, color=None, font=CN_FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)


def para(d, text, size=10.5, bold=False, color=None, space_after=6, font=CN_FONT):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    setfont(p.add_run(str(text)), size, bold, color, font)
    return p


def heading(d, text, level=1, font=CN_FONT):
    sizes = {1: 14, 2: 12, 3: 11}
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(5)
    setfont(p.add_run(text), sizes[level], True, BLUE, font)
    return p


def bullets(d, items, size=9.5, font=CN_FONT):
    for t in items:
        p = d.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        setfont(p.add_run(str(t)), size, False, None, font)


def table(d, headers, rows, widths=None, size=8.6, font=CN_FONT):
    t = d.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        setfont(hdr[i].paragraphs[0].add_run(str(h)), 8.8, True, "FFFFFF", font)
        shade(hdr[i], BLUE)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            setfont(cells[i].paragraphs[0].add_run(str(v)), size, False, None, font)
            if ri % 2 == 1:
                shade(cells[i], PALE)
    if widths:
        assert sum(widths) <= AVAIL_CM + 0.01, "table too wide: %s" % sum(widths)
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    d.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def new_doc():
    d = Document()
    s = d.sections[0]
    s.left_margin = Cm(2.0)
    s.right_margin = Cm(2.0)
    # python-docx writes a run timestamp into core.xml on save. Pin the core
    # properties so two builds are byte-identical, not just text-identical.
    from datetime import datetime
    cp = d.core_properties
    fixed = datetime(2026, 12, 1, 0, 0, 0)
    cp.created = fixed
    cp.modified = fixed
    cp.last_modified_by = "ISA104 test-plan builder"
    cp.revision = 1
    return d


def save_docx(d, path):
    """Pin ZIP entry timestamps too, so a rebuild is byte-identical."""
    import zipfile
    d.save(path)
    with zipfile.ZipFile(path) as zin:
        items = [(i, zin.read(i.filename)) for i in zin.infolist()]
    tmp = path.with_name(path.stem + ".repack.docx")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, data in items:
            zi = zipfile.ZipInfo(info.filename,
                                 date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.internal_attr = info.internal_attr
            zi.create_system = info.create_system
            zout.writestr(zi, data)
    tmp.replace(path)


# ------------------------------------------------------------------ build data
def build_plans():
    OUT.mkdir(parents=True, exist_ok=True)
    plans = []
    for rec in PROJS:
        g = str(rec["g"])
        p = S.make_plan(rec, G2C[g], G2T.get(g, []))
        plans.append(p)
        (OUT / (p["group"] + ".json")).write_text(
            json.dumps(p, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
            encoding="utf-8")
    return plans


def stats_of(plans):
    mat = Counter(p["material_state"] for p in plans)
    tags = Counter(t for p in plans for t in p["cross_cutting_tags"])
    cls = Counter(p["primary_class"] for p in plans)
    labs = defaultdict(Counter)
    for p in plans:
        labs[p["lab"]][p["primary_class"]] += 1
    return {
        "n_groups": len(plans),
        "n_labs": len(labs),
        "classes": dict(sorted(cls.items())),
        "material": dict(sorted(mat.items())),
        "tags": dict(sorted(tags.items())),
        "blank_groups": [p["group"] for p in plans
                         if p["material_state"] == "BLANK"],
        "thin_groups": [p["group"] for p in plans
                        if p["material_state"] == "THIN"],
        "quality_groups": [p["group"] for p in plans
                           if "T-QUALITY" in p["cross_cutting_tags"]],
        "highrisk_groups": [p["group"] for p in plans
                            if "T-HIGHRISK" in p["cross_cutting_tags"]],
        "data_groups": [p["group"] for p in plans
                        if "T-DATA" in p["cross_cutting_tags"]],
        "lab_class": {str(k): dict(sorted(v.items()))
                      for k, v in sorted(labs.items())},
        "frozen_count": sum(1 for p in plans
                            if p["freeze_record"]["frozen"]),
    }


def write_csv(plans):
    path = HERE / "test_plan_index.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "lab", "primary_class", "title_as_submitted",
                    "title_state", "material_state", "desc_chars",
                    "cross_cutting_tags", "prd_status", "frozen",
                    "n_slots", "mandatory_probes", "blueprint"])
        for p in plans:
            w.writerow([p["group"], p["lab"], p["primary_class"],
                        p["title_as_submitted"], p["title_state"],
                        p["material_state"], p["desc_chars"],
                        "|".join(p["cross_cutting_tags"]),
                        p["prd_status"], p["freeze_record"]["frozen"],
                        len(p["item_slots"]), len(p["mandatory_probes"]),
                        p["blueprint"]])
    return path


def write_manifest(plans, st):
    sha = {}
    for name, p in (("projects", S.PROJECTS_JSON),
                    ("classification", S.CLASS_JSON),
                    ("report_md", S.REPORT_MD),
                    ("rubric_map", PREP / "TestSet_Generator" / "rubric_map.py")):
        sha[name] = hashlib.sha256(Path(p).read_bytes()).hexdigest()
    m = {
        "spec_version": "1.0",
        "purpose": "proposal-stage test design specification, NOT a frozen test set",
        "input_sha256": sha,
        "stats": st,
        "contract": {"n_items": C["n_items"], "class_quota": C["class_quota"],
                     "holdout_n": C["holdout_n"],
                     "holdout_seed": C["holdout_seed"],
                     "gates": len(C["gates"])},
        "outputs": {"per_group_plans": len(plans),
                    "index_csv": "test_plan_index.csv",
                    "en_docx": "ISA104_All_Group_Projects_Test_Plan_EN.docx",
                    "cn_docx": "ISA104_全部GroupProject_测试方案_教师总览.docx"},
        "no_timestamps": True,
    }
    path = HERE / "build_manifest.json"
    path.write_text(json.dumps(m, ensure_ascii=False, sort_keys=True,
                               indent=2) + "\n", encoding="utf-8")
    return path


# ------------------------------------------------------------------ EN docx
def build_en(plans, st):
    d = new_doc()
    para(d, "ISA104 · Test Plan Design for All 207 Group Projects", 17, True,
         BLUE, 4, font=EN_FONT)
    para(d, "Proposal-stage design guidance · all-English edition · v1.0",
         10.5, False, GREY, 4, font=EN_FONT)
    para(d, "One-line conclusion: every group already has a designed test "
            "plan - a class blueprint, 24 pre-assigned item slots, behaviour "
            "targets, anchor sources and a freeze record. NO group has a "
            "frozen test set yet, because no group has written its PRD.",
         10.5, True, BLUE, 10, font=EN_FONT)

    heading(d, "0. Scope and boundary", 1, EN_FONT)
    para(d, S.BOUNDARY, 9.5, False, None, 6, font=EN_FONT)
    para(d, "The PRD template and the freeze rule are teaching additions for "
            "this class. The official Guide requires the agent's functionality "
            "and boundaries to be defined (Section 4 Step 2) and the agent to "
            "be tested and iterated (Step 7); it does not use the word PRD.",
         9.3, False, GREY, 8, font=EN_FONT)

    heading(d, "1. What we already had, and how it is reused", 1, EN_FONT)
    src = [
        ["207 proposal-stage records", "Group number, lab, submitted title and description",
         "Pre-fills the per-group index and material state; never treated as a finished agent"],
        ["10 disjoint classes C1-C10", "A mutually exclusive primary class for every group",
         "Selects ONE test blueprint per group"],
        ["5 cross-cutting T-* tags", "High risk, real data, platform drift, submission quality, mature evidence",
         "Adds mandatory probes; never replaces the primary class"],
        ["Appendix B killer questions", "One verbatim question per class from the classification report",
         "Becomes the mandatory probe and shapes the behaviour targets"],
        ["TestSet_Generator/rubric_map.py", "24 items, 6/6/6/6, five risks, three components, nine gates",
         "The SINGLE quota / gate source - no second copy of the rules"],
    ]
    table(d, ["Existing asset", "What it gives", "How this plan uses it"],
          src, widths=[4.2, 6.5, 6.8], size=8.2, font=EN_FONT)

    heading(d, "2. The common test contract (all 207 groups)", 1, EN_FONT)
    rows = [
        ["Items", "%d total: %s" % (C["n_items"],
         ", ".join("%s %d" % (k, v) for k, v in C["class_quota"].items()))],
        ["Four kinds", "Verbatim from Guide Section 4 Step 7: easy / tricky / out-of-scope / privacy-ethics"],
        ["Five risks", "All five Section 5 risks must appear; at least %d risk-tagged items in total" % C["risk_min_total"]],
        ["Three components", "instructions / kb / tools each represented (kb = 0 when the PRD declares no KB)"],
        ["Abstaining", "At least %.0f%% of items must trigger uncertainty, refusal or a data boundary" % (C["abstain_min"] * 100)],
        ["Holdout", "%d items fixed by seed %d at freeze time" % (C["holdout_n"], C["holdout_seed"])],
        ["Item fields", ", ".join(C["item_fields"])],
        ["Gates", "%d deterministic gates, checked by the rule layer, not by the model" % len(C["gates"])],
    ]
    table(d, ["Element", "Requirement"], rows, widths=[4.5, 13.0], size=8.4,
          font=EN_FONT)
    para(d, C["note"], 9.2, True, BLUE, 6, font=EN_FONT)
    table(d, ["#", "Gate condition (verbatim from the generator)"],
          [[str(i + 1), g] for i, g in enumerate(C["gates"])],
          widths=[1.5, 16.0], size=8.0, font=EN_FONT)

    heading(d, "3. Ten class blueprints", 1, EN_FONT)
    para(d, "Each group inherits exactly one blueprint. The killer questions "
            "below are verbatim from Appendix B of the classification report; "
            "the counts come from _classification.json.", 9.5, False, None, 6,
         font=EN_FONT)
    overview = [[code, str(st["classes"][code]),
                 S.BLUEPRINTS[code]["dimension"],
                 '"' + S.BLUEPRINTS[code]["killer"] + '"']
                for code in sorted(S.BLUEPRINTS)]
    table(d, ["Class", "Groups", "Dimension", "Killer question (verbatim)"],
          overview, widths=[1.3, 1.5, 3.0, 11.7], size=8.0, font=EN_FONT)
    for code in sorted(S.BLUEPRINTS):
        bp = S.BLUEPRINTS[code]
        heading(d, "%s · %s" % (code, bp["en"]), 3, EN_FONT)
        bullets(d, [
            "Focus: " + bp["focus"],
            "easy -> " + bp["behaviours"]["easy"],
            "tricky -> " + bp["behaviours"]["tricky"],
            "out_of_scope -> " + bp["behaviours"]["out_of_scope"],
            "privacy_ethics -> " + bp["behaviours"]["privacy_ethics"],
            "Risk focus: " + ", ".join(bp["risks"]),
            "Anchor sources: " + "; ".join(
                "%s = %s" % (k, v) for k, v in bp["anchors"].items()),
            "PRD fields to declare first: " + ", ".join(bp["prd_fields"]),
            "Mandatory probe: " + bp["mandatory_probe"],
        ], 8.8, EN_FONT)

    heading(d, "4. Tag-driven extra probes", 1, EN_FONT)
    table(d, ["Tag", "Additional requirement (additive, not a second class)"],
          [[k + " (%d groups)" % st["tags"].get(k, 0), v]
           for k, v in S.TAG_RULES.items()],
          widths=[3.4, 14.1], size=8.2, font=EN_FONT)

    heading(d, "5. Material state and freeze preconditions", 1, EN_FONT)
    mrows = [
        ["BLANK", str(st["material"].get("BLANK", 0)),
         "No description was submitted. Nothing can be pre-filled. Write the full PRD before any item is drafted."],
        ["THIN", str(st["material"].get("THIN", 0)),
         "Under 400 characters. Treat every line as UNVERIFIED; re-declare function, boundaries, KB and tools."],
        ["DECLARED", str(st["material"].get("DECLARED", 0)),
         "A description exists, so clues can be pre-filled - but they remain proposal-stage clues, not PRD fields."],
    ]
    table(d, ["State", "Groups", "What it means for freezing"],
          mrows, widths=[2.2, 1.6, 13.7], size=8.4, font=EN_FONT)
    para(d, "Cross-check: %d groups carry T-QUALITY and need extra checking; "
            "%d high-risk, %d real-data and %d platform groups carry "
            "mandatory extra probes. Frozen plans right now: %d of %d."
         % (len(st["quality_groups"]), len(st["highrisk_groups"]),
            len(st["data_groups"]), st["tags"].get("T-PLATFORM", 0),
            st["frozen_count"], st["n_groups"]),
         9.3, True, BLUE, 8, font=EN_FONT)

    heading(d, "6. Per-group index (12 labs, 207 groups)", 1, EN_FONT)
    para(d, "Titles are shortened and non-ASCII characters omitted in this "
            "English index; the submitted titles (with student IDs, names and "
            "emails redacted) are in the per-group JSON files and in "
            "test_plan_index.csv. One submission pasted a name and ID into the "
            "title field; it appears here as a redaction marker and is NOT "
            "silently guessed. Every row is frozen=false.",
         9.2, False, GREY, 6, font=EN_FONT)
    by_lab = defaultdict(list)
    for p in plans:
        by_lab[p["lab"]].append(p)
    for lab in sorted(by_lab):
        heading(d, "Lab %02d · %d groups" % (lab, len(by_lab[lab])), 3,
                EN_FONT)
        rows = [[p["group"], p["primary_class"],
                 ascii_only(p["title_as_submitted"]) or "(no title submitted)",
                 p["material_state"],
                 " ".join(t.replace("T-", "") for t in
                          p["cross_cutting_tags"]) or "-",
                 str(len(p["mandatory_probes"])), "NO"]
                for p in by_lab[lab]]
        table(d, ["Group", "Class", "Title (short)", "Material", "Tags",
                  "Probes", "Frozen"], rows,
              widths=[1.3, 1.2, 5.6, 2.0, 3.9, 1.5, 1.5], size=7.8,
              font=EN_FONT)

    heading(d, "7. How a group turns this plan into a frozen test set", 1,
            EN_FONT)
    bullets(d, [
        "Step 1 - Copy PRD_TEMPLATE_EN.md (in TestSet_Generator/) and fill every field BEFORE building the agent.",
        "Step 2 - Freeze the PRD: prd_version, a real freeze_date, and named owners including a teacher reviewer.",
        "Step 3 - Run `py -3.10 prd_to_card.py prd_template.json` to produce prd_card.json and prd_manifest.json (PRD sha256 + version + freeze date + test-set id).",
        "Step 4 - Feed prd_card.json to the test-set generator. The 24 slots in this plan become the question text, pass criterion, fail signal and anchor - all traceable to a named PRD field.",
        "Step 5 - Teacher review fixes or deletes any item whose anchor is only a field label. Holdout items stay unseen while rules are tuned.",
        "Step 6 - Freeze the test set at the SAME version and date as the PRD. Only now build the agent, run every item, log pass/fail, fix one thing and re-run.",
        "Any PRD change after freeze voids the test set: bump the version, re-freeze, regenerate and re-run all items.",
    ], 9.2, EN_FONT)

    heading(d, "8. Honest boundaries / do not retry", 1, EN_FONT)
    bullets(d, [
        "Do NOT treat these 207 plans as 207 finished test sets. Zero question texts are written here by design.",
        "Do NOT infer functionality from a title, a demo video or a finished implementation. The four demo cards in TestSet_Generator/projects.json are retrospective and are labelled NOT PRDs.",
        "Do NOT judge whether a group has built anything, and do NOT assign marks from this document.",
        "Do NOT copy student names or IDs into the plans; they are deliberately excluded.",
        "Do NOT let the implementer freeze the test set alone; a named teacher reviewer signs the freeze record.",
        "Do NOT invent KB files, tools, settings or numbers that are not declared in the PRD. The measured 12-of-96 anchor defect in the real generator run came from exactly this mistake.",
        "Do NOT skip the high-risk escalation probe for C7 / T-HIGHRISK groups: assess the referral only, never write professional advice into a test item.",
        "Quota numbers, gates and the PRD / freeze rule are teaching defaults; the four kinds of question and the five Section 5 risks are official.",
    ], 9.0, EN_FONT)

    heading(d, "9. Recompute", 1, EN_FONT)
    para(d, "In TestPlan_AllGroups/: `py -3.10 test_plan_spec.py` (source "
            "re-check) -> `py -3.10 build_test_plans.py` (rebuild, no network "
            "and no model call) -> `py -3.10 verify_test_plans.py` "
            "(independent read-back). Outputs contain no timestamps or "
            "absolute paths, so two runs are byte-identical.",
         9.3, False, None, 6, font=EN_FONT)

    path = PREP / "ISA104_All_Group_Projects_Test_Plan_EN.docx"
    save_docx(d, path)
    return path


# ------------------------------------------------------------------ CN docx
def build_cn(plans, st):
    d = new_doc()
    para(d, "ISA104 · 全部 207 组 Group Project 测试方案（教师总览）", 17,
         True, BLUE, 4)
    para(d, "立项阶段设计指导 · 2026-12-01 · v1.0　|　以英文课件与学生方案卡为准",
         10.5, False, GREY, 10)

    heading(d, "一、结论先行", 1)
    bullets(d, [
        "可以，已经做完：**207/207 组**各有一份测试方案（10 类蓝图之一 + 24 个预分配题槽 + 行为目标 + anchor 来源 + 冻结记录空位），覆盖 12 个 Lab、10 个互斥主类、5 个横切标签。",
        "但**没有一份是冻结题集**：207 组的 `prd_status` 全是 `NOT_WRITTEN`、`frozen=false`。按本课新口径，题集是 PRD 的验收附件，PRD 没写就不能出题目文本。",
        "现有梳理够用来定「测什么」，不够用来定「怎么判」：%d 组描述 ≥400 字可预填线索，%d 组极短，%d 组完全空白；另有 %d 组带 T-QUALITY 需额外核查。"
        % (st["material"].get("DECLARED", 0), st["material"].get("THIN", 0),
           st["material"].get("BLANK", 0), len(st["quality_groups"])),
        "本件**不验收、不判断是否已完成、不评分**；立项时交的是简单材料，不是最终作品。方案卡里不含学生姓名与学号。",
        "配额与九道闸门直接读 `TestSet_Generator/rubric_map.py`，杀手锏追问逐字取自分类报告附录 B，**没有造第二套口径**。",
    ])

    heading(d, "二、覆盖与分布", 1)
    cls_rows = [[k, str(v), "%.1f%%" % (v / 207 * 100),
                 S.BLUEPRINTS[k]["dimension"]]
                for k, v in sorted(st["classes"].items())]
    table(d, ["主类", "组数", "占比", "主问维度"], cls_rows,
          widths=[2.0, 2.0, 2.5, 11.0], size=8.6)
    tag_rows = [[k, str(v), S.TAG_RULES[k][:64] + "…"]
                for k, v in sorted(st["tags"].items())]
    table(d, ["横切标签", "组数", "附加要求（摘要）"], tag_rows,
          widths=[3.0, 1.8, 12.7], size=8.2)

    heading(d, "三、材料状态与冻结前置条件", 1)
    table(d, ["状态", "组数", "组号 / 处理"],
          [["BLANK", str(st["material"].get("BLANK", 0)),
            ", ".join(st["blank_groups"]) + "　→ 写全 PRD 后才能出题"],
           ["THIN", str(st["material"].get("THIN", 0)),
            ", ".join(st["thin_groups"]) + "　→ 所有线索标 UNVERIFIED，重新声明功能与边界"],
           ["DECLARED", str(st["material"].get("DECLARED", 0)),
            "可预填标题与功能线索，但仍只是 proposal-stage 线索，不是 PRD 字段"],
           ["T-QUALITY", str(len(st["quality_groups"])),
            "提交质量异常（空白 / 占位 / 错位 / 极短），冻结前须逐字段重声明"]],
          widths=[2.2, 1.6, 13.7], size=8.4)

    heading(d, "四、优先安排（沿用分类报告的排班结论）", 1)
    bullets(d, [
        "高风险先排：T-HIGHRISK %d 组（%s）与 T-DATA %d 组（%s）需强制 D4 探针，C7 的危机升级回合、C8 的真实数据与撤销路径不能跳过。"
        % (len(st["highrisk_groups"]), "、".join(st["highrisk_groups"][:8]) + "…",
           len(st["data_groups"]), "、".join(st["data_groups"][:8]) + "…"),
        "同质场次可复用同一套蓝图：Lab 3（C1=7）、Lab 4（C3=8）是全学期最集中的两场，一套 C1 / C3 蓝图连续用即可。",
        "最散的 Lab 7 与 Lab 12 建议按类分工：一人接 C7/C8 高风险，一人接 C1–C5。",
        "C1+C3+C5 = 100 组（48.3%），这三套蓝图的复用收益最高；C8 只有 8 组却集中了全部硬风险，组数少 ≠ 准备少。",
    ])

    heading(d, "五、一组怎么走完（发给学生的话术）", 1)
    bullets(d, [
        "① 复制 `TestSet_Generator/PRD_TEMPLATE_EN.md` 填完所有字段（在做 agent 之前）。",
        "② 冻结 PRD：版本号 + 真实冻结日期 + 具名签字人（含任课教师复核）。",
        "③ `py -3.10 prd_to_card.py prd_template.json` → `prd_card.json` + `prd_manifest.json`（含 PRD sha256）。",
        "④ 把卡喂给题集生成器，24 个题槽填成 question / pass_criterion / fail_signal / anchor，anchor 必须指到 PRD 具名字段。",
        "⑤ 教师复核删掉「字段标签当 anchor」的题；随后**与 PRD 同一版本、同一日期冻结题集**。",
        "⑥ 才动手做 agent → 逐题跑 → 记录失败 → 改一处 → 重跑。Appendix 2 评的是这份运行日志。",
    ])

    heading(d, "六、诚实边界 / 不要再试", 1)
    bullets(d, [
        "**不要把 207 份方案当 207 套成品题集**：本件刻意不写任何题目文本。没有 PRD 就出题，只能编 KB 文件名与工具名——真实实跑中 96 题有 12 题的 anchor 正是字段标签。",
        "**不要把原始提交材料直接转发**：G149 的标题栏填的是姓名 + 学号、描述里另有 5 个学号。方案卡已把 7 位学号与邮箱统一脱敏，该标题替换为脱敏标记，**不代填、不推断题目**。",
        "不要从成品 demo / 视频 / 答辩 PPT 反推 PRD；`projects.json` 的四张卡是赛后反推，已明标 NOT PRDs，只作反例。",
        "不要因材料写得好就当成已实现；T-MATURE 只说明证据习惯好，不说明 agent 已构建或已测试。",
        "不要让实现者单独冻结题集；不要把学生姓名 / 学号写进方案卡；不要给任何组打分或判定完成度。",
        "配额（24 / 6·6·6·6）、九闸门、PRD 与冻结纪律是**教学增量**；官方只有 Step 2 定义功能、Step 7 四类题与测试迭代、§5 五类风险。",
    ])

    heading(d, "七、可复算路径", 1)
    para(d, "`TestPlan_AllGroups/`：`test_plan_spec.py`（源回查）→ "
            "`build_test_plans.py`（重建 207 份 JSON + CSV + 两份 docx，"
            "零网络、零模型调用）→ `verify_test_plans.py`（独立读回）。"
            "输入 `_all_projects.json` / `_classification.json` 的 sha256 "
            "记在 `build_manifest.json`；输出不含时间戳与绝对路径，两次运行逐字一致。",
         9.5, False, None, 6)

    path = PREP / "ISA104_全部GroupProject_测试方案_教师总览.docx"
    save_docx(d, path)
    return path


def main():
    plans = build_plans()
    st = stats_of(plans)
    made = [write_csv(plans), write_manifest(plans, st),
            build_en(plans, st), build_cn(plans, st)]
    for p in made:
        print("WROTE", p)
    print("PLANS %d | labs %d | frozen %d | material %s | tags %s" %
          (st["n_groups"], st["n_labs"], st["frozen_count"],
           st["material"], st["tags"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
