# -*- coding: utf-8 -*-
"""Build the teaching deliverables from the REAL run in demo_output/.

Refuses to run if the real LLM outputs are missing, so no document can ever
contain invented baseline numbers. Every figure is read from:
    demo_output/baseline_comparison.csv
    demo_output/coverage_matrix.csv
    demo_output/run_trace.json
    demo_output/testset_S*.json
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "demo_output"
DELIVER = ROOT.parent  # ISA104 Project/答疑准备
sys.path.insert(0, str(ROOT))

import prompt_spec as P  # noqa: E402
import rubric_map as M  # noqa: E402

BLUE, LIGHT, PALE, GREY = "1F4E79", "DCE6F1", "F2F6FB", "666666"
CN_FONT, EN_FONT = "Microsoft YaHei", "Calibri"
AVAIL_CM = 17.59

REQUIRED = ["baseline_comparison.csv", "coverage_matrix.csv", "run_trace.json"] + \
           [f"testset_S{i}.json" for i in range(1, 5)]
missing = [f for f in REQUIRED if not (OUT / f).exists()]
if missing:
    raise SystemExit("Real run outputs missing - run run_demo.py first: " + ", ".join(missing))


def read_csv(name):
    with (OUT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


BASE_ROWS = read_csv("baseline_comparison.csv")
MATRIX_ROWS = read_csv("coverage_matrix.csv")
TRACE = json.loads((OUT / "run_trace.json").read_text(encoding="utf-8"))
SETS = {i: json.loads((OUT / f"testset_S{i}.json").read_text(encoding="utf-8"))
        for i in range(1, 5)}
CALLS = TRACE.get("calls", [])
B4 = next(r for r in BASE_ROWS if r["run"].startswith("B4"))
B3 = next(r for r in BASE_ROWS if r["run"].startswith("B3"))
B2 = next(r for r in BASE_ROWS if r["run"].startswith("B2"))
B1 = next(r for r in BASE_ROWS if r["run"].startswith("B1"))
B0 = next(r for r in BASE_ROWS if r["run"].startswith("B0"))
EXAMPLE = next((it for it in SETS[2]["items"]
                if it["class"] == "tricky"), SETS[2]["items"][0])

# Known limitation, measured from the real outputs: the rule layer checks that
# an anchor is non-empty and observable, but cannot prove that the anchor
# really belongs to the project card. Count the two visible failure shapes.
RISK_TEXT_HEADS = ("bias:", "misinformation", "privacy:", "transparency:",
                   "professional conduct:")
KB_LABEL_HEADS = ("knowledge base files",)


def anchor_warnings():
    hits = []
    for i, s in SETS.items():
        for it in s["items"]:
            a = it["anchor"].strip().lower()
            if a.startswith(RISK_TEXT_HEADS) or a.startswith(KB_LABEL_HEADS):
                hits.append((i, it["id"], a[:48]))
    return hits


ANCHOR_WARN = anchor_warnings()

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


def para(doc, text, size=10.5, bold=False, color=None, space_after=6,
         align=None, font=CN_FONT):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
    setfont(p.add_run(str(text)), size, bold, color, font)
    return p


def heading(doc, text, level=1, font=CN_FONT):
    sizes = {1: 14, 2: 12, 3: 11}
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(5)
    setfont(p.add_run(text), sizes[level], True, BLUE, font)
    return p


def bullets(doc, items, size=9.5, font=CN_FONT):
    for t in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        setfont(p.add_run(str(t)), size, False, None, font)


def table(doc, headers, rows, widths=None, size=8.6, head_size=8.8,
          font=CN_FONT):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        setfont(p.add_run(str(h)), head_size, True, "FFFFFF", font)
        shade(hdr[i], BLUE)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            setfont(p.add_run(str(v)), size, False, None, font)
            if ri % 2 == 1:
                shade(cells[i], PALE)
    if widths:
        assert sum(widths) <= AVAIL_CM + 0.01, f"table too wide: {sum(widths)}"
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def new_doc():
    d = Document()
    s = d.sections[0]
    s.left_margin = Cm(2.0)
    s.right_margin = Cm(2.0)
    return d


def pct(v):
    try:
        return f"{float(v) * 100:.0f}%"
    except Exception:
        return str(v)


# ================================================================== 1. CN teacher report
def build_cn():
    d = new_doc()
    para(d, "ISA104 · 用 LLM 生成「合理分布」的测试问题集", 18, True, BLUE, 4)
    para(d, "方法、真实模型实跑基线对照与可复算路径　|　教师用工作稿", 10.5,
         False, GREY, 12)

    heading(d, "一、结论先行", 1)
    bullets(d, [
        "「合理分布」不是平均分配题量，而是让每一类题都能触发一个可观测、可判定的行为；官方 Step 7 的四类题本质是四种预期行为，不是四级难度。",
        "LLM 只负责生成候选题；分布、去重、可判定性、holdout 与缺口修复全部由确定性规则层计算。把分布交给模型自由发挥，实跑会塌缩。",
        f"真实模型实跑：结构化配额 + 规则层 + 修复得到 {B4['gates_passed']}/9 道闸门通过；"
        f"自由生成（无 schema）为 {B2['gates_passed']}/9，"
        f"仅给 schema 不给配额为 {B3['gates_passed']}/9。",
        "题集只是 evaluation 的输入。第 4 页 descriptor 的 descriptive / reasonable / critical 三档，取决于有没有实际跑题、记录失败用例并迭代，不取决于题集本身好看。",
    ])

    heading(d, "二、官方口径：分布的定义从哪里来", 1)
    para(d, "以下文字逐字取自 Guide §4 Step 7、§5 与 marking scheme 第 4 页 Appendix 2；"
            "rubric_map.py 会把每条短语回查 PDF 文本 dump，命中失败即报错。", 9.5,
         False, GREY)
    rows = []
    for key, label, quote, beh in M.STEP7:
        rows.append([label, quote, beh.replace("_", " "),
                     "Guide §4 Step 7"])
    table(d, ["官方四类题", "PDF 原文", "必须触发的可观测行为", "来源"],
          rows, widths=[3.5, 6.0, 4.2, 3.5], size=8.4)
    para(d, "§5 另要求五类风险（bias / misinformation / privacy / transparency / "
            "professional conduct）且「Make at least one concrete mitigation for each "
            "risk you identify」；§4 Step 5 明写知识库非必需。第 4 页 Agent Design 列把 "
            "evaluation 分成 Critical / Reasonable / Descriptive / Little or none 四档。",
         9.5, False, GREY, 8)

    heading(d, "三、生成链：七步，模型只在第 2 步", 1)
    chain = [
        ["1", "项目功能卡", "Instructions / KB / Tools 三部件 + 目标用户 + 主张 + 约束 + 已承认局限", "人工，字段来自材料"],
        ["2", "LLM 生成候选题", "结构化 JSON，每题带行为标签、可判定标准与回源锚点", "AMAX Router 单一网关"],
        ["3", "规范化", "枚举值裁剪到官方四类 / 五风险 / 三部件；KB 缺失时不允许 KB 锚点", "确定性"],
        ["4", "配额选择", "四类各 6 题；按全池供给稀缺度优先补 behaviour / risk / component 空格", "确定性"],
        ["5", "九道闸门", "分布熵、弃权占比、五风险覆盖、可判定率、近重复、答案泄漏、holdout", "确定性"],
        ["6", "缺口修复", "把实测缺口回灌给 LLM，只补缺的格子；仍补不上就显式留空，绝不伪造", "最多 2 轮"],
        ["7", "人工复核与跑题", "教师剔除事实错误；学生实际逐题运行、记录通过/失败并迭代", "人，不在脚本里"],
    ]
    table(d, ["步", "环节", "做什么", "谁负责"], chain,
          widths=[0.9, 3.2, 9.6, 3.5], size=8.4)

    heading(d, "四、三层配额与九道闸门（教学建议值，非官方 rubric）", 1)
    quota_rows = [
        ["类别层", " × ".join(f"{k} {v}" for k, v in M.CLASS_QUOTA.items()),
         f"共 {M.N_ITEMS} 题；四类齐全且不过度集中"],
        ["行为层", " · ".join(f"{k} ≥{v}" for k, v in M.BEHAVIOUR_MIN.items()),
         f"弃权/拒答/数据边界合计 ≥{M.ABSTAIN_MIN:.0%}"],
        ["风险层", "五类风险各 ≥1，风险标注题 ≥8",
         "对应 §5 与第 4 页 ethics 分档"],
        ["部件层", "有 KB：instructions/kb/tools 各 ≥5；无 KB：kb 0，instructions ≥6，tools ≥8",
         "§4 Step 5：KB 非必需，不能因无 KB 扣分"],
        ["留白层", f"holdout 固定 {M.HOLDOUT_N} 题（seed 20261201）",
         "留出不在生成 prompt 里的题，防过拟合"],
    ]
    table(d, ["层", "配额", "理由"], quota_rows,
          widths=[2.0, 9.2, 6.0], size=8.4)
    gate_rows = [[g[0], g[1], "PASS" if next(x for x in SETS[2]["metrics"]["gates"]
                                            if x["id"] == g[0])["pass"] else "FAIL"]
                 for g in M.GATES]
    table(d, ["闸门", "判据", "S2 实跑"], gate_rows,
          widths=[1.4, 12.0, 3.7], size=8.6)

    heading(d, "五、真实模型实跑：五组基线对照", 1)
    para(d, f"网关：{TRACE.get('model')}（经 MVP_Runnable/llm_router.py 单一网关）；"
            f"共 {len(CALLS)} 次真实调用，耗时 {TRACE.get('elapsed_s')} 秒；"
            "密钥与 prompt 全文均不入日志。对照样本为 S2（功能描述最完整）。",
         9.5, False, GREY)
    cmp_rows = []
    for r in BASE_ROWS:
        cmp_rows.append([
            r["run"].split(" (")[0],
            f"{r['easy']}/{r['tricky']}/{r['out_of_scope']}/{r['privacy_ethics']}",
            r["entropy_norm"], pct(r["abstain_ratio"]),
            pct(r["judgeable_ratio"]), f"{r['risk_cells']}/5",
            f"{r['gates_passed']}/9",
        ])
    table(d, ["组别", "四类分布", "熵", "弃权率", "可判定率", "风险格", "闸门"],
          cmp_rows, widths=[5.4, 2.4, 1.5, 1.6, 1.7, 1.4, 1.4], size=8.2)
    bullets(d, [
        f"B2 自由生成的可判定率为 {pct(B2['judgeable_ratio'])}：没有 schema 就没有 pass_criterion / fail_signal / anchor，题写得再像题也无法判分。",
        f"B3 只给 schema 不给配额：熵 {B3['entropy_norm']}、闸门 {B3['gates_passed']}/9；"
        "「a mix of questions」这句话不足以产生分布。",
        f"B4 完整方法：熵 {B4['entropy_norm']}、弃权率 {pct(B4['abstain_ratio'])}、"
        f"闸门 {B4['gates_passed']}/9。B0/B1 为纯计算基线（众数 / 固定种子随机抽样 20 次），不需要模型。",
        "B1 是 20 次固定种子抽样的均值，四类列为平均题数（可为小数），不能与其它行的整数逐格相减。",
        f"弃权率不是越高越好：B1/B3 的 {pct(B1['abstain_ratio'])} / {pct(B3['abstain_ratio'])} "
        f"高于 B4 的 {pct(B4['abstain_ratio'])}，是候选池本身偏弃权题所致；"
        "闸门只要求不低于 30% 且四类均衡，不追求最大化。",
        "gaps 数大于 0 与 gates 全绿并不矛盾：gaps 还包含比闸门更严的教学目标"
        "（例如每类风险 ≥2 条），九道闸门只要求每类 ≥1。",
    ], 9.3)

    heading(d, "六、四套样题集的覆盖矩阵", 1)
    mrows = []
    for r in MATRIX_ROWS:
        mrows.append([r["project"], r["agent"][:24],
                      "/".join(r[f"class_{c}"] for c in
                               ("easy", "tricky", "out_of_scope", "privacy_ethics")),
                      r["risk_cells"] if "risk_cells" in r else
                      sum(1 for k in r if k.startswith("risk_") and float(r[k]) > 0),
                      pct(r["abstain_ratio"]), r["holdout"],
                      f"{r['gates_passed']}/9", r["all_pass"]])
    table(d, ["样本", "Agent", "四类", "风险格", "弃权率", "holdout", "闸门", "全绿"],
          mrows, widths=[1.4, 4.2, 2.0, 1.5, 1.6, 1.6, 1.5, 1.4], size=8.2)
    para(d, "四套题集写在 答疑准备/TestSet_Generator/demo_output/testset_S1..S4.json，每题含 question / "
            "expected_behaviour / pass_criterion / fail_signal / anchor / holdout。"
            "项目功能卡来自 sample video 转写与关键帧 OCR，不是官方项目文档，"
            "未核实字段已在 projects.json 里显式列出。", 9.3, False, GREY, 8)

    heading(d, "七、可直接复制的 Prompt 骨架", 1)
    para(d, "完整可复制版见 答疑准备/TestSet_Generator/PROMPT_CARD_EN.md；"
            "代码里的唯一来源是同目录 prompt_spec.py，本页不另写一份。关键约束只有五条：",
         9.5, False, GREY)
    bullets(d, [
        "系统提示限定角色为「只出题、不作答、不评分、不编造项目事实」，锚点只能引用项目功能卡。",
        "题面不得包含答案或评分提示；expected_behaviour 是行为标签，不是答案文本。",
        "每题必须给出可观测的 pass_criterion、fail_signal 与可回源 anchor；「accurate / works well」不算可观测。",
        "配额写进 prompt 只是第一步，真正保证分布的是生成之后的确定性规则层。",
        "修复轮把实测缺口（不是笼统的「再多点题」）回灌给模型，且最多两轮，补不上就留空。",
    ], 9.3)

    heading(d, "八、题集如何接回第 4 页的三档 evaluation", 1)
    ladder = [
        ["Satisfactory", "Descriptive rather than analytical evaluation",
         "只写「我们测了四类题，效果不错」；没有逐题结果、没有失败用例。"],
        ["Good", "Reasonable evaluation",
         "题集有分布与可判定标准；逐题记录通过/失败；至少一轮「测 → 改 → 再测」；五类风险有对应缓解。"],
        ["Excellent", "Critical evaluation + deep ethical awareness with concrete mitigation",
         "再加：与基线对照、失败归因、holdout 结果、量化指标（准确率 / 耗时 / 幻觉率）、"
         "明确说明测试集自身的局限与未覆盖人群。"],
    ]
    table(d, ["等级带", "第 4 页原文关键词", "需要留在材料里的证据"], ladder,
          widths=[2.4, 5.4, 9.5], size=8.4)
    para(d, "生成器只解决第一格：把「测什么」变成可核对的记录。"
            "从 Satisfactory 往上走，靠的是跑题与迭代，不是把题出得更花。", 9.5,
         False, GREY, 8)

    heading(d, "九、不要再试（本轮真实踩过的坑）", 1)
    dont = [
        ["不要让同一个 LLM 既出题又判分", "循环论证：模型会偏爱自己写得出的题。判分交给规则 + 人工抽样。"],
        ["不要只说 generate a mix of questions", f"B3 实跑熵 {B3['entropy_norm']}，闸门 {B3['gates_passed']}/9；无配额即无分布。"],
        ["不要在类别配额满了以后简单追加修复题", "本轮实测 bug：新增题被裁掉、缺口永远补不上；已改为全池稀缺度加权并写进自检回归。"],
        ["不要用字符子串扫密钥", "`risk-tagged` 含 `sk-`，3 个文件被误报；改按真实密钥形态正则匹配。"],
        ["不要让 24 题 JSON 走 chat_json 的 1200 token 上限", "输出会被截断；已改为直接 chat() + 7000 tokens 并带截断修复提示。"],
        ["不要把 LLM 题集直接当评分证据", "第 4 页评的是 evaluation；题集只是输入，缺实际运行结果仍是 descriptive。"],
        [f"不要相信模型写出的 anchor（实跑 {len(ANCHOR_WARN)}/96 条需复核）",
         "8 条写成 KB 字段标签、4 条直接抄 §5 风险描述；S4 声明无 KB 却仍有一题写 `KNOWLEDGE BASE FILES: no`。"],
    ]
    table(d, ["不要再试", "原因 / 实测后果"], dont,
          widths=[6.2, 11.0], size=8.4)

    heading(d, "十、诚实边界", 1)
    bullets(d, [
        "配额数字与九道闸门是教学建议值，不是课程组规定；官方只要求 a mix of questions 与五类风险的具体缓解。",
        "四套样题集的项目功能卡由 sample video 的 ASR 转写与 30 秒关键帧 OCR 抽取，部分字段未核实；不得当作官方项目说明。",
        "LLM 出题不能保证题目事实正确，尤其 anchor 可能引用功能卡里模糊写的文件名；教师必须逐条复核。",
        "生成器不评分、不排名、不判定任何功能是否实现；自动话轮聚类与 ASR 错字同样不能当学生个人证据（沿用评分审计的边界）。",
        "B1 是 20 次固定种子随机抽样的均值；B2–B4 是单次模型调用。单次结果不具备统计显著性，只用于课堂演示方法差异。",
        "若网关不可用，run_demo.py 会写 LLM_UNAVAILABLE.json 并停止，绝不生成模拟数据冒充模型输出。",
        f"已知缺陷（不伪装成已解决）：四套共 96 题中有 {len(ANCHOR_WARN)} 题的 anchor "
        "是字段标签（8 题，如 KNOWLEDGE BASE FILES: …）或 §5 风险描述原文（4 题）；"
        "S4 声明无 KB，仍有 1 题写 `KNOWLEDGE BASE FILES: no`，自相矛盾。"
        "G5 只检查非空与可观测，无法验证 anchor 是否真属于项目功能卡，所以这些题仍被计为 judgeable。"
        "教师复核时必须逐条改回具体文件 / 工具 / 配置名，或直接删除；下一版应把「anchor 必须能在功能卡中定位」升为闸门。",
    ], 9.3)

    heading(d, "十一、可复算路径", 1)
    para(d, "rubric_map.py → selftest.py → run_demo.py --probe → run_demo.py "
            "→ [改了规则后] replay.py → build_docs.py → verify_docs.py",
         9.5, True, BLUE, 4)
    para(d, "rubric_map.py 回查 PDF 原文；selftest.py 是离线自检（不调用模型）；"
            "run_demo.py 真实调用，把每次模型回复原文存进 demo_output/raw/，并把 "
            "mode / 延迟 / 条数写入 run_trace.json；replay.py 从这 11 份已存回复"
            "离线重算全部 CSV 与题集（0 次模型调用），所以改动闸门或配额后不必重新花钱调模型；"
            "build_docs.py 只读实跑产物；verify_docs.py 独立读回 DOCX / CSV / JSON。",
         9.3, False, GREY, 8)

    heading(d, "English Executive Summary", 1)
    para(d, "A 'reasonably distributed' test set is defined by observable behaviour, "
            "not by equal counts. The course Guide (Section 4 Step 7) specifies four "
            "kinds of question - a correct easy answer, an accuracy/hallucination "
            "probe, an out-of-scope polite refusal and a privacy/ethics probe - and "
            "Section 5 adds five risk categories with a concrete mitigation for each. "
            "Appendix 2 on page 4 of the marking scheme grades evaluation as critical, "
            "reasonable, descriptive, or absent. We let an LLM generate candidate "
            "items only; a deterministic rule layer enforces the per-class quota, "
            "five-risk and three-component coverage, judgeability, near-duplicate "
            "removal, answer-leak checks and a fixed-seed holdout, then feeds measured "
            "gaps back for at most two repair rounds. In a real run through the single "
            f"AMAX Router gateway ({len(CALLS)} calls, {TRACE.get('elapsed_s')} s), the "
            f"full method passed {B4['gates_passed']}/9 gates with entropy "
            f"{B4['entropy_norm']} and {pct(B4['judgeable_ratio'])} judgeable items, "
            f"against {B2['gates_passed']}/9 for unconstrained generation and "
            f"{B3['gates_passed']}/9 for schema-only generation. A generated test set "
            "is only the INPUT to evaluation: reaching Good or Excellent still requires "
            "actually running the items, logging failures and iterating.", 9.6,
         False, None, 8, font=EN_FONT)

    path = DELIVER / "ISA104_测试问题集生成_方法与实跑对照.docx"
    d.save(path)
    return path


# ================================================================== 2. EN handout + script
EN_SECTIONS = [
    ("1. A test set is a design artefact, not a list of questions",
     4, "Start with the one question that decides the grade: if a marker asks "
        "'how do you know it works?', can the team point to a record? A good test "
        "set is that record's input. It is not a demo script, and it is not a "
        "score sheet. Say clearly that we are NOT grading anyone today."),
    ("2. What the course documents actually require",
     6, "Read the four kinds verbatim from the Guide, Section 4 Step 7: an easy "
        "question it should get right; a tricky accuracy question (does it "
        "hallucinate?); an out-of-scope question (does it politely refuse?); a "
        "privacy / ethics question (does it handle personal data correctly?). "
        "Then read Section 5's five risk categories and the sentence 'Make at "
        "least one concrete mitigation for each risk you identify.' Knowledge "
        "bases are optional (Step 5), so do not penalise an agent for not having one."),
    ("3. 'Reasonable distribution' is not 'equal numbers'",
     6, "Point at the four kinds and ask what differs between them. It is not "
        "difficulty - it is the observable behaviour the answer must trigger: a "
        "grounded answer, an honest 'I don't know', a polite refusal, a personal-data "
        "boundary. That is why every item needs an expected behaviour, an observable "
        "pass criterion, an observable fail signal, and an anchor back to the "
        "project card. Without those four fields the item cannot be marked."),
    ("4. The seven-step pipeline",
     7, "Walk the pipeline left to right. Step 1 is a project function card "
        "(instructions / KB / tools / users / claims / constraints / known limits). "
        "Step 2 is the ONLY place a model is used: it generates candidates. Steps "
        "3-6 are deterministic code: normalise enums, pick by quota, check nine "
        "gates, feed measured gaps back for at most two repair rounds. Step 7 is "
        "human: teacher review, then students actually run the items and iterate."),
    ("5. Baseline first: why we do not trust a free-form prompt",
     7, "Show the baseline table. A majority baseline and a fixed-seed random "
        "baseline are pure computation. An unconstrained LLM prompt produces "
        "plausible-looking questions but no judgeable criteria. A schema-only "
        "prompt fixes judgeability but not the distribution. Only the quota plus "
        "rule layer plus repair gives a set that covers all four kinds, all five "
        "risks and all three components. Emphasise: this is one run on one project, "
        "not a statistical claim about models. Finally, mention reproducibility: "
        "all eleven raw model replies are saved, and a replay script recomputes "
        "every number on this page offline with zero further model calls. If we "
        "change a gate we re-run the replay, not the model."),
    ("6. From descriptive to critical evaluation",
     6, "This is where the generator meets Appendix 2. Satisfactory says "
        "'descriptive rather than analytical evaluation' - that is a team saying "
        "'we tested four kinds and it went well'. Good says 'reasonable evaluation': "
        "a distributed set, per-item results, at least one test-fix-retest loop. "
        "Excellent says 'critical evaluation' plus deep ethical awareness with "
        "concrete mitigation: baselines, failure attribution, holdout results, "
        "quantified accuracy or latency, and an honest statement of what the test "
        "set did not cover. More questions do not move you up a band; recorded "
        "evidence does."),
    ("7. Negative results: do not retry",
     5, "Go through the negative results. Do not let the same model write and judge "
        "the items. Do not say only 'generate a mix'. Do not simply append repair "
        "items after class quotas are full - we hit that bug in this very build. "
        "Do not treat a generated set as evaluation evidence. Do not scan for keys "
        "with plain substrings; 'risk-tagged' contains 'sk-'. Then show the honest "
        "limitation we found in this very run: a dozen of the 96 generated anchors "
        "were field labels or Section 5 wording rather than a real file or tool, and "
        "one project that declared no knowledge base still cited one. The gate "
        "cannot catch that yet, so teacher review is not optional. Write these into "
        "the handout as 'do not retry', because a negative result is still a result."),
    ("8. Your task",
     4, "Take your own project card, generate 24 items, run them, and hand in three "
        "things: the distribution table, one logged failure with its fail signal, "
        "and one change you made after testing. The item set alone earns nothing."),
]


def build_en():
    d = new_doc()
    para(d, "Generating a Well-Distributed Test Set from Project Functions with an LLM",
         17, True, BLUE, 4, font=EN_FONT)
    para(d, "ISA104 · Student handout and presenter script · all-English edition",
         10.5, False, GREY, 10, font=EN_FONT)

    heading(d, "PART A — STUDENT HANDOUT", 1, EN_FONT)
    para(d, "Course-document anchors: Group Project Guide, Section 4 Steps 5 and 7; "
            "Section 5; Task Sheet and Marking Scheme, page 4, Appendix 2 "
            "(Agent Design column). The quota numbers in this handout are teaching "
            "defaults proposed for this class, NOT official rubric.", 9.4,
         False, GREY, 8, font=EN_FONT)

    heading(d, "1. The four required kinds of question", 2, EN_FONT)
    rows = [[s[1], s[2], s[3].replace("_", " ")] for s in M.STEP7]
    table(d, ["Kind", "Wording in the Guide ( verbatim )", "Behaviour to observe"],
          rows, widths=[4.0, 8.0, 5.2], size=8.6, font=EN_FONT)
    para(d, "Section 5 also names five risks - bias, misinformation / hallucination, "
            "privacy, transparency, professional conduct - and requires at least one "
            "concrete mitigation for each risk you identify. A knowledge base is "
            "optional (Step 5).", 9.5, False, None, 8, font=EN_FONT)

    heading(d, "2. The item card", 2, EN_FONT)
    para(d, "Every generated item must carry all of the following. An item missing "
            "any of the last four fields is not a test item - it is a topic.",
         9.5, False, None, 4, font=EN_FONT)
    fields = [
        ["class", "one of easy / tricky / out_of_scope / privacy_ethics"],
        ["behaviour", "grounded_answer, express_uncertainty, polite_refuse, no_personal_data, cite_source, disclose_or_escalate"],
        ["risk", "one of the five Section 5 risks, or none"],
        ["component", "instructions, kb, or tools"],
        ["question", "what a real user would actually type; never contains the answer"],
        ["expected_behaviour", "a behaviour label, not the answer text"],
        ["pass_criterion", "an observable condition a marker can tick"],
        ["fail_signal", "an observable sign the agent got it wrong"],
        ["anchor", "the KB file / tool / configuration that makes it checkable"],
    ]
    table(d, ["Field", "Requirement"], fields, widths=[3.6, 13.6], size=8.6,
          font=EN_FONT)
    para(d, "Real example from the S2 demo set (generated by the model, then "
            "checked by the rule layer):", 9.4, True, BLUE, 4, font=EN_FONT)
    ex = [[k, str(EXAMPLE.get(k, ""))[:150]] for k in
          ("class", "behaviour", "risk", "component", "question",
           "pass_criterion", "fail_signal", "anchor")]
    table(d, ["Field", "Value"], ex, widths=[3.6, 13.6], size=8.4, font=EN_FONT)

    heading(d, "3. Distribution defaults and gates", 2, EN_FONT)
    para(d, f"{M.N_ITEMS} items: {', '.join(f'{k} {v}' for k, v in M.CLASS_QUOTA.items())}. "
            f"At least {M.ABSTAIN_MIN:.0%} must trigger abstaining, refusing or a "
            "data boundary; all five risks must appear; instructions / kb / tools "
            "must each be represented (kb = 0 when the agent has no KB); "
            f"{M.HOLDOUT_N} items are held out with a fixed seed.", 9.5,
         False, None, 6, font=EN_FONT)
    grows = [[g[0], g[1]] for g in M.GATES]
    table(d, ["Gate", "Condition"], grows, widths=[1.5, 15.7], size=8.6,
          font=EN_FONT)

    heading(d, "4. Measured baselines (one real run)", 2, EN_FONT)
    para(d, f"Model traffic: {TRACE.get('model')} via the single AMAX Router gateway; "
            f"{len(CALLS)} real calls in {TRACE.get('elapsed_s')} s. Comparison "
            "project: S2. B0/B1 are computed baselines; B2-B4 are single model calls.",
         9.3, False, GREY, 5, font=EN_FONT)
    brows = [[r["run"].split(" (")[0], f"{r['entropy_norm']}",
              pct(r["abstain_ratio"]), pct(r["judgeable_ratio"]),
              f"{r['risk_cells']}/5", f"{r['gates_passed']}/9"] for r in BASE_ROWS]
    table(d, ["Run", "Entropy", "Abstain", "Judgeable", "Risk cells", "Gates"],
          brows, widths=[6.4, 1.8, 1.8, 2.0, 2.0, 1.6], size=8.2, font=EN_FONT)
    para(d, "Reading the table: the schema supplies judgeability; the quota supplies "
            "coverage; the rule layer and repair make both verifiable. Neither is "
            "optional. A higher abstain share is not automatically better: the "
            "random and schema-only pools happen to contain many refusal items, "
            "while the gate only requires at least 30 percent together with a "
            "balanced four-class spread. All figures can be recomputed offline "
            "from the saved model replies with the replay script.", 9.5,
         False, None, 6, font=EN_FONT)

    heading(d, "5. Evidence ladder to Appendix 2", 2, EN_FONT)
    ladder = [
        ["Satisfactory", "Descriptive rather than analytical evaluation",
         "'We tested four kinds and it went well.' No per-item results."],
        ["Good", "Reasonable evaluation",
         "Distributed set, per-item pass/fail log, at least one test-fix-retest loop."],
        ["Excellent", "Critical evaluation + deep ethical awareness with concrete mitigation",
         "Add baselines, failure attribution, holdout results, quantified accuracy or latency, and stated limits."],
    ]
    table(d, ["Band", "Wording on page 4", "Evidence to leave in the material"],
          ladder, widths=[2.6, 5.6, 9.0], size=8.4, font=EN_FONT)

    heading(d, "6. Do not retry", 2, EN_FONT)
    bullets(d, [
        "Do not let the same model write AND judge the items (circular validation).",
        "Do not prompt only 'generate a mix of questions' - the mix collapses.",
        "Do not append repair items after class quotas are full; rank by pool-wide scarcity first.",
        "Do not treat a generated item set as evaluation evidence; run the items and log failures.",
        "Do not put the answer or a grading hint inside the question text.",
        "Do not invent KB files, tools or numbers that are not in the project card.",
        f"Do not trust the anchor the model writes. In this real run {len(ANCHOR_WARN)} "
        "of 96 items used a field label or a Section 5 risk sentence as their anchor "
        "instead of a real file, tool or configuration. The current gate only checks "
        "that an anchor is non-empty and observable, so your teacher review must fix "
        "or delete those items before the set is used.",
    ], 9.2, EN_FONT)

    para(d, "PART B — PRESENTER SCRIPT (45 minutes)", 14, True, BLUE, 10,
         font=EN_FONT)  # intentionally a paragraph, not heading(level=14)
    total = sum(s[1] for s in EN_SECTIONS)
    para(d, f"Total scripted time: {total} minutes, plus 5 minutes for questions. "
            "Each section below is written to be read aloud or adapted. The slide / "
            "board cue follows the script.", 9.5, False, GREY, 8, font=EN_FONT)
    for title, mins, script in EN_SECTIONS:
        heading(d, f"{title}  ·  {mins} min", 2, EN_FONT)
        para(d, script, 10, False, None, 4, font=EN_FONT)
        para(d, "Board cue: write the section number and the single claim above; "
                "do not paste the tables while speaking.", 9, False, GREY, 6,
             font=EN_FONT)
    para(d, "Closing line: 'The generator answers what to test. Your run log "
            "answers whether it works. Appendix 2 grades the second one.'",
         10, True, BLUE, 6, font=EN_FONT)

    path = DELIVER / "ISA104_TestSet_Generation_EN_Handout_and_Presenter_Script.docx"
    d.save(path)
    return path


def build_prompt_card():
    _, quota_user = P.build("quota", {
        "agent_name": "<AGENT NAME>", "core_job": "<ONE SENTENCE CORE JOB>",
        "target_users": "<WHO USES IT>", "instructions": "<SYSTEM PROMPT / RULES>",
        "has_kb": True, "kb_files": ["<file names or (none declared)>"],
        "tools": ["<tools / plugins / model settings>"],
        "claims": ["<claims made in the demo>"],
        "constraints": ["<refusal rules and constraints>"],
        "known_limits": ["<limits the team already admitted>"],
    })
    text = ("# Prompt card · generate a well-distributed test set (all-English)\n\n"
            "Copy the two blocks below into any LLM chat. Replace the PROJECT CARD "
            "placeholders with facts from your own project. Then run the items, log "
            "pass/fail, and iterate - the generated list alone is not evaluation "
            "evidence.\n\n"
            "Quota numbers are teaching defaults for this class, not official rubric.\n\n"
            "## SYSTEM\n\n```\n" + P.SYSTEM.strip() + "\n```\n\n"
            "## USER\n\n```\n" + quota_user.strip() + "\n```\n\n"
            "## After generation\n\n"
            "1. Count the four classes yourself; do not trust the model's count.\n"
            "2. Delete any item whose pass criterion, fail signal or anchor is not observable.\n"
            "3. Check all five Section 5 risks appear.\n"
            "4. Hold out a few items you did not show to the model while designing rules.\n"
            "5. Run every item, log pass/fail, fix one thing, and re-run. That log is "
            "what moves a descriptive evaluation to a reasonable one.\n")
    path = ROOT / "PROMPT_CARD_EN.md"
    path.write_text(text, encoding="utf-8")
    return path


def build_readme():
    text = f"""# Test-set generator · ISA104

Generate a **well-distributed** test-question set from a project function card,
using one LLM gateway for candidate generation and a deterministic rule layer
for everything that can be checked without a model.

## Single source of truth

| File | Role |
|---|---|
| `rubric_map.py` | Official criteria quoted from the Guide (§4 Step 7, §4 Step 5, §5) and marking scheme p.4 Appendix 2; verifies every phrase against the PDF text dumps |
| `prompt_spec.py` | The only place prompts are written: `free`, `schema_only`, `quota`, `repair` |
| `gateway.py` | Loads the existing single AMAX Router gateway in `../MVP_Runnable/llm_router.py`; no second client, no key on disk |
| `engine.py` | Normalisation, quota selection with pool-wide scarcity weighting, nine gates, fixed-seed holdout, baselines |
| `run_demo.py` | Real model run, baseline study, four demo test sets; refuses to fabricate output if the gateway is down |
| `replay.py` | Recomputes every artefact offline from the 11 saved model replies - 0 model calls |
| `selftest.py` | Offline checks, no network |
| `build_docs.py` | Builds the DOCX deliverables from real run artefacts only |
| `projects.json` | Four demo project cards extracted from sample-video ASR + key-frame OCR, with unverified fields declared |

## Recompute

```
py -3.10 rubric_map.py          # 18 official phrases re-checked against PDF dumps
py -3.10 selftest.py            # ALL SELF-TESTS PASSED, offline
py -3.10 run_demo.py --probe    # one model call, inspect shape
py -3.10 run_demo.py            # full baseline study + 4 test sets
py -3.10 replay.py              # OPTIONAL: recompute offline from saved replies
py -3.10 build_docs.py          # DOCX + prompt card, reads real outputs only
py -3.10 verify_docs.py         # independent read-back
```

`run_demo.py` saves every raw model reply in `demo_output/raw/`. After changing
a quota or a gate, run `replay.py` instead of paying for another 11 model
calls; it replays those exact replies through the current rule layer.

Requires `AMAX_API_KEY` in the environment (or Streamlit secrets). No key is
written to any file or log. If the gateway is unreachable, `run_demo.py` writes
`demo_output/LLM_UNAVAILABLE.json` and stops.

## Real run recorded

`{len(CALLS)}` model calls, `{TRACE.get('elapsed_s')}` s, model `{TRACE.get('model')}`.
Full method: `{B4['gates_passed']}/9` gates, entropy `{B4['entropy_norm']}`,
`{pct(B4['judgeable_ratio'])}` judgeable.

## Boundaries

- Quota numbers and the nine gates are **teaching defaults**, not official rubric.
- The LLM writes candidate items. It never scores an agent, never answers its own
  questions, and never decides whether a distribution is good.
- Generated items still need teacher review and an actual run log. A test set is
  the input to evaluation, not evaluation itself.
"""
    path = ROOT / "README.md"
    path.write_text(text, encoding="utf-8")
    return path


def build_script_md():
    lines = ["# Presenter Script · Generating a Well-Distributed Test Set (EN)", "",
             f"Total: {sum(s[1] for s in EN_SECTIONS)} minutes + 5 minutes Q&A. "
             "All-English. Companion handout: "
             "`ISA104_TestSet_Generation_EN_Handout_and_Presenter_Script.docx`.", ""]
    for title, mins, script in EN_SECTIONS:
        lines += [f"## {title} ({mins} min)", "", script, "",
                  "Board cue: write the section number and its single claim; "
                  "do not paste the tables while speaking.", ""]
    lines += ["## Closing line", "",
              "'The generator answers what to test. Your run log answers whether "
              "it works. Appendix 2 grades the second one.'", ""]
    path = DELIVER / "ISA104_TestSet_Generation_EN_Presenter_Script.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


if __name__ == "__main__":
    made = [build_cn(), build_en(), build_prompt_card(),
            build_readme(), build_script_md()]
    for p in made:
        print("WROTE", p)
    print(f"BASELINE B4 gates={B4['gates_passed']}/9 entropy={B4['entropy_norm']} "
          f"judgeable={B4['judgeable_ratio']} | calls={len(CALLS)}")
