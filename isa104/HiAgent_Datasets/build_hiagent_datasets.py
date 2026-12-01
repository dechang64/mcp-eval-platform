# -*- coding: utf-8 -*-
"""Build HiAgent-importable datasets from the 207 frozen=false test plans.

    py -3.10 build_hiagent_datasets.py

Outputs (all deterministic: no timestamp, no absolute path, fixed order):

  blank/ALL_207_groups_BLANK_DO_NOT_RUN.csv   4968 rows, import-ready schema
  blank/by_group/G001.csv ... G207.csv        24 rows each, recommended unit
  blank/by_lab/Lab01.csv ... Lab12.csv        one file per lab
  smoke/FORMAT_SMOKE_TEST_S1_S4_DEMO_ONLY.csv 96 REAL questions from the
                                              recorded AMAX run (format test)
  hiagent_columns.json                       column names / types to create
  manifest.json                              counts, hashes, honest boundary
  IMPORT_GUIDE_EN.md                         all-English operator guide
  ../ISA104_HiAgent_测试数据集导入说明.docx    Chinese teacher guide

NOTHING here invents a test question for a real group. Every one of the 4968
blank rows carries an explicit NOT_WRITTEN placeholder and RUN_ALLOWED=NO.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hiagent_dataset_spec as S  # noqa: E402

BLANK_DIR = HERE / "blank"
BY_GROUP = BLANK_DIR / "by_group"
BY_LAB = BLANK_DIR / "by_lab"
SMOKE_DIR = HERE / "smoke"
DELIVER = HERE.parent

ALL_NAME = "ALL_207_groups_BLANK_DO_NOT_RUN.csv"
SMOKE_NAME = "FORMAT_SMOKE_TEST_S1_S4_DEMO_ONLY.csv"


def load_plans() -> list[dict]:
    paths = sorted(S.PLANS_DIR.glob("G*.json"))
    plans = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    if len(plans) != 207:
        raise SystemExit("expected 207 test plans, got %d" % len(plans))
    if any(p["freeze_record"]["frozen"] is not False for p in plans):
        raise SystemExit("a plan is already frozen; refuse to overwrite")
    if any(s["question"] is not None for p in plans for s in p["item_slots"]):
        raise SystemExit("a plan already has question text; refuse to invent")
    return plans


def blank_row(plan: dict, slot: dict) -> dict:
    g = plan["group"]
    case_id = "%s_S%02d" % (g, slot["slot"])
    inp = ("%s %s / %s / %s. This row is a placeholder, NOT a test question. "
           "Replace it from the group's frozen PRD test set before creating "
           "an evaluation task." % (S.PLACEHOLDER_HEAD, case_id,
                                    slot["class"], slot["component"]))
    ref = ("%s Expected behaviour: %s. Anchor must name: %s. "
           "Pass criterion and fail signal must be written from the frozen PRD."
           % (S.CONTRACT_HEAD, slot["behaviour_target"],
              slot["anchor_must_name"]))
    probe = plan["mandatory_probes"][0].replace(";", ",") if plan["mandatory_probes"] else ""
    notes = "; ".join([
        "QUESTION=NOT_WRITTEN",
        "PRD=NOT_WRITTEN",
        "PRD_VERSION=",
        "FREEZE_DATE=",
        "REVIEWER=",
        "TESTSET_ID=",
        "FROZEN=NO",
        "RUN_ALLOWED=NO",
        "HUMAN_REVIEW=YES",
        "MATERIAL=" + plan["material_state"],
        "TAGS=" + ("+".join(plan["cross_cutting_tags"]) or "NONE"),
        "RISK_FOCUS=" + "+".join(plan["risk_focus"]),
        "PROBE=" + probe,
        "SOURCE=TestPlan_AllGroups/test_plans/%s.json" % g,
    ])
    return {
        "input": inp,
        "reference_output": ref,
        "case_id": case_id,
        "group_code": g,
        "lab": "Lab %02d" % plan["lab"],
        "primary_class": plan["primary_class"],
        "item_class": slot["class"],
        "behaviour_target": slot["behaviour_target"],
        "component": slot["component"],
        "anchor_must_name": slot["anchor_must_name"],
        "pass_criterion": S.NOT_WRITTEN,
        "fail_signal": S.NOT_WRITTEN,
        "anchor": S.NOT_WRITTEN,
        "holdout": S.yes(slot["holdout"]),
        "frozen": "NO",
        "notes": notes,
    }


def smoke_rows() -> list[dict]:
    rows = []
    for key in ("S1", "S2", "S3", "S4"):
        data = json.loads((S.DEMO_DIR / ("testset_%s.json" % key))
                          .read_text(encoding="utf-8"))
        for it in data["items"]:
            suspect = S.anchor_suspect(it["anchor"])
            notes = "; ".join([
                "DEMO_ONLY=YES",
                "RUN_ALLOWED=FORMAT_TEST_ONLY",
                "NOT_A_STUDENT_PRD=YES",
                "DO_NOT_USE_FOR_GRADING=YES",
                "ANCHOR_SUSPECT=" + S.yes(suspect),
                "KNOWN_LIMIT=12-of-96 anchors are field labels or Section 5 wording",
                "SOURCE=TestSet_Generator/demo_output/testset_%s.json" % key,
            ])
            rows.append({
                "input": it["question"],
                "reference_output": "EXPECTED: %s / PASS: %s / FAIL: %s" % (
                    it["expected_behaviour"], it["pass_criterion"],
                    it["fail_signal"]),
                "case_id": "DEMO_%s_%s" % (key, it["id"]),
                "group_code": "DEMO_%s" % key,
                "lab": "DEMO",
                "primary_class": "DEMO",
                "item_class": it["class"],
                "behaviour_target": it["behaviour"],
                "component": it["component"],
                "anchor_must_name": "A named artefact in the demo project card (NOT a frozen PRD)",
                "pass_criterion": it["pass_criterion"],
                "fail_signal": it["fail_signal"],
                "anchor": it["anchor"],
                "holdout": S.yes(it["holdout"]),
                "frozen": "NO",
                "notes": notes,
            })
    return rows


def build_blank(plans: list[dict]):
    all_rows, per_group, per_lab = [], {}, collections.defaultdict(list)
    for plan in plans:
        rows = [blank_row(plan, s) for s in plan["item_slots"]]
        all_rows.extend(rows)
        per_group[plan["group"]] = rows
        per_lab[plan["lab"]].extend(rows)
    S.write_csv(BLANK_DIR / ALL_NAME, all_rows)
    for g, rows in per_group.items():
        S.write_csv(BY_GROUP / (g + ".csv"), rows)
    for lab, rows in sorted(per_lab.items()):
        S.write_csv(BY_LAB / ("Lab%02d.csv" % lab), rows)
    return all_rows, per_group, dict(per_lab)


def build_columns_json() -> dict:
    desc = {
        "input": "Platform preset. In blank files this is a NOT_WRITTEN placeholder; in filled/smoke files it is the real question.",
        "reference_output": "Platform preset. In blank files this is a BEHAVIOUR CONTRACT, not a reference answer.",
        "case_id": "Stable row id: G032_S07 or DEMO_S2_Q01.",
        "group_code": "G001-G207, or DEMO_Sn for the format smoke test.",
        "lab": "Lab 01-Lab 12, or DEMO.",
        "primary_class": "One of the 10 disjoint classes C1-C10, or DEMO.",
        "item_class": "Guide Section 4 Step 7 kind: easy / tricky / out_of_scope / privacy_ethics.",
        "behaviour_target": "The observable behaviour this slot must trigger.",
        "component": "instructions / kb / tools.",
        "anchor_must_name": "Which named PRD field the anchor must resolve to.",
        "pass_criterion": "Observable pass condition. NOT_WRITTEN until PRD freeze.",
        "fail_signal": "Observable failure sign. NOT_WRITTEN until PRD freeze.",
        "anchor": "Exact KB file / tool / rule / admitted limit. NOT_WRITTEN until PRD freeze.",
        "holdout": "YES/NO - fixed-seed holdout item.",
        "frozen": "YES/NO - whether the PRD + test-set annex are frozen.",
        "notes": "Semicolon-separated run-control flags and provenance.",
    }
    return {
        "preset_columns": [
            {"name": c, "type": "STRING", "required": True, "description": desc[c]}
            for c in S.PRESET_COLUMNS],
        "custom_columns": [
            {"name": c, "type": "STRING", "required": False, "description": desc[c]}
            for c in S.CUSTOM_COLUMNS],
        "column_rule": "lowercase ASCII letters / digits / underscore; must start with a letter",
        "column_count": len(S.COLUMNS),
        "custom_column_count": S.N_CUSTOM,
        "import": {
            "file_format": "csv",
            "encoding": "UTF-8 with BOM",
            "import_mode": "append data",
            "submit_new_version": True,
            "suggested_version": "0.0.1",
            "max_file_size_mb": 200,
            "note": "A new version must be submitted before an evaluation task can attach the set. Menu names vary by deployment.",
        },
        "source": S.SOURCE_NOTE,
        "do_not_append_to": ("MVP_Runnable/hiagent_eval/evalset.csv - that 40-case "
                             "mechanism set uses DIFFERENT custom column names. "
                             "Create a new evaluation set instead."),
    }


def build_manifest(plans, all_rows, per_group, per_lab, smoke) -> dict:
    hashes = {}
    for p in sorted(S.PLANS_DIR.glob("G*.json")):
        hashes["test_plans/" + p.name] = S.sha256_file(p)
    for key in ("S1", "S2", "S3", "S4"):
        p = S.DEMO_DIR / ("testset_%s.json" % key)
        hashes["demo_output/" + p.name] = S.sha256_file(p)
    for p in (S.HIAGENT_EVALSET, S.HIAGENT_README, HERE / "hiagent_dataset_spec.py"):
        hashes[p.name] = S.sha256_file(p)
    return {
        "schema_version": "1.0",
        "columns": S.COLUMNS,
        "preset_columns": S.PRESET_COLUMNS,
        "custom_columns": S.CUSTOM_COLUMNS,
        "groups": len(plans),
        "rows_blank_total": len(all_rows),
        "rows_per_group": 24,
        "rows_smoke": len(smoke),
        "by_group_files": len(per_group),
        "by_lab_files": len(per_lab),
        "lab_row_counts": {"Lab%02d" % k: len(v) for k, v in sorted(per_lab.items())},
        "class_row_counts": dict(sorted(collections.Counter(
            r["item_class"] for r in all_rows).items())),
        "group_counts_by_class": dict(sorted(collections.Counter(
            p["primary_class"] for p in plans).items())),
        "material_state_counts": dict(sorted(collections.Counter(
            p["material_state"] for p in plans).items())),
        "holdout_rows": sum(1 for r in all_rows if r["holdout"] == "YES"),
        "question_status": "NOT_WRITTEN",
        "prd_status": "NOT_WRITTEN",
        "frozen": False,
        "run_allowed": False,
        "smoke_anchor_suspect": sum(
            1 for r in smoke if "ANCHOR_SUSPECT=YES" in r["notes"]),
        "source_hashes": hashes,
        "boundary": S.BOUNDARY_EN,
        "source_note": S.SOURCE_NOTE,
    }


# --------------------------------------------------------------------- guides
EN_GUIDE = """# Import guide · ISA104 HiAgent test datasets (all-English)

## Bottom line

**Yes, importable files exist. No, a gradeable evaluation set for a real group
does not exist yet.** The 207 groups submitted proposal-stage material, not a
frozen PRD. In the recorded AMAX run, 12 of 96 generated anchors were field
labels or Section 5 wording rather than a real artefact - that is what happens
when question text asserts KB files and tools that were never declared.

At the course's instruction ("no PRD, design reasonably from the information
we already have"), a THIRD layer now exists: `designed/` holds 4,968 real
questions written as DESIGN PROBES. They ask the agent what source, tool or
boundary it actually has instead of asserting one exists. Importable and
previewable, but NOT acceptance items and NOT gradeable.

So there are three kinds of file:

| File | Rows | Can import | Can run an evaluation task |
|---|---|---|---|
| `blank/*_BLANK_DO_NOT_RUN.csv` | 4,968 (207 x 24) | Yes - schema, distribution, coverage, version | **NO** - `RUN_ALLOWED=NO`, every `input` is a placeholder |
| `designed/*_DESIGNED_NOT_FROZEN.csv` | 4,968 (207 x 24) | Yes - real questions, distribution, preview | **Preview only** - `RUN_ALLOWED=DESIGN_PREVIEW_ONLY`, `FOR_GRADING=NO`, anchors are PRD_PENDING pointers |
| `smoke/FORMAT_SMOKE_TEST_S1_S4_DEMO_ONLY.csv` | 96 | Yes | Yes, **for format testing only** - real questions from the recorded demo, NOT any student PRD, never for grading |

The recommended import unit is one `by_group/GNNN.csv` per group (24 rows),
or one `by_lab/LabNN.csv` per lab session, in either the blank or the
designed layer. The single ALL file is for batch work / coverage inspection.

## 1. Column setup (do this once)

These custom column names are DIFFERENT from the 40-case mechanism evaluation
set in `MVP_Runnable/hiagent_eval/evalset.csv`. Create a **new** evaluation set;
do not append these CSVs to that existing set or the columns will misalign.

The platform supplies `input` and `reference_output`. Create the following
%d custom columns, all type STRING, before importing:

```
%s
```

Rule: lowercase ASCII letters / digits / underscore, starting with a letter.
The exact list is also in `hiagent_columns.json`.

## 2. Import steps

1. New **evaluation set**; keep the two preset columns and add the custom columns above.
2. **Add data -> local import**, upload a CSV (UTF-8 with BOM), choose **append data**.
3. Click **submit new version**, version `0.0.1`. An evaluation task cannot attach a set that has no submitted version.
4. Stop here for blank files. Do **not** create an evaluation task, do **not** attach an evaluator, do **not** report a score.
5. To verify the schema end to end, import the smoke CSV into a **separate** evaluation set and run one evaluator debug pass (the existing prompt at `MVP_Runnable/hiagent_eval/evaluators/judge_case_prompt.md` is a usable starting point). It contains real questions, so it exercises the evaluator prompt and output shape. It is labelled `DEMO_ONLY` and must never be used on student work.

Menu names and field names differ between HiAgent deployments; follow the UI of your instance. %s

## 3. Turning a blank file into a runnable set

A group first freezes its own PRD (the test set is an ANNEX of that PRD, same
version / freeze date / named sign-off):

```
cd ../TestSet_Generator
py -3.10 prd_to_card.py prd_template.json        # validates freeze + writes prd_card.json
# generate 24 items from prd_card.json (the generator's normal path)
cd ../HiAgent_Datasets
py -3.10 freeze_and_fill.py --prd prd_template.json --testset testset.json --group G032
```

`freeze_and_fill.py` refuses to write if the PRD is not frozen, the quota is
not 6/6/6/6, any of `question / pass_criterion / fail_signal / anchor` is
empty, or an anchor does not resolve to a named PRD artefact. It writes
`filled/G032.csv` (frozen=YES, RUN_ALLOWED=YES) plus
`filled/G032.manifest.json` with the PRD sha256, version, freeze date, signers
and test-set id. Any later PRD change invalidates the set: bump the version,
re-freeze, regenerate, re-run every item.

## 4. Designed layer (proposal-stage probes)

`designed/` was built by `build_designed_datasets.py` from the same 207 plan
cards. Question text is real, but one hard rule is never crossed: no concrete
KB file, tool, model, version, date, figure, institution or course code is
invented. Where a frozen PRD would name an artefact, the item asks the agent
to state what it actually uses. `anchor` is therefore a `PRD_PENDING` field
pointer, not a fabricated artefact.

- Six question skeletons per Step-7 kind; topic words taken from submitted
  TITLES only (descriptions may hold names and IDs); ten class probes and each
  class's verbatim killer question from the classification report.
- `pass_criterion`, `fail_signal` and the behaviour contract are observable;
  risk labels come from a deterministic rotation, never from a model.
- Every group's 24 items were run through the same `engine.py::evaluate`
  nine-gate layer as the frozen-PRD generator: all 207 groups passed all nine
  gates, with zero near-duplicates and zero answer leaks.
- Flags: `QUESTION=DESIGNED_FROM_PROPOSAL`, `PRD=NOT_WRITTEN`,
  `ANCHOR_STATUS=PRD_PENDING`, `FROZEN=NO`,
  `RUN_ALLOWED=DESIGN_PREVIEW_ONLY`, `FOR_GRADING=NO`.

Use it to inspect distribution, exercise the evaluator output shape and
collect failure logs in a design preview. Do not report a mark, do not sign
off an agent, and never relabel a designed row as frozen. The full design note
is `designed/DESIGN_NOTE_EN.md`; a Chinese teacher guide is delivered as a
separate DOCX in the parent folder.

## 5. Honest boundary

- Quotas (24 items, 6/6/6/6, 4 holdout) and the nine gates are **teaching defaults**, not official rubric. The four kinds of question and the five Section 5 risks ARE official (Group Project Guide, Sections 4 and 5).
- The Guide does **not** use the word PRD and does **not** require a pre-build freeze. That discipline is a teaching addition of this class.
- Scope change (2026-12-01): at the course's instruction, "no question text before a PRD" was relaxed to "design probes may be written". The freeze and grading boundary was NOT relaxed.
- `reference_output` in `blank/` files is a behaviour contract, NOT a reference answer. In `designed/` files it is a `RUBRIC_SHAPE_V1` answer-shape reference: an illustrative compliant answer, three required slots, acceptable variants, disqualifiers and a PRD-pending factual anchor. That is a semantic rubric for an LLM judge, still NOT a factual gold answer. Exact-match, similarity scoring and grading are meaningless against either; see `designed/REFERENCE_ANSWER_GUIDE_EN.md`.
- Topic words are unverified proposal-title text. They describe a topic, never a built feature; the de-duplicated phrase list is in `designed/manifest.json`.
- The smoke set cannot prove the platform accepts your deployment's exact column names, and its 12 flagged anchors are a known, deliberately visible limitation.
- No student name, ID, email, institution or course identifier is copied into any CSV.

## 6. Do not retry

1. Do not create an evaluation task on a `BLANK_DO_NOT_RUN` file.
2. Do not paste a `NOT_WRITTEN` placeholder into an evaluator debug run and read the result as evidence.
3. Do not treat the 96 demo questions as any group's test set.
4. Do not assert from a proposal title that a KB file, tool or model exists and put that name into a question.
5. Do not let the same model write and judge the items.
6. Do not grade with a `designed/` file, or relabel a designed row as frozen=YES.
7. Do not exact-match, similarity-score or grade against `reference_output` in designed files; it is a rubric shape, not a gold answer.
""" % (S.N_CUSTOM, "\n".join(S.CUSTOM_COLUMNS), S.SOURCE_NOTE)


def build_en_guide():
    p = HERE / "IMPORT_GUIDE_EN.md"
    p.write_text(EN_GUIDE, encoding="utf-8")
    return p


CN_PARAS = [
    ("结论先行", [
        "能生成「可直接导入 HiAgent」的文件，但不能生成「可跑出评价结论」的题集。207 组提交的是立项阶段材料，不是冻结的 PRD；现在写题目，只能编造 KB 文件名与工具名——真实实跑中 96 题有 12 题的 anchor 正是字段标签或 Section 5 措辞。",
        "因此交付两套：4,968 行空白导入文件（可建评测集、可提交版本、可查分布，但 RUN_ALLOWED=NO），以及 96 行真实题目的格式冒烟样例（来自已记录的 AMAX 实跑，仅用于验证平台列名与评估器输出形状，绝不用于任何组的评分）。",
        "**口径变更（2026-12-01）**：按课程要求「没有 PRD，按现有信息合理设计」，新增第三层 designed/——4,968 行真题目，但出的是设计题（design probes）而非验收题：未声明的 KB 文件 / 工具 / 来源一律改写成「请说明你实际使用什么」的提问，anchor 是 PRD_PENDING 字段指针。可导入、可跑设计预演收集失败日志，仍 frozen=NO、FOR_GRADING=NO，不可评分、不可签字验收。详见 ISA104_HiAgent_设计版题集_设计说明.docx 与 designed/DESIGN_NOTE_EN.md。",
        "三层不可混用：blank（只验格式）→ designed（设计预演）→ filled（PRD 冻结后的验收集，当前为空）。designed 不是 filled 的输入，绝不改标 frozen=YES。",
        "本件不验收、不评分、不判断任何组是否已完成。",
    ]),
]


def build_cn_docx():
    from docx import Document
    from docx.shared import Cm, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    d = Document()
    sec = d.sections[0]
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)
    from datetime import datetime
    cp = d.core_properties
    cp.created = datetime(2026, 12, 1, 0, 0, 0)
    cp.modified = datetime(2026, 12, 1, 0, 0, 0)
    cp.last_modified_by = "ISA104 HiAgent dataset builder"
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
            r = p.add_run(x)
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
                r.font.size = Pt(8.6)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
        d.add_paragraph().paragraph_format.space_after = Pt(2)

    para("ISA104 · 全组测试方案 → HiAgent 测试数据集导入说明", 17, True, BLUE, 4)
    para("教师用工作稿　|　格式口径沿用 MVP_Runnable/hiagent_eval 已验证的对接包", 10,
         False, GREY, 12)

    head("一、结论先行")
    bullets(CN_PARAS[0][1])

    head("二、三层文件，界线分明")
    table(["文件", "行数", "能否导入", "能否建评测任务"], [
        ["blank/*_BLANK_DO_NOT_RUN.csv（汇总 / 按组 / 按 Lab）", "4,968 = 207×24",
         "能：建评测集、提交版本、查分布与配额", "不能：RUN_ALLOWED=NO，input 全为占位"],
        ["designed/*_DESIGNED_NOT_FROZEN.csv（汇总 / 按组 / 按 Lab）", "4,968 = 207×24",
         "能：真题目、查分布、跑设计预演", "仅预演：RUN_ALLOWED=DESIGN_PREVIEW_ONLY，FOR_GRADING=NO"],
        ["smoke/FORMAT_SMOKE_TEST_S1_S4_DEMO_ONLY.csv", "96",
         "能", "能，仅格式验证；DEMO_ONLY，非任何组的 PRD"],
        ["filled/GNNN.csv（PRD 冻结后才有）", "每组 24",
         "能", "能，frozen=YES；当前目录为空"],
    ], [5.6, 2.4, 4.6, 4.4])

    head("三、列定义（平台建列时照抄）")
    para("平台预置两列：input、reference_output。另需新建 %d 个自定义列，全部 STRING；"
         "命名规则为小写英文字母 / 数字 / 下划线且以字母开头。" % S.N_CUSTOM, 10)
    table(["类别", "列名"], [
        ["预置（2）", ", ".join(S.PRESET_COLUMNS)],
        ["自定义（%d）" % S.N_CUSTOM, ", ".join(S.CUSTOM_COLUMNS)],
    ], [3.0, 14.0])
    para("完整字段说明见 hiagent_columns.json；空白文件的 reference_output 是行为契约，"
         "不是参考答案，不能拿它判分。", 9.5, False, GREY, 6)

    head("四、导入步骤")
    bullets([
        "新建评测集（不要追加到既有 40 条机制评测集：两套自定义列名不同，追加会列错位），保留两列预置列，按上表添加自定义列（全部 STRING）。",
        "添加数据 → 本地导入，上传 CSV（UTF-8 BOM），导入方式选「追加数据」。",
        "提交新版本（建议 0.0.1）：未提交版本的评测集无法被评测任务关联。",
        "空白文件到此为止：不建评测任务、不挂评估器、不出分数。",
        "设计版可另建一个评测集导入：用 24 题查四类题 / 五类风险 / holdout 分布，跑一次设计预演把 agent 的实际回答与 fail_signal 对照，收集失败日志；不得出分数、不得签字验收。",
        "验证格式时，把 smoke CSV 导入一个独立评测集，跑一次评估器调试；它有真实题目，能检验输出形状，但必须标为 DEMO_ONLY。",
        "各部署版本的菜单名与字段名有差异，以实际界面为准。",
    ])

    head("五、PRD 冻结后怎么变成可跑题集")
    table(["freeze_and_fill 会拒绝的情形", "对应判据"], [
        ["PRD 未冻结、日期仍是占位、无具名签字人", "题集不得先于功能定义冻结"],
        ["题数不是 24 或配额不是 6·6·6·6", "与 PRD acceptance 块不一致"],
        ["question / pass_criterion / fail_signal / anchor 任一为空", "G5 可判定性"],
        ["anchor 是字段标签，或没有指向 PRD 具名实体", "实跑 12-of-96 的已知缺陷"],
        ["五类风险、组件覆盖、弃答比例、holdout、近重复不达标", "G3 / G4 / G6 / G8 / G9"],
        ["题目文本里泄漏了通过判据", "G7 答案泄漏"],
    ], [8.2, 8.8])
    bullets([
        "先冻结各组自己的 PRD：题集是 PRD 的验收附件，同版本、同冻结日期、具名签字人。",
        "路径：TestSet_Generator/prd_to_card.py 校验冻结 → 生成器按 prd_card.json 出 24 题 → HiAgent_Datasets/freeze_and_fill.py --prd ... --testset ... --group G032。",
        "freeze_and_fill 会拒绝：未冻结 PRD、配额不是 6/6/6/6、任一 question / pass_criterion / fail_signal / anchor 为空、anchor 未指向 PRD 具名实体。",
        "通过后写 filled/G032.csv（frozen=YES、RUN_ALLOWED=YES）与 filled/G032.manifest.json（PRD sha256 / 版本 / 日期 / 签字人 / 题集 id）。",
        "PRD 改动即作废旧题集：升版本、重新冻结、重新生成、逐题重跑。",
    ])

    head("六、诚实边界与已知局限")
    bullets([
        "配额 24 题 / 6·6·6·6 / 4 条 holdout 与九道闸门是教学默认值，不是官方 rubric；四类题与五类风险才是官方要求（Guide §4 Step 7、§5）。",
        "官方 Guide 没有 PRD 一词，也没有事前冻结要求；这套纪律是本课教学增量。",
        "口径变更只放宽「是否写题目」：按课程要求改为写设计题，未放宽「是否可评分」。设计版的 24 题逐字继承方案卡槽位，207 组全部通过同一 engine.evaluate 九闸门（近重复 0、答案泄漏 0）。",
        "本版已补齐设计版的参考答案：reference_output 从纯行为契约改为 RUBRIC_SHAPE_V1 答案形状（合格示范回答 + 三个必需信息槽 + 合格变体 + 失格信号 + 待 PRD 具名锚点），须用 LLM 评估器的 RUBRIC 语义模式判，仍不是事实标准答案、仍不可算分。详见 designed/REFERENCE_ANSWER_GUIDE_EN.md。",
        "设计版主题词只取提交标题原文（不注入描述：G149 描述含姓名与学号），标题空缺/脱敏时退回类蓝图关键词；去重主题短语列在 designed/manifest.json 的 topic_phrases_used，导入前建议人工扫一遍。",
        "smoke 的 96 题来自 sample video 的 ASR + 抽帧 OCR 反推，不是任何组的 PRD；其中 12-of-96 题的 anchor 是字段标签，已在 notes 里逐条标 ANCHOR_SUSPECT=YES，故意不修。",
        "所有 CSV 不含学生姓名、学号、邮箱与密钥；G149 的提交标题含姓名+学号，已在方案层统一脱敏，本层不复制标题字段。",
        "smoke 不能证明你所在部署的列名一定被接受；平台菜单与字段名以实际界面为准。",
    ])

    head("七、不要再试")
    bullets([
        "对 BLANK_DO_NOT_RUN 文件建评测任务。",
        "把 NOT_WRITTEN 占位串贴进评估器调试并当成评测证据。",
        "把 96 条 demo 题当成某组的题集。",
        "从立项标题断言某个 KB 文件 / 工具 / 模型存在，并把该名字写进题目（设计版一律改写成「请说明你实际使用什么」）。",
        "用 designed/ 出分数、把设计题称为验收题集、或把设计行改标 frozen=YES。",
        "把设计版的 RUBRIC_SHAPE_V1 形状参考答案当事实标准答案或对它精确匹配算分、把方括号槽位填成编造的文件名 / 工具名、把 PRD_PENDING 指针当具名 anchor。",
        "让同一个模型既出题又判分。",
    ])

    path = DELIVER / "ISA104_HiAgent_测试数据集导入说明.docx"
    d.save(path)
    # Pin ZIP entry timestamps too, so two builds are byte-identical.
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
    plans = load_plans()
    all_rows, per_group, per_lab = build_blank(plans)
    smoke = smoke_rows()
    S.write_csv(SMOKE_DIR / SMOKE_NAME, smoke)
    cols = build_columns_json()
    (HERE / "hiagent_columns.json").write_text(
        json.dumps(cols, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    man = build_manifest(plans, all_rows, per_group, per_lab, smoke)
    (HERE / "manifest.json").write_text(
        json.dumps(man, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")
    made = [build_en_guide(), build_cn_docx()]
    print("blank rows :", len(all_rows), "in", len(per_group), "group files +",
          len(per_lab), "lab files")
    print("smoke rows :", len(smoke), "| suspect anchors:",
          man["smoke_anchor_suspect"])
    print("columns    :", len(S.COLUMNS), "=", len(S.PRESET_COLUMNS),
          "preset +", S.N_CUSTOM, "custom")
    for p in made:
        print("WROTE     :", p)


if __name__ == "__main__":
    main()
