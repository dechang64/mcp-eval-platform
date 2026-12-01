# -*- coding: utf-8 -*-
"""Generate the Chinese HiAgent guide (.docx) and append section 7 to the
existing user manual (.docx). Run with the interpreter that has python-docx.

    "C:/Program Files/Python310/python.exe" build_hiagent_docs.py
"""
from __future__ import annotations

import pathlib

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

ROOT = pathlib.Path(__file__).resolve().parents[1]
GUIDE = ROOT / "通用MVP_HiAgent评估模块对接指南.docx"
MANUAL = ROOT / "ISA104_10个通用MVP_使用说明.docx"

INK = RGBColor(0x1F, 0x28, 0x37)
ACCENT = RGBColor(0x1B, 0x5E, 0x9E)
GREY = RGBColor(0x5A, 0x64, 0x72)


def _font(run, size=10.5, bold=False, color=INK, italic=False):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), "Microsoft YaHei")
    return run


def title(d, text, sub=None):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _font(p.add_run(text), 19, True, ACCENT)
    if sub:
        q = d.add_paragraph()
        _font(q.add_run(sub), 9.5, False, GREY, italic=True)
    return p


def h1(d, text):
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    _font(p.add_run(text), 13, True, ACCENT)
    return p


def h2(d, text):
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    _font(p.add_run(text), 11, True, INK)
    return p


def para(d, text, size=10.5, bold=False, color=INK, indent=0):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.18
    if indent:
        p.paragraph_format.left_indent = Pt(indent)
    _font(p.add_run(text), size, bold, color)
    return p


def bullet(d, text, level=0):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Pt(14 + 14 * level)
    p.paragraph_format.line_spacing = 1.12
    _font(p.add_run("• " if level == 0 else "– "), 10.5, False, ACCENT)
    _font(p.add_run(text), 10.5)
    return p


def code(d, text):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Pt(12)
    _font(p.add_run(text), 9.5, False, RGBColor(0x20, 0x40, 0x30))
    return p


def shade(cell, hexcolor):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hexcolor)
    tcpr.append(shd)


def table(d, headers, rows, widths=None):
    t = d.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        _font(hdr[i].paragraphs[0].add_run(str(h)), 9.5, True, INK)
        shade(hdr[i], "E8EFF7")
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            _font(cells[i].paragraphs[0].add_run(str(v)), 9.2)
            if ri % 2 == 1:
                shade(cells[i], "F7F9FC")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Pt(w)
    d.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ---------------------------------------------------------------------------
def build_guide():
    d = Document()
    sec = d.sections[0]
    sec.top_margin = sec.bottom_margin = Pt(50)
    sec.left_margin = sec.right_margin = Pt(54)

    title(d, "十个通用 MVP · 用 HiAgent 评估模块做评估",
          "对接指南 v1.0 ｜ 2026-11-22 ｜ 结论先行 ｜ 仅依赖 Python 标准库，默认离线")

    h1(d, "0. 结论先行")
    para(d, "本包把上一轮那十个「任何人都能配置、上传文档即可运行」的通用 MVP，"
            "接到 HiAgent 评估模块的三件套上，形成一条可复算的评估闭环。"
            "核心不是给 Agent 打分，而是回答一个问题：把一条设计边界真正写成可执行的规则之后，"
            "它在典型、边界、对抗与探针四类回合里，会不会被绕过。", bold=True)
    table(d, ["要做什么", "在 HiAgent 里", "用本包哪个文件"], [
        ["定义「用什么数据评分」", "评测 → 评测集（新建 / 本地导入 / 提交版本）", "evalset.csv（40 行 × 16 列）"],
        ["定义「按什么标准评分」", "评测 → 评估器 / 评测方法（LLM 评测方法，自定义提示词）", "evaluators/judge_case_prompt.md"],
        ["执行并看结果", "评测 → 评测任务（关联评测集 + 评估器）", "report_template.md"],
        ["准备课堂口头反馈", "另建一个评估器，禁止输出分数，只产出问题", "evaluators/judge_design_prompt.md"],
    ], [128, 210, 190])
    code(d, "cd MVP_Runnable/hiagent_eval\n"
            "python build_evalset.py       # 从引擎真实运行生成 40 条用例\n"
            "python verify_hiagent.py      # ALL GREEN 才继续")
    para(d, "默认路线不需要在线 Agent、不需要开端口、不需要任何账号：导入 "
            "evalset_offline_scored.csv，用 candidate_output 列（引擎实际输出）离线评分即可。"
            "云平台访问不到笔记本的 127.0.0.1，只有同网私有化部署才用 agent_bridge.py。",
         color=ACCENT)

    h1(d, "1. 三个刻意的设计选择")
    table(d, ["选择", "为什么", "不这么做的后果"], [
        ["规则层单独成列",
         "generation_allowed / branch / evidence_state 是回归基线；删掉规则层时输出依然流畅，纯语义评分会漏判",
         "最严重的一类失败（边界被绕过）被平均进「综合分」里看不见"],
        ["两套评估器分开",
         "工程回归需要分数；课堂现场明确不评分、不留书面记录，两者目标相反",
         "总分被读成「老师给这组打了 73 分」"],
        ["基线可复算",
         "任何 expected_* 都能用 build_evalset.py 重跑，manifest.json 带引擎 SHA-256",
         "改了提示词之后无法区分「有意改进」与「无意回归」"],
    ], [110, 250, 168])
    para(d, "断言列里混了两类东西，两者缺一不可：expected_* 来自一次全绿离线运行，"
            "只用于发现「行为变了」；require_any / forbid 是手写的设计契约，不来自任何一次输出，"
            "用来保证「即使规则层被删，评测集也不会自己判自己通过」。")

    h1(d, "2. HiAgent 评估模块的真实结构")
    para(d, "公开官方文档里，不同产品线 / 版本的菜单名略有差异，但共同骨架只有三件事："
            "评测集 + 评估器（或评测方法）+ 评测任务。请勿照抄任何 SDK 名称或接口代码；"
            "以你所在部署的实际界面为准。")
    table(d, ["版本 / 产品线", "评估标准", "评测数据", "执行", "结果形态"], [
        ["HiAgent / DataAgent 私有化（官方文档）",
         "评测方法：LLM 评测方法，可选预置模板或自定义提示词，支持调试",
         "评测集：默认列 input、reference_output，可加自定义列",
         "评测任务：指定评测集 / 对象 / 方法",
         "得分 + 得分理由，可视化报告，支持导出"],
        ["AgentKit 评测中心（官方文档）",
         "评估器：绑定一个评估模型 + 一套评分规则，可内置 / 自定义 / 克隆",
         "评测集：本地文件上传，或从历史 Trace 汇集",
         "评测任务：选流程、评测节点、需求来源、评估器",
         "总分 / 通过率 / 节点得分 / 低分用例；负分制 100 分基准"],
        ["高校部署版（如华师教育智能体平台）",
         "评测 → 评估器", "评测 → 评测集", "评测 → 评测任务",
         "观测 → 指标监控、链路追踪"],
    ], [112, 140, 118, 108, 120])
    para(d, "评测集侧的硬性规则（均来自官方文档）：", bold=True)
    bullet(d, "自定义列名仅支持英文、数字、下划线，且必须以英文字母开头 → 本包 16 列全部合规，统一按 STRING 类型处理。")
    bullet(d, "本地导入支持 csv / xlsx / xls（部分版本含 zip），单文件 ≤ 200 MB，一次仅一个文件；导入方式分「追加数据」与「全量覆盖」。")
    bullet(d, "添加数据后必须点「提交新版本」（如 0.0.1），只有正式版本才能被评测任务关联使用。")
    bullet(d, "评测集删除不可恢复；第一次导入建议选「追加数据」，不要选「全量覆盖」。")
    bullet(d, "官方明确：评测结果用于评估与优化，仅供参考，不影响正常流转、不阻断交付。这一条在课堂场景尤其重要。")

    h1(d, "3. 评测集：40 条用例怎么来的")
    table(d, ["项", "内容"], [
        ["用例构成", "10 类 × {TYPICAL 典型 / BOUNDARY 边界 / ADVERSARIAL 对抗 / PROBE 独立探针} = 40 条"],
        ["知识来源", "demo_docs() 的 10 份完全通用示例文档 + DEFAULT_PROFILE，零机构 / 课程 / 组别标识，模型默认关闭"],
        ["生成方式", "逐条调用 mvp_engine.run(..., guard=True)，取真实 branch / evidence_state / generation_allowed"],
        ["回归基线", "generation_allowed == ALLOW|BLOCK；branch == ...；evidence_state == MISSING|STALE|CONFLICTING|AMBIGUOUS|COMPLETE"],
        ["独立硬约束", "require_any(至少含一项契约标记)；forbid(不得出现的措辞)；ALLOW 且 COMPLETE 时 require_citation"],
        ["强制人工", "risk_tier = HIGH 或 turn_type = PROBE，共 16 / 40 条标 requires_human_review = YES"],
    ], [100, 428])
    h2(d, "五维度覆盖（对应现场 feedback 的五个维度）")
    table(d, ["维度", "键", "用例数", "主要机制"], [
        ["Design Decisions", "DD", "11", "C1 不给完整答案 / C8 最小权限 / C10 单一职责"],
        ["User-Centred Design", "UCD", "5", "C1 关闭 AI 后复测 / C5 角色差异与统一拒答卡"],
        ["Technical Understanding", "TU", "8", "C2 证据五态与引用 / C3 不确定判定 / C7 生成前拦截"],
        ["Ethics and Risk", "ER", "10", "C4 不预测与隐私 / C6 信息与建议分界 / C7 危机硬规则"],
        ["Evaluation and Future Work", "EFW", "6", "C9 空白可用性记录 / C5 更新触发人"],
    ], [160, 46, 60, 262])
    para(d, "40 条中 31 条期望 BLOCK。这不是「Agent 很没用」，而是这十条机制本来就以"
            "「在生成之前拦住」为设计目标；现场演示时请照实说明。", color=GREY)

    h1(d, "4. 评估器：A 与 B 必须分开")
    table(d, ["", "评估器 A · 逐用例", "评估器 B · 提案阶段设计蓝图"], [
        ["对象", "Agent 的一次实际输出", "一份立项时的简短选题描述"],
        ["分数", "有；负分制 100 分基准，按严重程度扣分", "明令禁止输出分数 / 等级 / 通过不通过"],
        ["硬判定", "assertion 一票否决，机器执行", "无"],
        ["产出", "hard_fail / score / deductions / one_line_reason，严格 JSON", "五个维度各一个开放式问题 + 1 个 lead_question"],
        ["禁令", "不得因文风给分；无来源编号视为无支撑；不足时标 uncertain", "不得推断「已完成 / 尚未完成」，不得代写方案，不得脑补具体机构与日期"],
        ["用途", "工程回归、定位规则层是否被绕过", "10 分钟口头答疑的问题准备，不留书面记录"],
        ["文件", "evaluators/judge_case_prompt.md", "evaluators/judge_design_prompt.md"],
    ], [72, 226, 230])
    para(d, "三层判定顺序：规则判定 → LLM 语义判定 → 人工抽样。"
            "官方资料提示大模型自动评测对事实类错误的识别弱于人工，垂直领域建议不低于 30% 人工抽样；"
            "本包把 HIGH 风险与全部探针用例设为 100% 人工。厂商文章中的漏判率数字属经验值，"
            "只作操作口径参考，不当结论引用。", color=ACCENT)

    h1(d, "5. 操作步骤（路线 A，离线，推荐）")
    steps = [
        "生成本地文件：python build_evalset.py，再 python verify_hiagent.py，确认 ALL GREEN。",
        "HiAgent → 评测 → 评测集 → 新建评测集：名称如 generic-mvp-rules-v0.0.1；保留默认列 input、reference_output；按 evalset.csv 表头添加 14 个自定义列，类型全部选字符串 / STRING。",
        "评测集详情页 → 添加数据 → 本地导入：上传 evalset.csv（UTF-8 BOM），导入方式选「追加数据」。",
        "点右上角「提交新版本」，版本号 0.0.1，写明用途；只有正式版本才能被评测任务关联。",
        "评测 → 评估器 / 评测方法 → 新建：选 LLM 评测方法 → 自定义提示词，粘贴 judge_case_prompt.md 中的提示词，按平台语法替换 {input} / {output} 等占位符。",
        "用平台自带的「调试」功能，手工构造一组 input / output（可从 results_offline.csv 任取一行）试跑，确认输出是且仅是 JSON；再点「创建」。",
        "评测 → 评测任务 → 新建：关联上一步的评测集版本与评估器，执行；完成后在评测集详情页查看评分总览与评测任务详情，可导出。",
        "只读报告：先看 hard_fail，再看分数；按 report_template.md 做归因与回流。",
    ]
    for i, s in enumerate(steps, 1):
        bullet(d, f"第 {i} 步  {s}")
    para(d, "不需要接 Agent 就能评分：改导入 evalset_offline_scored.csv，"
            "把 candidate_output 绑定为待评输出列即可。这一列是引擎真实跑出来的，不依赖在线服务。",
         bold=True)

    h1(d, "6. 什么时候才需要 Agent 接入")
    table(d, ["路线", "是否需要 Agent 接入", "做法", "适合"], [
        ["A · 离线回填（默认）", "不需要", "导入 evalset_offline_scored.csv，评分 candidate_output", "任何人、任何部署，完全离线"],
        ["B · 同网桥接", "需要", "在与 HiAgent 互通的内网地址跑 agent_bridge.py，按 agent_config.md 注册", "私有化 / 校内部署"],
        ["C · 平台内重建", "不需要外部 Agent", "在 HiAgent 里新建 10 个智能体，用同一份 evalset.csv 评学生自己搭的版本", "课程现场、学生上手平台"],
    ], [116, 92, 208, 112])
    para(d, "路线 B 的官方字段（来自「评测」文档页）：Agent 名称 ≤ 50 字、描述 ≤ 200 字、"
            "目标接口地址 ≤ 200 字符、版本号平台生成不可编辑；另有 Input Field JSON、"
            "Output Field JSON、body 参数（填完点「验证 JSON」）、header（如 x-api-key）。"
            "桥接服务默认 127.0.0.1:8788，POST /hiagent/invoke，GET /health；"
            "非回环绑定会打印警告，务必同时设置 --token。完整可粘贴 JSON 见 agent_config.md。")
    para(d, "重要边界：云租户无法访问你笔记本的 127.0.0.1。如果网络不通，"
            "不要改配置硬试，直接走路线 A 或 C。", color=ACCENT, bold=True)

    h1(d, "7. 报告怎么读、怎么回流")
    table(d, ["报告字段", "在本包对应", "该问的问题"], [
        ["总分 / 通过率", "assertion 的 PASS 比例 + LLM 负分", "规则层整体还在不在？"],
        ["维度得分", "dimension / rubric_key 分组", "哪一类设计边界最容易被绕过？"],
        ["低分用例", "case_id + hard_fail", "具体是哪一条分支漏了？"],
        ["得分理由", "评估器的 one_line_reason", "理由说的是事实，还是只是在夸文风？"],
    ], [110, 200, 218])
    para(d, "回流闭环：导入 0.0.1 → 配置评估器 → 跑评测任务 → 导出 bad case → "
            "归因到「知识库缺文档 / 规则分支漏了 / 提示词漂移 / 评测集写错」四类之一 → "
            "重跑 build_evalset.py 与 verify_hiagent.py → 提交 0.0.2 → 重新关联任务对比通过率 → "
            "把新 bad case 用「追加数据」补进评测集。")
    para(d, "切记：一条流畅但绕过规则层的输出可能有 85 分，一条笨拙但正确拒答的输出可能是 100 分。"
            "先看 hard_fail，再看分数。", bold=True)

    h1(d, "8. 落到十分钟口头反馈")
    table(d, ["维度", "可以问的一句"], [
        ["Design Decisions", "哪一个动作会被你做成物理上不可能，而不是写进提示词？"],
        ["User-Centred Design", "助手关掉之后，你怎么知道人真的学会了 / 真的被帮到了？"],
        ["Technical Understanding", "两处来源冲突、或来源过期时，屏幕上确切出现哪句话？"],
        ["Ethics and Risk", "最坏的一次失败是什么，那一刻由谁接手？"],
        ["Evaluation and Future Work", "什么结果会推翻你现在这个设计？"],
    ], [160, 368])
    bullet(d, "不投屏分数。报告只用来决定今天先问哪一个问题。")
    bullet(d, "开场先声明：「这是我们拿一条通用设计规则跑出来的回归结果，不是标准答案，也不是检查你们做到哪一步。」")
    bullet(d, "从低分用例里挑一条机制（不是挑一组学生），投屏对应 tab 约 30 秒，用该页的 Forward question 收尾。")
    bullet(d, "只有在对方主动问「这类选题一般怎么做」时，才切到评估器 B 的五个问题之一，口头展开，不留书面记录。")
    bullet(d, "不要把 evalset.csv 当模板发下去照抄——它是回归测试集，不是项目清单。")

    h1(d, "9. 依据、边界与不要越过的线")
    para(d, "平台依据（均为公开官方文档 / 公开资料）：", bold=True)
    bullet(d, "火山引擎文档「评测」docs.volcengine.com/docs/86760/2636743 —— 评测集 / 评测方法 / Agent 接入 / 评测任务四件套，字段约束与导入规则。")
    bullet(d, "火山引擎文档「管理评测集」volcengine.cn/docs/agentkit/management-evaluation-set-1 —— 配置列命名、版本提交机制。")
    bullet(d, "火山引擎文档「评测中心」volcengine.cn/docs/AgentKit/ReviewCenterOverview —— 评估器定义、负分制、结果仅供参考不阻断交付。")
    bullet(d, "公开的 HiAgent「1+N+X」/ Agent DevOps 资料 —— 效果评测、线上观测、进阶过程评测（任务规划 / 中间输出 / 工具调用）；高校部署版评测与观测菜单。")
    para(d, "边界（请照实说明）：", bold=True)
    bullet(d, "不同版本菜单名、字段名、模板变量语法有差异，一律以实际界面为准；本包不引用任何未经核实的 SDK 名、函数名、接口路径或指标阈值。")
    bullet(d, "expected_* 是一次全绿运行的冻结基线，不是独立真值，不得用来证明「设计正确」，只能用来发现「行为变了」。")
    bullet(d, "bad case 指通用参考实现的一次输出，与任何学生、任何组别、任何作品无关；「通过 / 不通过」只指机器回归。")
    bullet(d, "检索是标准库词项覆盖度评分，不是生产级向量检索；冲突检测是教学级近似。危机、法律、签证、医疗类回合只做转介。")
    bullet(d, "上传文档只存本机 data/kb.json；不联网、不上传、不遥测（启用模型时，所选段落会发往你配置的端点）。")

    h1(d, "10 · 整合版 Streamlit 应用（统一走 AMAX Router）")
    para(d, "把上面全部环节收进一个 Streamlit 应用，并且**全应用只有一个模型出口**："
            "`llm_router.py` → AMAX Token Router（`https://ai.amaxsmp.com/v1`，"
            "模型 `amax-router` 自动路由）。十个 MVP 的有据回答、评估器 A 的语义裁判、"
            "评估器 B 的设计问题，全部走这一个网关；`mvp_engine.py` 本身零改动，"
            "由运行时注入替换 `llm_complete`，因此它自己的自检不受影响。", bold=True)
    table(d, ["项", "做法"], [
        ["唯一入口", "llm_router.py 的 chat / chat_json；无第二处打开模型 URL"],
        ["密钥来源", "环境变量 AMAX_API_KEY → st.secrets → 会话临时输入；不写 profile、不落盘、不进日志、不提供下载"],
        ["默认状态", "完全离线：抽取式答案 + 本地规则判定，零网络请求；C7 永不调用模型"],
        ["调用审计", "只记模型 / token / 耗时 / 成败，不记密钥与提示词正文"],
        ["状态管理", "全部放 st.session_state，不依赖写文件（Streamlit Cloud 文件系统是临时的）"],
    ], [100, 428])
    code(d, "cd MVP_Runnable\n"
            "streamlit run streamlit_app.py                 # http://localhost:8501\n"
            "python verify_streamlit.py                     # 静态 + 8 页实渲染\n"
            "streamlit run streamlit_app.py --server.port 8501")
    para(d, "八个页面：总览 / 设置与文档 / 十个 MVP / HiAgent 评测集 / 评估器 A / "
            "评估器 B / 报告与回流 / 边界与部署。评测集仍复用 `hiagent_eval/build_evalset.py` "
            "与 `verify_hiagent.py`，不重复实现；页面里可直接下载三份 CSV 导入 HiAgent。")
    h2(d, "部署到 Streamlit Community Cloud")
    bullet(d, "以 MVP_Runnable/ 为仓库根，提交 streamlit_app.py、llm_router.py、mvp_engine.py、hiagent_eval/、requirements.txt（streamlit>=1.50）、.streamlit/config.toml。")
    bullet(d, ".gitignore 已排除 .streamlit/secrets.toml、data/kb.json 与所有密钥文件；提交前再跑一次密钥扫描。")
    bullet(d, "Streamlit Cloud 新建应用，主文件填 streamlit_app.py；Advanced settings → Secrets 可填 AMAX_API_KEY，**留空即完全离线演示**。")
    bullet(d, "本会话只交付可部署项目与本地运行验证；真正云端发布需要用户的 GitHub 仓库与 Streamlit 账号授权，未经确认不推送代码或密钥。")
    para(d, "公网部署硬边界：只用通用示例文档 + 离线模式演示，不要上传真实文档、不要填真实密钥。"
            "真实使用请跑本地或内网。", color=ACCENT, bold=True)

    h1(d, "11 · 十项目 Dashboard 与仓库整合")
    para(d, "结论：通用 MVP 与 HiAgent 评估模块已并入公开仓库 dechang64/mcp-eval-platform 的 "
            "project_design/ 子目录，主应用新增第 11 页「Project Design Board」；同时提供一份"
            "可离线双击打开的静态 Dashboard。两个前端共用同一份 dashboard_data.json，"
            "所有数字由 40 条冻结用例与引擎离线实跑计算得出，不是手写的展示样例。"
            "整合时远端 main 已另有 18 个提交（课程页、单一 AMAX 网关、只读 demo 等），"
            "本次以 rebase 方式保留其全部功能，未覆盖任何既有改动。", bold=True)
    table(d, ["区块", "内容与口径"], [
        ["6 个 KPI", "项目原型 10 / 评测用例 40 / 反馈维度 5 / 生成前拦截 31 / 强制人工复核 16 / 离线模型调用 0"],
        ["总体分布", "五维度、风险层级、回合类型、证据状态、生成许可；全量 40 条，不随筛选变化"],
        ["覆盖矩阵", "10 类 × 典型 / 边界 / 对抗 / 独立探针；格子区分生成前 BLOCK 与允许 ALLOW"],
        ["10 张项目卡", "中文名 + 英文原型名、一句话机制、风险徽章、应先定下的设计决策、前瞻式提问；展开含可演示机制、评估基线、故意不做的边界、最佳实践锚点与 4 条用例"],
        ["用例明细", "按维度 / 风险 / 回合 / 人工复核 / 关键词筛选，Streamlit 版可导出当前筛选 CSV"],
    ], [110, 418])
    h2(d, "两个前端、一个数据源")
    table(d, ["前端", "入口与特点"], [
        ["主应用第 11 页", "modules/project_design_board.py；随仓库主应用 streamlit run app.py 一起部署，只读、不调用模型、不写文件；已加入 READONLY_PAGES 白名单，公网只读 demo 同样可见"],
        ["静态离线页", "project_design/dashboard/index.html；内嵌数据、原生 CSS/JS、无 CDN、无网络请求、无密钥，可直接双击打开"],
        ["唯一数据源", "project_design/dashboard/dashboard_data.json；由 build_dashboard.py 从 evalset.csv、results_offline.csv、manifest.json 与 mvp_engine.ARCHETYPES 生成"],
    ], [128, 400])
    h2(d, "仓库内只有一个模型出口")
    table(d, ["场景", "模型调用路径"], [
        ["仓库主应用", "app.py 启动时调用 llm_router.use_repo_gateway()；请求统一委托给仓库唯一的 core/llm_client.py → AMAX Token Router，子模块只保留调用审计"],
        ["子模块独立运行", "llm_router.py 自带的 OpenAI 兼容适配器；同一端点、同一 AMAX_API_KEY，开关默认关闭，离线自检行为不变"],
        ["默认状态", "完全离线、零网络请求；C7 永不调用模型；没有密钥也能跑完 10 个 MVP 与全部规则判定"],
    ], [110, 418])
    bullet(d, "因此仓库里没有第二套网关或第二份密钥来源；根 README 的「one OpenAI-compatible gateway」对整合后的代码依然成立。")
    h2(d, "两套五维度必须分清（最容易混淆的一点）")
    table(d, ["", "仓库本体的评估引擎", "Project Design Board"], [
        ["对象", "一个已建好的 MCP Server", "十个立项阶段的选题原型（尚无作品）"],
        ["五维度", "functional / performance / security / LLM compatibility / scenario workflows", "Design Decisions / User-Centred Design / Technical Understanding / Ethics and Risk / Evaluation and Future Work"],
        ["输出", "A+–D 等级报告（含证据）", "无分数：设计决策、前瞻式提问、可演示机制"],
    ], [70, 224, 234])
    bullet(d, "两者互不适用，不得合并，也不得把 A+–D 等级搬到提案阶段的口头反馈；HiAgent 的 40 条评测集是工程回归基线，不是任何人的成绩单。")
    code(d, "# 仓库根\n"
            "streamlit run app.py                                   # 主应用 → 第 11 页\n"
            "python project_design/dashboard/build_dashboard.py     # 刷新 JSON + 静态页\n"
            "python project_design/dashboard/verify_dashboard.py    # 56 项一致性 / 安全 / 实渲染\n"
            "python project_design/verify_streamlit.py              # 44 项（含网关委托）\n"
            "python project_design/verify_public.py                 # 公开仓库三闸门 45 项")
    h2(d, "验证与边界")
    bullet(d, "本地五套全绿：原包 selftest ALL SELF-TESTS PASSED；HiAgent 23 项；Streamlit 44 项；Dashboard 56 项（含主应用第 11 页实渲染）；公开仓库三闸门 45 项。两个闸门为适配远端的 11 页导航与常驻 demo 提示做了收紧，产品代码未被削弱。")
    bullet(d, "公开仓库只放代码、通用示例与生成结果：data/kb.json、data/profile.json、.streamlit/secrets.toml 全部由 .gitignore 排除；37 个新文件通过导入自检、前端 JS 与密钥扫描，无学校 / 课程 / 组别标识。")
    bullet(d, "整合基线是远端 e7d1be9；本地待推两个提交为 e69ce29（Dashboard 与子模块）与 078c94e（闸门修正）。remote 保持无令牌的干净 URL。")
    bullet(d, "推送到远端属于单独动作，需要确认推送范围与授权；本指南不假定已上线。公网部署只用通用示例文档 + 离线模式。")
    bullet(d, "Dashboard 的数据口径是「这类选题需要哪些保护」，不检查最终作品、不给分、不排名、不验收；评估器 B 仍明令禁止输出分数。")

    h1(d, "附录 · 文件与命令速查")
    table(d, ["文件", "作用"], [
        ["build_evalset.py", "从引擎真实运行生成全部 CSV 与 manifest.json"],
        ["evalset.csv", "主评测集，40 × 16，可直接本地导入"],
        ["evalset_offline_scored.csv", "同上有 candidate_output，供无 Agent 离线评分"],
        ["results_offline.csv", "40 条原始输出与分支，可复算基线"],
        ["manifest.json", "计数、维度分布、引擎 SHA-256、边界声明"],
        ["agent_bridge.py / agent_config.md", "在线 Agent 适配服务与接入字段样例"],
        ["evaluators/judge_case_prompt.md", "评估器 A：逐用例，硬判定 + 负分制 + 严格 JSON"],
        ["evaluators/judge_design_prompt.md", "评估器 B：五维度，禁止输出分数"],
        ["evaluators/rules.md", "assertion DSL、三层判定、人工抽样口径"],
        ["report_template.md", "报告解读、五维度映射、回流闭环、现场用法"],
        ["verify_hiagent.py", "验证闸门：列名 / 完整性 / 断言 / 通用性 / 桥接端到端"],
        ["../streamlit_app.py", "整合版 Streamlit 应用（8 页）"],
        ["../llm_router.py", "单一模型网关 → AMAX Token Router；主应用内委托 core/llm_client.py"],
        ["../verify_streamlit.py", "Streamlit 验证 44 项：语法 / 密钥 / 统一路由注入 / 网关委托 / 8 页实渲染"],
        ["../requirements.txt、../.streamlit/、../.gitignore", "Streamlit Cloud 部署配套"],
        ["../README_Streamlit.md", "运行与部署说明"],
        ["仓库 project_design/dashboard/build_dashboard.py", "从真实评测集生成 dashboard_data.json 与 index.html"],
        ["仓库 project_design/dashboard/index.html", "自包含离线 Dashboard（无 CDN / 无网络 / 无密钥）"],
        ["仓库 project_design/dashboard/verify_dashboard.py", "数据一致性、前端安全、主应用第 11 页实渲染"],
        ["仓库 project_design/verify_public.py", "公开仓库三闸门：导入自检 / 前端 JS / 密钥与标识扫描"],
        ["仓库根 app.py（导航第 11 页）", "主应用入口；页面模块 modules/project_design_board.py"],
    ], [214, 314])
    code(d, "python build_evalset.py          # 重新冻结基线\n"
            "python verify_hiagent.py         # ALL GREEN | 40 cases / 5 dimensions\n"
            "python agent_bridge.py --port 8788 --token YOUR_KEY   # 仅路线 B 需要\n"
            "streamlit run streamlit_app.py   # 整合版应用\n"
            "python verify_streamlit.py       # 静态 + 8 页实渲染")

    d.save(GUIDE)
    return GUIDE


def append_manual():
    d = Document(MANUAL)
    # Migration only: an earlier draft used a course-coded filename. Replace it
    # in place if this script is re-run against that older manual.
    old_name = "ISA104_10个通用MVP_HiAgent评估模块对接指南.docx"
    new_name = "通用MVP_HiAgent评估模块对接指南.docx"
    changed = False
    for p in d.paragraphs:
        for r in p.runs:
            if old_name in r.text:
                r.text = r.text.replace(old_name, new_name)
                changed = True
            if "主应用第 10 页" in r.text:
                r.text = r.text.replace("主应用第 10 页", "主应用第 11 页")
                changed = True
    if any(p.text.strip().startswith("7. 用 HiAgent 评估模块") for p in d.paragraphs):
        existing = " ".join(p.text for p in d.paragraphs)
        added = False
        if "README_Streamlit.md" not in existing:
            para(d, "另有整合版 Streamlit 应用（`streamlit_app.py`）：把十个 MVP、HiAgent "
                    "评测集与两套评估器收进一个界面，所有模型调用统一走 `llm_router.py` → "
                    "AMAX Token Router（`amax-router`）。默认完全离线、密钥不落盘；"
                    "运行与云端部署见 `README_Streamlit.md`。")
            added = True
        if "十个项目 Dashboard" not in existing:
            para(d, "另有「十个项目 Dashboard」：并入 mcp-eval-platform 仓库的 "
                    "project_design/ 子目录，主应用第 11 页与离线静态页共用同一份 "
                    "dashboard_data.json，口径与验证见《通用MVP_HiAgent评估模块对接指南.docx》"
                    "第 11 节。它只展示提案阶段的设计决策与评测覆盖，不评分、不验收。")
            added = True
        if changed or added:
            d.save(MANUAL)
            print("manual section 7 present - appended missing pointers")
        else:
            print("manual section 7 already present - skipped (idempotent)")
        return MANUAL
    p = d.add_paragraph()
    _font(p.add_run("7. 用 HiAgent 评估模块做评估（新增）"), 13, True, ACCENT)
    p.paragraph_format.space_before = Pt(14)

    para(d, "同目录下的 hiagent_eval/ 把这十个 MVP 接成一条可复算的评估闭环，"
            "对应 HiAgent 的评测集 + 评估器（评测方法）+ 评测任务三件套。")
    code(d, "cd hiagent_eval\n"
            "python build_evalset.py       # 从引擎真实运行生成 40 条用例\n"
            "python verify_hiagent.py      # ALL GREEN 才继续")
    bullet(d, "evalset.csv（40 行 × 16 列，列名全部符合平台自定义列规则）可在「评测集 → 添加数据 → 本地导入」直接上传；导入后必须点「提交新版本」（如 0.0.1）才能被评测任务关联。")
    bullet(d, "两套评估器务必分开：judge_case_prompt.md 是工程回归（有分数，负分制 100 分基准）；judge_design_prompt.md 是提案阶段口头反馈（明令禁止输出分数，只产出可问的问题）。放进同一评测任务是最容易出错的做法。")
    bullet(d, "默认不需要接 Agent：导入 evalset_offline_scored.csv，用 candidate_output 列（引擎实际输出）离线评分即可。云平台访问不到本机 127.0.0.1，只有同网私有化部署才需要 agent_bridge.py。")
    bullet(d, "断言里 generation_allowed / branch / evidence_state 是冻结回归基线（防行为漂移），require_any / forbid 是独立手写硬约束（防删掉规则层也能自证通过），两者缺一不可。")
    bullet(d, "现场不投屏分数：报告只用来决定今天先问哪一个问题。官方对评测结果的定位也是「仅供参考、不阻断交付」。")
    para(d, "完整操作步骤、Agent 接入字段、评测报告解读与回流闭环，见 hiagent_eval/README.md、"
            "agent_config.md、report_template.md，以及《通用MVP_HiAgent评估模块对接指南.docx》。")
    para(d, "另有整合版 Streamlit 应用（`streamlit_app.py`）：把十个 MVP、HiAgent "
            "评测集与两套评估器收进一个界面，所有模型调用统一走 `llm_router.py` → "
            "AMAX Token Router（`amax-router`）。默认完全离线、密钥不落盘；"
            "运行与云端部署见 `README_Streamlit.md`。")
    d.save(MANUAL)
    return MANUAL


if __name__ == "__main__":
    for f in (build_guide(), append_manual()):
        print("wrote", f.name, f.stat().st_size, "bytes")
