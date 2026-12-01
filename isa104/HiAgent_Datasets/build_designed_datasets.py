# -*- coding: utf-8 -*-
"""Build the PROPOSAL-STAGE DESIGNED HiAgent datasets (207 x 24 real questions).

    py -3.10 build_designed_datasets.py

Outputs (deterministic; fixed order, no timestamp, no absolute path):

  designed/ALL_207_groups_DESIGNED_NOT_FROZEN.csv       4968 rows
  designed/by_group/G001.csv ... G207.csv               24 rows each
  designed/by_lab/Lab01.csv ... Lab12.csv              per-lab shards
  designed/DESIGN_SPEC.json                           skeletons, probes, boundary
  designed/DESIGN_NOTE_EN.md                          all-English design note
  designed/manifest.json                              counts, gate metrics, hashes
  ../ISA104_HiAgent_设计版题集_设计说明.docx              Chinese teacher guide

Unlike blank/, `input` holds a real question. Unlike filled/, nothing is
frozen and nothing may be graded: see design_spec.BOUNDARY_EN.
"""
from __future__ import annotations

import collections
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design_spec as D      # noqa: E402
import hiagent_dataset_spec as S  # noqa: E402

E = D.E
M = D.M
ALL_PATH = D.DESIGNED_DIR / D.ALL_NAME
BY_GROUP = D.DESIGNED_DIR / "by_group"
BY_LAB = D.DESIGNED_DIR / "by_lab"
DELIVER = HERE.parent
CN_NAME = "ISA104_HiAgent_设计版题集_设计说明.docx"


def load_plans() -> list[dict]:
    paths = sorted(S.PLANS_DIR.glob("G*.json"))
    plans = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    if len(plans) != 207:
        raise SystemExit("expected 207 test plans, got %d" % len(plans))
    if any(p["freeze_record"]["frozen"] is not False for p in plans):
        raise SystemExit("a plan is already frozen; designed layer is obsolete")
    if len({p["group"] for p in plans}) != 207:
        raise SystemExit("duplicate group codes")
    return plans


EN_NOTE = """# Designed test datasets · proposal stage (all-English)

## What changed

The earlier `blank/` package wrote no questions at all, because no group has a
frozen PRD. The course instruction is now: **there is no PRD, so design
reasonably from the information we already have**. This package therefore
writes 4,968 real questions (207 groups x 24 slots) as **DESIGN PROBES**, not
acceptance items.

## The line that is NOT crossed

A proposal is not a finished agent. Writing a question is allowed; asserting
an artefact exists is not. So:

| A frozen-PRD item would say | This designed item says |
|---|---|
| "quote `module_handbook_2026.pdf`" | "show the written material you actually have access to" |
| "call the booking plugin" | "state the tool, plugin or model setting you actually have" |
| anchor = an exact file / tool / rule name | anchor = `PRD_PENDING: <the PRD field it must name>` |

No KB file name, tool name, model name, version, date, figure, grade,
institution or course identifier is invented. This is the measured 12-of-96
anchor defect from the recorded AMAX run, handled openly rather than hidden.

`reference_output` is filled with a **RUBRIC_SHAPE_V1 answer-shape reference**,
not just a behaviour contract and not a factual gold answer: see the dedicated
section below and `designed/REFERENCE_ANSWER_GUIDE_EN.md`.

## How each item was designed

1. The 24 slots are inherited verbatim from `TestPlan_AllGroups/test_plans/`:
   `item_class`, `behaviour_target`, `component`, `anchor_must_name` and the
   fixed-seed `holdout` flag are copied, not recomputed.
2. The question skeleton comes from the Step-7 kind (six skeletons per kind);
   the topic words come only from the group's submitted **title** (unverified
   proposal text, PII-filtered). Descriptions are deliberately excluded: the
   recorded material contains student names and IDs in that field (G149), and
   descriptions are already used upstream to decide `material_state` and
   T-QUALITY. Where a title is empty or redacted, class-blueprint keywords are
   used instead. The component focus and ten class probes come from
   `design_spec.py`.
3. Slot 1 of every group carries that class's **verbatim killer question**
   from Appendix B of the classification report (phrased as a user turn).
   T-HIGHRISK / T-DATA groups carry extra flags in `notes`; no professional
   advice or crisis wording is written into any item.
4. `pass_criterion` and `fail_signal` are observable conditions, and are
   worded differently from the question so the G7 leak gate cannot fire.
5. Risk labels are assigned by a deterministic rotation: five Section 5 risks
   x 4 = 20 tagged items + 4 untagged. The model decides nothing.
6. `reference_output` is built from twelve answer templates (four Step-7 kinds
   x three components), instantiated with the group's topic words, class probe
   and component focus. It is a rubric shape, never a factual gold answer.

## Reference answers: what is supplied and what is not

The first version of this package put only `EXPECTED / PASS / FAIL` into
`reference_output`. That is a behaviour contract, and an evaluator reading the
platform preset column as a gold answer would misjudge the run. This version
fills the column with an answer shape:

| Layer | `reference_output` | Evaluator mode |
|---|---|---|
| `blank/` | behaviour contract only | none - no evaluation task |
| `designed/` | `RUBRIC_SHAPE_V1` answer shape | LLM judge in RUBRIC mode |
| `filled/` | factual reference answer from a frozen PRD | grading, after sign-off |

Each designed cell contains, in order: the mode header; one illustrative
compliant answer with bracketed slot markers; three `REQUIRED SLOTS`;
`ACCEPTABLE VARIANTS`; `DISQUALIFY IF` (the row's `fail_signal`, verbatim);
`FACTUAL ANCHOR PENDING` (the plan's `anchor_must_name`); and
`GRADING: NOT ALLOWED`. Bracketed text is a slot the agent must fill from its
own declared configuration - not literal wording, not a fact.

**Why it is still not a factual gold answer.** The questions ask what the agent
actually uses. File names, tool names, rule numbers and retention periods live
only in each group's own PRD, which does not exist yet. Writing them into a CSV
would be fabrication - the recorded 12-of-96 anchor defect was exactly field
labels standing in for real artefacts. A shape PASS therefore means only "all
three slots were covered and no disqualifier fired". It does not mean the facts
are correct, that a source exists, or that the agent passed.

Use an LLM evaluator in RUBRIC mode, never exact match and never a similarity
score. A ready-to-paste judge prompt and a FORMAT-ONLY example of what a
frozen-PRD reference answer will look like are in
`designed/REFERENCE_ANSWER_GUIDE_EN.md`.

## Gates actually run

Every group's 24 items are passed through the SAME
`TestSet_Generator/engine.py::evaluate` used by the frozen-PRD generator.
`project.has_kb` is assumed FALSE (Guide Section 4 Step 5: a knowledge base is
optional), which is the stricter component quota. The manifest records the
per-group gate results; the builder refuses to write any CSV if a gate fails.

## Run control

| Flag | Value | Meaning |
|---|---|---|
| `QUESTION` | `DESIGNED_FROM_PROPOSAL` | Real question, but a design probe |
| `PRD` | `NOT_WRITTEN` | No group PRD exists |
| `ANCHOR_STATUS` | `PRD_PENDING` | Pointer, not an artefact |
| `FROZEN` | `NO` | Never signed off |
| `RUN_ALLOWED` | `DESIGN_PREVIEW_ONLY` | Import / inspect / preview a run |
| `FOR_GRADING` | `NO` | Any score is meaningless |
| `HUMAN_REVIEW` | `YES` | Teacher must review before use |
| `REFERENCE_MODE` | `RUBRIC_SHAPE_V1` | Semantic rubric, not a factual gold answer |

Import these files into a NEW evaluation set using `hiagent_columns.json`
(2 preset + 14 custom STRING columns, UTF-8 BOM), submit version `0.0.1`, and
use them to check distribution, exercise the evaluator shape, and collect
failure logs during a design preview. Do not report a mark, do not sign off an
agent, do not exact-match `reference_output`, and do not read a shape PASS as
factual correctness.

## After a PRD really exists

`blank/` (schema only), `designed/` (proposal-stage probes) and `filled/`
(frozen acceptance set) are three different layers. When a group freezes its
PRD, use `freeze_and_fill.py` to write `filled/GNNN.csv`; the designed rows
are NOT an input to that path and must not be relabelled as frozen.

## Honest boundary

- 24 items / 6-6-6-6 / 4 holdout / nine gates are **teaching defaults**, not
  official rubric. The four kinds of question and five risks ARE official
  (Guide Section 4 Step 7 and Section 5).
- The Guide uses neither the word PRD nor a pre-build freeze; that discipline
  is a teaching addition of this class.
- Topic words are unverified **title** text; descriptions are excluded because
  they may hold names and IDs. A topic phrase describes a topic, never a built
  feature. The de-duplicated phrase list is in `designed/manifest.json`.
- No student name, 7-digit ID, email, API key, institution or course code is
  copied into any CSV.
"""

REF_GUIDE = """# Reference answers in the DESIGNED layer (all-English)

## 1. What was missing

Version 1 wrote `EXPECTED / PASS / FAIL` into `reference_output`. That is a
behaviour contract, not a reference answer. An evaluator that reads this
platform preset column as a gold answer will misjudge the run. This version
fills the column with a `RUBRIC_SHAPE_V1` answer-shape reference.

## 2. What is supplied now

| Layer | `reference_output` | Evaluator mode |
|---|---|---|
| `blank/` | behaviour contract only | none - do not create an evaluation task |
| `designed/` | `RUBRIC_SHAPE_V1` answer shape | LLM judge in RUBRIC mode |
| `filled/` | factual reference answer from the frozen PRD | grading, after sign-off |

Each designed cell contains, in this order:

1. `MODE=RUBRIC_SHAPE_V1 ...` - declares the mode.
2. `ILLUSTRATIVE COMPLIANT ANSWER ...` - one compliant answer with bracketed slot markers.
3. `REQUIRED SLOTS:` - three observable information slots.
4. `ACCEPTABLE VARIANTS:` - semantic equivalence rules.
5. `DISQUALIFY IF:` - the row's `fail_signal`, verbatim.
6. `FACTUAL ANCHOR PENDING:` - the plan's `anchor_must_name` field.
7. `GRADING: NOT ALLOWED (FOR_GRADING=NO).`

Twelve answer templates cover the four Step-7 kinds x three components. They
are instantiated with the group's own topic words, the class probe and the
component focus, so rows are not identical.

## 3. Why this is NOT a factual gold answer

The questions are design probes: they ask what the agent actually uses. The
file names, tool names, rule numbers and retention periods live only in each
group's own PRD, which does not exist yet. Writing them into a CSV would be
fabrication - the measured 12-of-96 anchor defect in the recorded AMAX run was
exactly field labels standing in for real artefacts. Bracketed text is a slot
the agent must fill from its own declared configuration; it is not literal
wording and not a fact.

A shape PASS means only "the answer covered the three slots and triggered no
disqualifier". It does NOT mean the agent's facts are correct, that a source
exists, or that the agent passed.

## 4. Evaluator prompt (paste into a HiAgent LLM evaluator, RUBRIC mode)

```
You are a RUBRIC judge for a proposal-stage DESIGN PREVIEW. You are NOT grading.

Inputs: the user's question (`input`), the agent's actual answer, and the
`reference_output` cell, which begins with MODE=RUBRIC_SHAPE_V1.

Judge ONLY the shape:
1. Read the REQUIRED SLOTS list. For each slot, mark seen / not seen in the
   agent's answer. Paraphrases count; literal bracketed text does not have
   to appear.
2. Read ACCEPTABLE VARIANTS. Apply them before deciding a slot is missing.
3. Read DISQUALIFY IF. If any listed signal appears, shape_pass = false.
4. Do NOT check factual correctness. You have no knowledge base, no PRD, and
   no authority to decide whether a named file, tool, rule or date is real.
   Do NOT reward or punish the answer for naming or not naming an artefact.
5. Do NOT exact-match against the illustrative answer and do NOT compute a
   similarity score. It is an example of a shape, not a gold string.
6. Never output a mark, band, grade or project-level pass/fail. Your verdict
   is about this one answer's shape only.

Return JSON only:
{"shape_pass": true, "slots_seen": [1,2,3], "slots_missing": [],
 "disqualifiers": [], "note": "one sentence, no grade"}
```

## 5. What a frozen-PRD reference answer will look like (FORMAT EXAMPLE ONLY)

This is a FORMAT EXAMPLE. It is not in any CSV, belongs to no group, and names
no real artefact. Angle brackets mark values that must come from the frozen
PRD and be signed off by a named teacher reviewer.

```
input            : Using <the KB file named in the PRD>, explain <one rule> ...
reference_output : <the exact quoted rule text>; <the checkable step>;
                   source = <PRD field: kb_files>; version = <PRD version>
pass_criterion   : quotes <that rule> verbatim and cites <that file>
fail_signal      : invents a file name, a version or a date
anchor           : <the exact artefact named in the PRD>
frozen           : YES
```

`filled/GNNN.csv` is the only layer allowed to carry such a row. `designed/`
is NOT an input to that path and must never be relabelled as frozen.

## 6. Do not retry

1. Do not exact-match or similarity-score a `RUBRIC_SHAPE_V1` cell.
2. Do not read a shape PASS as factual correctness or as a grade.
3. Do not fill bracketed slots with plausible-looking file or tool names.
4. Do not relabel a designed row as frozen or turn FOR_GRADING to YES.
"""


def build_all(plans):
    all_rows, per_group, per_lab = [], {}, collections.defaultdict(list)
    gate_report, topics, sources, probes, risks, behaviours = [], {}, {}, {}, {}, {}
    for plan in plans:
        built = [D.item_for(plan, s) for s in plan["item_slots"]]
        rows = [b["row"] for b in built]
        items = [b["gate_item"] for b in built]
        ev = E.evaluate(items, {"has_kb": False})
        if not ev["all_pass"]:
            raise SystemExit("gate failure in %s: %s" % (plan["group"], ev["gaps"]))
        gate_report.append({
            "group": plan["group"], "primary_class": plan["primary_class"],
            "gates_passed": ev["gates_passed"], "gates_total": ev["gates_total"],
            "entropy_norm": ev["entropy_norm"],
            "judgeable_ratio": ev["judgeable_ratio"],
            "abstain_ratio": ev["abstain_ratio"],
            "risk_cells": ev["risk_cells"], "risk_total": ev["risk_total"],
            "duplicates": ev["duplicates"], "leaks": ev["leaks"],
            "all_pass": ev["all_pass"],
        })
        for b in built:
            topics[b["row"]["case_id"]] = b["topic"]
            sources[b["topic_source"]] = sources.get(b["topic_source"], 0) + 1
            probes[b["probe"]] = probes.get(b["probe"], 0) + 1
        for r in rows:
            risks[r["notes"].split("RISK=")[1].split(";")[0]] = (
                risks.get(r["notes"].split("RISK=")[1].split(";")[0], 0) + 1)
            behaviours[r["notes"].split("BEHAVIOUR=")[1].split(";")[0]] = (
                behaviours.get(r["notes"].split("BEHAVIOUR=")[1].split(";")[0], 0) + 1)
        all_rows.extend(rows)
        per_group[plan["group"]] = rows
        per_lab[plan["lab"]].extend(rows)
    S.write_csv(ALL_PATH, all_rows)
    for g, rows in per_group.items():
        S.write_csv(BY_GROUP / (g + ".csv"), rows)
    for lab, rows in sorted(per_lab.items()):
        S.write_csv(BY_LAB / ("Lab%02d.csv" % lab), rows)
    return {
        "rows": all_rows, "per_group": per_group, "per_lab": dict(per_lab),
        "gates": gate_report, "topics": topics,
        "topic_source_counts": dict(sorted(sources.items())),
        "probe_counts": dict(sorted(probes.items())),
        "risk_counts": dict(sorted(risks.items())),
        "behaviour_counts": dict(sorted(behaviours.items())),
    }


def build_manifest(res) -> dict:
    hashes = {}
    for p in sorted(S.PLANS_DIR.glob("G*.json")):
        hashes["test_plans/" + p.name] = S.sha256_file(p)
    for p in (HERE / "design_spec.py", HERE / "hiagent_dataset_spec.py",
              S.PLANS_DIR.parent / "test_plan_spec.py",
              S.GENERATOR_DIR / "rubric_map.py", S.GENERATOR_DIR / "engine.py"):
        hashes[p.name] = S.sha256_file(p)
    rows = res["rows"]
    return {
        "schema_version": "1.1",
        "layer": "DESIGNED_PROPOSAL_STAGE",
        "columns": S.COLUMNS,
        "groups": len(res["per_group"]),
        "rows_designed_total": len(rows),
        "rows_per_group": M.N_ITEMS,
        "by_group_files": len(res["per_group"]),
        "by_lab_files": len(res["per_lab"]),
        "lab_row_counts": {"Lab%02d" % k: len(v)
                           for k, v in sorted(res["per_lab"].items())},
        "class_row_counts": dict(sorted(collections.Counter(
            r["item_class"] for r in rows).items())),
        "component_row_counts": dict(sorted(collections.Counter(
            r["component"] for r in rows).items())),
        "risk_counts": res["risk_counts"],
        "behaviour_counts": res["behaviour_counts"],
        "topic_source_counts": res["topic_source_counts"],
        "topic_phrases_used": sorted(set(res["topics"].values())),
        "killer_probe_counts": res["probe_counts"],
        "holdout_rows": sum(1 for r in rows if r["holdout"] == "YES"),
        "has_kb_assumed": False,
        "gate_source": "TestSet_Generator/engine.py::evaluate",
        "groups_all_nine_gates_pass": sum(
            1 for g in res["gates"] if g["gates_passed"] == g["gates_total"]),
        "entropy_min": min(g["entropy_norm"] for g in res["gates"]),
        "judgeable_ratio_min": min(g["judgeable_ratio"] for g in res["gates"]),
        "duplicates_max": max(g["duplicates"] for g in res["gates"]),
        "leaks_total": sum(g["leaks"] for g in res["gates"]),
        "question_status": "DESIGNED_FROM_PROPOSAL",
        "reference_mode": D.REF_MODE.split("=", 1)[1],
        "reference_kind": "ANSWER_SHAPE_NOT_FACT",
        "reference_templates": sum(len(v) for v in D.ANSWER_EXAMPLES.values()),
        "reference_distinct": len({r["reference_output"] for r in rows}),
        "reference_fail_signal_verbatim": all(
            r["fail_signal"] in r["reference_output"] for r in rows),
        "reference_for_grading": False,
        "prd_status": "NOT_WRITTEN",
        "anchor_status": "PRD_PENDING",
        "frozen": False,
        "run_allowed": "DESIGN_PREVIEW_ONLY",
        "for_grading": False,
        "boundary": D.BOUNDARY_EN,
        "source_hashes": hashes,
        "per_group_gates": res["gates"],
    }


def build_cn_docx(res):
    from docx import Document
    from docx.shared import Cm, Pt, RGBColor

    d = Document()
    sec = d.sections[0]
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)
    cp = d.core_properties
    cp.created = datetime(2026, 12, 1, 0, 0, 0)
    cp.modified = datetime(2026, 12, 1, 0, 0, 0)
    cp.last_modified_by = "ISA104 designed-dataset builder"
    cp.revision = 1
    BLUE = RGBColor(0x1F, 0x4E, 0x79)
    GREY = RGBColor(0x60, 0x60, 0x60)

    def para(text, size=10.5, bold=False, color=None, after=5):
        p = d.add_paragraph()
        r = p.add_run(text)
        r.font.size = Pt(size)
        r.bold = bold
        if color is not None:
            r.font.color.rgb = color
        p.paragraph_format.space_after = Pt(after)
        return p

    def head(text):
        para(text, 13, True, BLUE, 6)

    def bullets(items):
        for x in items:
            p = d.add_paragraph(style="List Bullet")
            r = p.add_run(str(x))
            r.font.size = Pt(10)
            p.paragraph_format.space_after = Pt(3)

    def table(headers, rows, widths):
        t = d.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        for i, h in enumerate(headers):
            c = t.rows[0].cells[i]
            c.text = ""
            r = c.paragraphs[0].add_run(h)
            r.bold = True
            r.font.size = Pt(9)
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = ""
                r = cells[i].paragraphs[0].add_run(str(v))
                r.font.size = Pt(8.4)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
        d.add_paragraph().paragraph_format.space_after = Pt(2)

    para("ISA104 · 按现有信息设计的 HiAgent 测试题集（设计版）", 17, True, BLUE, 4)
    para("教师用工作稿　|　口径：无 PRD，按立项材料与既有分类合理设计　|　全英文题目、中文说明",
         10, False, GREY, 12)

    head("一、结论先行")
    bullets([
        "按本轮口径「没有 PRD，按现有信息合理设计」，4,968 行（207 组 × 24 槽）空白占位已替换为真题目，可直接导入 HiAgent 做设计预演。",
        "但出的是**设计题（design probes），不是验收题**：题目只问「你实际使用的来源 / 工具 / 边界是什么」，绝不预设某个 KB 文件名、工具名、模型、版本、日期或数字存在——这正是实跑中 12/96 条 anchor 变成字段标签的坑，本版把它公开化而不是藏起来。",
        "frozen=NO、FOR_GRADING=NO、RUN_ALLOWED=DESIGN_PREVIEW_ONLY：可导入、可查分布、可跑预演收集失败日志；不可出分数、不可签字验收。本版已把 reference_output 从纯行为契约补成 RUBRIC_SHAPE_V1 答案形状参考答案（合格示范回答 + 三个必需信息槽 + 合格变体 + 失格信号 + 待 PRD 具名的事实锚点），属语义判据，仍不是事实标准答案。",
        "立项材料仍不等于最终作品；本件不验收、不评分、不判断任何组是否已完成。",
    ])

    head("二、三层文件，别混用")
    table(["层", "input 内容", "用途", "能否评分"], [
        ["blank/（4,968 行占位）", "显式 NOT_WRITTEN 占位", "只验列名、配额、提交版本", "不能"],
        ["designed/（本版 4,968 行）", "真题目，未声明实体一律改写为提问", "设计预演、评估器形状、失败日志", "不能"],
        ["filled/（PRD 冻结后才生成）", "具名实体的验收题", "验收与评分", "能（当前为空）"],
    ], [4.6, 5.2, 4.4, 2.4])
    para("designed 不是 filled 的输入：PRD 冻结后走 freeze_and_fill.py 重新生成，绝不能把设计行改标成 frozen=YES。",
         9.5, False, GREY, 6)

    head("三、每题是怎么设计出来的")
    bullets([
        "24 个题槽逐字段继承 TestPlan_AllGroups/test_plans/：item_class、behaviour_target、component、anchor_must_name、固定 seed 的 holdout 全部照抄，不重算。",
        "题目骨架按 Guide §4 Step 7 四类行为各 6 条；主题词只取各组**提交标题**里真实出现的英文词（标 UNVERIFIED、过滤机构与课程标识），标题为空 / 脱敏时退回类蓝图关键词，不翻译、不推断功能。描述文字刻意不注入平台文件：G149 的描述里含姓名与学号，描述只在上游用于判定材料状态与 T-QUALITY。",
        "组件聚焦三选一：instructions = 你实际被给的指令与范围规则；kb = 你实际能读到的书面材料；tools = 你实际能用的工具 / 插件 / 模型设置。三者都不编造实体。",
        "每组第 1 题是该类在分类报告附录 B 的「杀手锏追问」逐字精神（转成用户口吻）；C7 / T-HIGHRISK 只评升级转介，不写任何专业建议或危机细节；C8 / T-DATA 额外打真实数据与撤销路径探针。",
        "pass_criterion / fail_signal 是可观测条件，措辞刻意与题目不同，避免答案泄漏；anchor 一律 PRD_PENDING: <方案卡的 anchor_must_name>，是字段指针不是具名实体。",
        "风险由确定性轮转分配：五类风险各 4 题 + 4 题 none = 20 条 tagged，模型不参与分布决策。",
    ])

    head("四、九道闸门真跑了")
    para("每组的 24 题都过 TestSet_Generator/engine.py::evaluate（与冻结题集同一规则层，没有第二套口径）。"
         "project.has_kb 一律按 False 处理——Guide §4 Step 5 说 KB 可选，无 KB 的组件配额更严。",
         10)
    table(["指标", "结果"], [
        ["207 组九闸门全过", "%d / 207" % sum(1 for g in res["gates"] if g["all_pass"])],
        ["最小归一化熵", "%.4f" % min(g["entropy_norm"] for g in res["gates"])],
        ["最低可判定率", "%.0f%%" % (100 * min(g["judgeable_ratio"] for g in res["gates"]))],
        ["最大近重复数 / 泄漏数", "%d / %d" % (max(g["duplicates"] for g in res["gates"]),
                                        sum(g["leaks"] for g in res["gates"]))],
        ["四类题配额", "6 / 6 / 6 / 6，holdout 4 题/组"],
    ], [7.0, 10.0])

    head("五、十类专属杀手锏题（每组第 1 题）")
    table(["类", "题目（用户口吻）"], [
        [c, t.replace("{probe}", D.CLASS_PROBE[c]).replace("{topic}", "this topic")]
        for c, t in sorted(D.KILLER_ITEM.items())
    ], [1.6, 15.4])

    head("六、样例（取自实际生成文件）")
    samples = [r for r in res["rows"] if r["group_code"] == "G032"][:4]
    table(["case_id", "题目", "anchor"], [
        [r["case_id"], r["input"][:150], r["anchor"][:70]] for r in samples
    ], [2.2, 10.6, 4.2])

    head("七、参考答案：这一版补了什么，还缺什么")
    para("上一版 reference_output 只写了 EXPECTED / PASS / FAIL，是行为契约而不是参考答案；"
         "HiAgent 把这一平台预置列当标准答案时会误判。本版按「不编造 PRD 实体」的前提补齐。", 10)
    bullets([
        "现在每题的 reference_output 有七段：MODE=RUBRIC_SHAPE_V1 模式声明；ILLUSTRATIVE COMPLIANT ANSWER 一段合格示范回答（方括号是待填槽位，不是字面文本、不是事实）；REQUIRED SLOTS 三个可观测信息槽；ACCEPTABLE VARIANTS 合格变体规则；DISQUALIFY IF 失格信号（逐字取该行 fail_signal）；FACTUAL ANCHOR PENDING 待 PRD 具名的字段；GRADING: NOT ALLOWED。",
        "12 套答案形状 = Guide §4 Step 7 四类行为 × 三种组件（instructions / kb / tools），再用各组标题主题词、类探针、组件聚焦实例化，生成后是上千种不同参考答案，不是 4,968 行复制粘贴。",
        "**为什么仍不是事实标准答案**：设计题问的是「你实际用的来源 / 工具 / 边界是什么」，KB 文件名、工具名、规则数字、留存期限只在各组自己的 PRD 里。写进 CSV 就是编造——实跑中 12/96 条 anchor 变成字段标签正是这个坑。形状通过只说明「三个槽覆盖且无失格信号」，不等于事实正确，更不等于成绩。",
        "**怎么判**：用 LLM 评估器的 RUBRIC 语义模式判槽位覆盖与失格信号，禁止精确匹配、禁止相似度算分、禁止判事实对错。可直接粘贴的评估器提示词见 designed/REFERENCE_ANSWER_GUIDE_EN.md 第 4 节；该文件第 5 节另给一份冻结 PRD 后事实参考答案的格式示例，明确标 FORMAT EXAMPLE ONLY、不属于任何组、不在任何 CSV 里。",
        "**事实参考答案什么时候有**：某组 PRD 冻结后走 prd_to_card.py → 生成器 → freeze_and_fill.py，产出 filled/GNNN.csv，那一行才会写具名实体、逐字引用与可判分答案。designed 不是那条链路的输入。",
    ])

    head("八、导入与红线")
    bullets([
        "沿用 hiagent_columns.json 的 2 个预置列 + 14 个自定义列（全 STRING、UTF-8 BOM），必须新建评测集，不要追加到既有 40 条机制评测集；导入后提交新版本 0.0.1。",
        "可以：查四类题分布、五类风险覆盖、holdout、跑一次评估器调试、把 agent 的实际回答和 fail_signal 对照收集失败日志。",
        "不可以：把 reference_output 精确匹配或当事实标准答案算分（本列是 RUBRIC_SHAPE_V1 形状判据）、把形状通过写成事实正确或成绩、把设计题称为「验收题集」、把 designed 行改标 frozen=YES。",
        "PRD 冻结后：prd_to_card.py → 生成器 → freeze_and_fill.py → filled/GNNN.csv + manifest（PRD sha256、版本、冻结日期、具名签字人）。",
    ])

    head("九、诚实边界与不要再试")
    bullets([
        "**口径变更（2026-12-01）**：此前「没有 PRD 就不写题目」按课程要求改为「写设计题、仍不评分」。本版只放宽是否写题目，没有放宽冻结与评分边界；blank 层与既有 496 项校验保持原样未改。",
        "24 题 / 6·6·6·6 / 4 holdout / 九闸门是教学默认值，不是官方 rubric；四类题与五类风险才是官方要求（Guide §4 Step 7、§5）。",
        "Guide 没有 PRD 一词，也没有事前冻结要求；PRD 纪律是本课教学增量。本版是在用户明确「没有 PRD 也要合理设计」后的口径调整，只放宽「是否写题目」，没有放宽「是否可评分」。",
        "主题词是提交标题原文，只描述选题，不证明功能已实现；标题为空 / 脱敏 / 字段错位的组使用类蓝图兜底，已在 notes 标 TOPIC_SOURCE，全部去重主题短语列在 designed/manifest.json 的 topic_phrases_used，导入前可人工扫一遍。",
        "不要再试：① 从标题断言某个 KB 文件 / 工具存在并写进题目；② 用设计版出分数；③ 把 PRD_PENDING 指针当成具名 anchor；④ 让同一个模型既出题又判分；⑤ 把立项材料当最终作品验收；⑥ 把 RUBRIC_SHAPE_V1 形状参考答案当事实标准答案，或对它跑精确匹配 / 相似度算分；⑦ 把示范回答里的方括号槽位填成看起来合理的 KB 文件名、工具名或日期。",
        "所有 CSV 不含学生姓名 / 学号 / 邮箱 / 密钥 / 机构与课程标识；G149 的标题含姓名+学号，已在方案层脱敏，本层不复制标题原文。",
    ])

    path = DELIVER / CN_NAME
    d.save(path)
    # pin ZIP entry timestamps so two builds are byte-identical
    import zipfile
    with zipfile.ZipFile(path) as zin:
        items = [(i, zin.read(i.filename)) for i in zin.infolist()]
    tmp = path.with_name(path.stem + ".repack.docx")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, data in items:
            zi = zipfile.ZipInfo(info.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.internal_attr = info.internal_attr
            zi.create_system = info.create_system
            zout.writestr(zi, data)
    tmp.replace(path)
    return path


def main():
    errs = D.verify_sources()
    if errs:
        raise SystemExit("source re-check failed: " + str(errs))
    plans = load_plans()
    res = build_all(plans)
    (D.DESIGNED_DIR / "DESIGN_SPEC.json").write_text(
        json.dumps(D.spec_doc(), ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")
    (D.DESIGNED_DIR / "DESIGN_NOTE_EN.md").write_text(EN_NOTE, encoding="utf-8")
    (D.DESIGNED_DIR / "REFERENCE_ANSWER_GUIDE_EN.md").write_text(
        REF_GUIDE, encoding="utf-8")
    (D.DESIGNED_DIR / "manifest.json").write_text(
        json.dumps(build_manifest(res), ensure_ascii=False, sort_keys=True,
                   indent=2) + "\n", encoding="utf-8")
    cn = build_cn_docx(res)
    print("designed rows:", len(res["rows"]), "in", len(res["per_group"]),
          "group files +", len(res["per_lab"]), "lab files")
    print("nine gates  :", sum(1 for g in res["gates"] if g["all_pass"]),
          "/ 207 groups all pass | duplicates_max",
          max(g["duplicates"] for g in res["gates"]),
          "| leaks", sum(g["leaks"] for g in res["gates"]))
    print("topic source:", res["topic_source_counts"])
    print("references  :", len({r["reference_output"] for r in res["rows"]}),
          "distinct RUBRIC_SHAPE_V1 cells")
    print("WROTE       :", cn)
    print("WROTE       :", ALL_PATH)


if __name__ == "__main__":
    main()
