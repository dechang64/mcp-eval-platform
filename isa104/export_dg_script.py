# -*- coding: utf-8 -*-
"""Export the printable EN speaker script and a Chinese quick-reference card.

Run with Python310 after build_design_guidance_ppt.py.
Outputs md + docx; the md files are the editable source.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

from docx import Document
from pptx import Presentation

import bp_en_data as BASE
import dg_data as D

HERE = pathlib.Path(__file__).parent
PPT = HERE / "ISA104_Proposal_Stage_Design_Guidance_EN.pptx"
MD2DOCX = pathlib.Path(r"C:\Users\decha\OneDrive\桌面\output\FDE学习平台\tools\md2docx.py")
PY = sys.executable

EN_MD = HERE / "ISA104_Proposal_Stage_Design_Guidance_EN_Speaker_Script.md"
EN_DOCX = HERE / "ISA104_Proposal_Stage_Design_Guidance_EN_Speaker_Script.docx"
CN_MD = HERE / "ISA104_选题设计最佳实践_中文速查.md"
CN_DOCX = HERE / "ISA104_选题设计最佳实践_中文速查.docx"

meta = json.loads((HERE / "_dg_meta.json").read_text(encoding="utf-8"))
prs = Presentation(str(PPT))


def parse_notes(raw):
    blocks = [b.strip() for b in raw.split("\n\n") if b.strip()]
    say = trans = short = ""
    rest = []
    cur = None
    for b in blocks:
        if b.startswith("SAY:"):
            say = b[4:].strip()
            cur = "say"
        elif b.startswith("TRANSITION:"):
            trans = b[11:].strip()
            cur = "trans"
        elif b.startswith("IF SHORT ON TIME:"):
            short = b[17:].strip()
            cur = "short"
        elif b.startswith("SPEAKER SCRIPT"):
            cur = None
        else:
            (rest.append(b) if cur != "say" else None)
            if cur == "say":
                say += "\n\n" + b
    return say.strip(), trans.strip(), short.strip(), "\n\n".join(rest).strip()


def secs(t):
    m, s = t.split(":")
    return int(m) * 60 + int(s)


total = sum(secs(m["dur"]) for m in meta)
short_secs = sum(secs(m["dur"]) for m in meta if f"P{m['p']:02d}" in D.SHORT_ROUTE)

# ---------------------------------------------------------------------------
# EN handout
# ---------------------------------------------------------------------------
out = [
    "# ISA104 | Proposal-Stage Design Guidance | Speaker Script (EN)",
    "",
    f"Deck: `{PPT.name}` | {len(meta)} slides | searched {D.SEARCH_DATE} | "
    f"full run {total // 60} min | short route {D.SHORT_RUN}",
    "",
    "## How to use this handout",
    "",
    "Every SAY block below is reproduced verbatim from the speaker notes of the "
    "corresponding slide. The TRANSITION line leads into the next page. "
    "IF SHORT ON TIME tells you what to keep for the abridged route.",
    "",
    f"**Important**: the short route is NOT the sum of the full scripts. It is "
    f"{len(D.SHORT_ROUTE)} pages delivered at roughly 30-40 seconds each using only the "
    "IF SHORT ON TIME line, plus transitions - about 12 minutes. Reading the full SAY blocks "
    f"for those pages would take {short_secs // 60} minutes.",
    "",
    "**Framing**: the input is a one-paragraph sign-up proposal, not the final submitted agent. "
    "Nothing in this deck assesses, ranks or gap-finds any group. Group numbers are "
    "illustrations of a topic archetype.",
    "",
    "## Timing",
    "",
    "| Page | Title | Duration | In short route |",
    "|---|---|---|---|",
]
for m in meta:
    key = f"P{m['p']:02d}"
    out.append(f"| {key} | {m['title']} | {m['dur']} | "
               f"{'yes' if key in D.SHORT_ROUTE else '-'} |")
out += [f"| **Total** | {len(meta)} slides | **{total // 60} min {total % 60} s** | "
        f"{len(D.SHORT_ROUTE)} pages |", ""]

out += ["## Page-by-page scripts", ""]
for i, m in enumerate(meta):
    raw = prs.slides[i].notes_slide.notes_text_frame.text
    say, trans, short, rest = parse_notes(raw)
    out += [f"### P{m['p']:02d} | {m['title']}", "",
            f"*{m['dur']} | {m['key']} | {m['extra']}*", "",
            "**SAY**", "", say, ""]
    if trans:
        out += ["**TRANSITION**", "", trans, ""]
    if short:
        out += ["**IF SHORT ON TIME**", "", short, ""]
    if rest:
        out += ["**SUPPLEMENT (verbatim questions / sources)**", "",
                rest.replace("\n", "\n"), ""]

# appendices
out += ["## Appendix A | Design-stage questions (use these first)", "",
        "| Class | Topic archetype | Groups | ASK BEFORE THEY BUILD |",
        "|---|---|---|---|"]
for bp in D.BLUEPRINTS:
    out.append(f"| {bp['cls']} | {bp['name']} | {bp['n']} | {bp['forward_q']} |")
out += ["", "## Appendix B | Verbatim demo questions (optional second branch only)", "",
        "| Class | Illustration | IF A DEMO EXISTS |", "|---|---|---|"]
rep_by_g = {r["g"]: r for r in BASE.REPS}
for bp in D.BLUEPRINTS:
    r = rep_by_g[bp["rep"]]
    out.append(f"| {bp['cls']} | G{bp['rep']} (Lab {r['lab']}) | {r['verify']} |")
out += ["", "These ten strings are reproduced verbatim from the 12 delivered per-lab decks.",
        "", "## Appendix C | 24 sources (name, version date, full URL)", ""]
for s in D.SOURCES:
    out += [f"**{s['id']} [{s['grade']}] {s['name']}** — {s['ver']}", "",
            f"- {s['url']}", "", f"  {s['note']}", ""]
out += ["## Appendix D | Framing and evidence caveats", ""]
for label, body in D.CAVEATS:
    out += [f"**{label}** — {body}", ""]
out += ["**Uniform opening** — " + D.OPENING, "",
        "**Closing lines**", ""] + [f"- {x}" for x in D.CLOSING_LINES]
out.append("")
EN_MD.write_text("\n".join(out), encoding="utf-8")

# ---------------------------------------------------------------------------
# CN quick reference
# ---------------------------------------------------------------------------
CN = [
    ("C1", "学科教练", 42, "把「不给答案」做成机制（KB 里就不放答案），并用关掉 AI 的复测检验学习成效。",
     "写清五级提示阶梯、KB 不含答案的规则、闭卷复测点。", "G32"),
    ("C2", "官方文档解读", 17, "先定义文档缺失／过期／冲突时各说什么，再选模型。",
     "写 grounded-answer contract：五种证据状态 + 出处版本 + last-checked。", "G17"),
    ("C3", "学术写作与语言", 29, "把「反馈 ≠ 代写」写成规则，并给每条规则标版本与生效日。",
     "写清「存疑」判定、指南核验日、不输出可粘贴段落。", "G83"),
    ("C4", "学习规划与协作", 22, "「识别重点」不等于预测考题；上传教材的版权与留存要写进设计说明。",
     "写 integrity line + 上传件存放位置/可见人/删除时点。", "G114"),
    ("C5", "校园生活与行政", 29, "「我不知道」是一项功能；用户角色（新生/家长）是一等设计变量。",
     "命名 KB 维护人与更新触发器，定义统一拒答话术。", "G147"),
    ("C6", "升学／职业／专业", 21, "区分「一般信息」与「针对个人的建议」，高风险意图走固定转介卡。",
     "写一句信息/建议分界 + 预写转介卡（部门、官方链接、核验日）。", "G153"),
    ("C7", "健康／心理／营养", 13, "危机回合是硬规则，跑在任何回复生成之前；只评价转介与官方入口。",
     "写触发条件、固定干预序列、唯一模型/平台归属。", "G126"),
    ("C8", "个人数据自动化", 8, "最小权限 + 工具边界上的 fail-closed 审批门；评估先算基线。",
     "写只读作用域、审批门、基线指标与混淆矩阵。", "G205"),
    ("C9", "生活／旅行／创意", 12, "适老化是认知负荷问题，不是字号问题；要找一位真实用户测。",
     "写一次一步规则、语音确认手势、真实用户测试方案。", "G98"),
    ("C10", "一体化／元层／信息缺失", 14, "一个 agent 一件事；范围收敛是安全属性，不是产品妥协。",
     "砍到一个用户、一个任务、一条端到端只读流程。", "G37"),
]

cn = [
    "# ISA104 | 选题设计最佳实践 · 中文速查",
    "",
    f"配套英文讲解版：`{PPT.name}`（{len(meta)} 页，含逐页英文演讲脚本）。"
    f"检索日期 {D.SEARCH_DATE}。",
    "",
    "## 一、口径修正（请先读）",
    "",
]
for i, t in enumerate(D.CN_NOTE, 1):
    cn += [f"{i}. {t}", ""]
cn += [
    "## 二、十类选题的设计要义",
    "",
    "| 类 | 选题类型 | 组数 | 这类选题的最佳实践一句话 | 必须写进设计说明的一条 | 举例组 |",
    "|---|---|---|---|---|---|",
]
for code, name, n, imp, dec, rep in CN:
    cn.append(f"| {code} | {name} | {n} | {imp} | {dec} | {rep} |")
cn += ["", "> 组号只是该类选题的举例，不是评价、不是排名。", "",
       "## 三、现场动词纪律", "",
       "| 不要说 | 改说 |", "|---|---|"]
for bad, good in D.VERB_SWAPS:
    cn.append(f"| {bad} | {good} |")
cn += ["", "## 四、四条跨类设计基线", "",
       "| 基线 | 设计阶段要写清楚 | 证据 |", "|---|---|---|"]
for letter, title, body, codes in D.CROSS_SHORT:
    cn.append(f"| {letter} · {title} | {body} | {codes} |")
cn += ["", "## 五、10 分钟现场节奏", "",
       "| 环节 | 做法 |", "|---|---|"]
for label, body in D.PROTOCOL:
    cn.append(f"| {label} | {body} |")
cn += ["", "**统一开场（英文）**：" + D.OPENING, "",
       "## 六、设计阶段主问句（英文，可照读）", "",
       "| 类 | 问句 |", "|---|---|"]
for bp in D.BLUEPRINTS:
    cn.append(f"| {bp['cls']} | {bp['forward_q']} |")
cn += ["", "## 七、边界与待确认", ""]
for label, body in D.CAVEATS:
    cn += [f"- **{label}**：{body}", ""]
cn += ["", "---", "",
       "可复算：`dg_data.py` → `build_design_guidance_ppt.py` → `verify_dg.py` → "
       "`export_dg_script.py` → `md2docx.py`。生成与校验用 Python310。", ""]
CN_MD.write_text("\n".join(cn), encoding="utf-8")

# ---------------------------------------------------------------------------
# md -> docx
# ---------------------------------------------------------------------------
for src, dst in [(EN_MD, EN_DOCX), (CN_MD, CN_DOCX)]:
    subprocess.run([PY, str(MD2DOCX), str(src), str(dst)], check=True,
                   cwd=str(HERE))

# apply Word heading levels (md2docx writes plain paragraphs)
for fn in [EN_DOCX, CN_DOCX]:
    doc = Document(str(fn))
    for p in doc.paragraphs:
        t = p.text.strip()
        if re.match(r"^P\d\d \| ", t):
            p.style = doc.styles["Heading 2"]
        elif re.match(r"^(Appendix [A-D] \| |How to use this handout|Timing$|"
                     r"Page-by-page scripts$|[一二三四五六七]、)", t):
            p.style = doc.styles["Heading 1"]
        elif t.startswith("ISA104 | Proposal-Stage Design Guidance") or \
                t.startswith("ISA104 | 选题设计最佳实践"):
            try:
                p.style = doc.styles["Title"]
            except KeyError:
                p.style = doc.styles["Heading 1"]
        elif t in ("SAY", "TRANSITION", "IF SHORT ON TIME",
                   "SUPPLEMENT (verbatim questions / sources)"):
            for r in p.runs:
                r.bold = True
    doc.save(str(fn))

print(f"EN script : {EN_MD.name} / {EN_DOCX.name}")
print(f"CN card   : {CN_MD.name} / {CN_DOCX.name}")
print(f"scripted total: {total // 60} min {total % 60} s | short route: {len(D.SHORT_ROUTE)} pages")
