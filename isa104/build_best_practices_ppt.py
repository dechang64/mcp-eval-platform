# -*- coding: utf-8 -*-
"""Build ONE analytical PPTX: 10 representative ISA104 agent projects x
web-researched best practices (25 slides).

Run with the Python310 interpreter that has python-pptx:
  "C:/Program Files/Python310/python" build_best_practices_ppt.py

Data: bp_data.py   Verification: verify_best_practices_ppt.py
"""
from __future__ import annotations

import pathlib
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import bp_data as D

HERE = pathlib.Path(__file__).parent
OUT = HERE / "ISA104_10代表项目_最佳实践调研.pptx"

# --------------------------------------------------------------------------
NAVY = RGBColor(0x12, 0x30, 0x4F)
BLUE = RGBColor(0x1F, 0x5C, 0x99)
LIGHT = RGBColor(0xF3, 0xF7, 0xFC)
CARD = RGBColor(0xF8, 0xFA, 0xFD)
BORDER = RGBColor(0xD7, 0xE2, 0xEE)
GREY = RGBColor(0x55, 0x62, 0x70)
DARK = RGBColor(0x1B, 0x28, 0x35)
ORANGE = RGBColor(0xC0, 0x55, 0x11)
ORANGE_BG = RGBColor(0xFD, 0xEE, 0xE3)
GREEN = RGBColor(0x1E, 0x71, 0x52)
GREEN_BG = RGBColor(0xEA, 0xF5, 0xEF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xCF, 0xDE, 0xEF)
MID = RGBColor(0x8C, 0xA6, 0xC2)

EN = "Calibri"
CN = "Microsoft YaHei"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]
PAGE = [0]


# --------------------------------------------------------------------------
def rect(slide, x, y, w, h, fill, line=None, radius=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.75)
    if radius:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    try:
        shp.shadow.inherit = False
    except Exception:
        pass
    return shp


def text(slide, x, y, w, h, body, size=11, color=DARK, bold=False,
         font=CN, align=PP_ALIGN.LEFT, italic=False, spacing=1.06,
         anchor=MSO_ANCHOR.TOP, space_after=2):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, line in enumerate(str(body).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.name = font
        r.font.color.rgb = color
    return box


def notes(slide, body):
    try:
        slide.notes_slide.notes_text_frame.text = body
    except Exception:
        pass


def new_slide(kicker=None, title=None, subtitle=None, dark=False):
    s = prs.slides.add_slide(BLANK)
    PAGE[0] += 1
    if dark:
        rect(s, 0, 0, W, H, NAVY)
        return s
    rect(s, 0, 0, W, H, WHITE)
    rect(s, 0, 0, W, 0.10, NAVY)
    if kicker:
        text(s, 0.55, 0.22, 10.5, 0.22, kicker.upper(), 9, BLUE, True, EN)
    if title:
        text(s, 0.55, 0.45, 11.6, 0.46, title, 21, NAVY, True)
    if subtitle:
        text(s, 0.55, 0.92, 11.6, 0.24, subtitle, 10, GREY)
    text(s, 12.10, 0.32, 0.70, 0.22, f"{PAGE[0]:02d} / 25", 9, GREY,
         align=PP_ALIGN.RIGHT, font=EN)
    rect(s, 0.55, 1.16 if subtitle else 1.08, 12.23, 0.014, BORDER)
    rect(s, 0.55, 7.02, 12.23, 0.012, BORDER)
    text(s, 0.55, 7.10, 9.6, 0.22,
         "ISA104 · formative verbal feedback · 不评分 · 不留书面记录 · "
         f"检索日期 {D.SEARCH_DATE}", 8.5, GREY)
    text(s, 10.20, 7.10, 2.58, 0.22, "来源 S01–S24 见末两页", 8.5, GREY,
         align=PP_ALIGN.RIGHT)
    return s


def chip(slide, x, y, w, h, label, fill, fg, size=9, font=EN):
    rect(slide, x, y, w, h, fill, radius=True)
    text(slide, x, y + 0.015, w, h - 0.02, label, size, fg, True, font,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)


def bullets(slide, x, y, w, items, size=10.5, color=DARK, gap=0.52,
            dot=BLUE, dot_size=3.2):
    for i, item in enumerate(items):
        yy = y + gap * i
        rect(slide, x, yy + 0.075, 0.055, 0.055, dot)
        text(slide, x + 0.16, yy, w - 0.16, gap - 0.03, item, size, color,
             spacing=1.08)


def grade_of(src_codes):
    ids = re.findall(r"S\d\d", src_codes)
    grades = {next(s["grade"] for s in D.SOURCES if s["id"] == i) for i in ids}
    return "+".join(sorted(grades)) if grades else "—"


def src_note(slide, codes, x, y, w=1.6):
    text(slide, x, y, w, 0.34, codes, 8.2, BLUE, align=PP_ALIGN.RIGHT,
         font=EN, spacing=1.02)


def short_ver(v, limit=48):
    return v if len(v) <= limit else v[:limit - 1].rstrip() + "…"


def source_block(slide, codes, y0=6.86):
    """Full URLs for a page, in speaker notes (called via notes_text)."""
    ids = re.findall(r"S\d\d", codes)
    out = []
    for i in ids:
        s = next((q for q in D.SOURCES if q["id"] == i), None)
        if s:
            out.append(f"{i} [{s['grade']}] {s['name']} · {s['ver']}\n    {s['url']}")
    return "\n".join(out)


# ==========================================================================
# P1 — cover
# ==========================================================================
s = new_slide(dark=True)
rect(s, 0.55, 0.72, 0.09, 0.52, ORANGE)
text(s, 0.80, 0.72, 11.3, 0.28, "ISA104  ·  2026–27 S1  ·  AI AGENT GROUP PROJECT",
     11, PALE, True, EN)
text(s, 0.80, 1.22, 11.6, 1.50,
     "十个典型 AI Agent 项目\n全网最佳实践调研", 33, WHITE, True, spacing=1.12)
text(s, 0.80, 2.92, 11.3, 0.60,
     "从 207 组到 10 类代表 · 逐项目对照官方标准、法规与实证研究的改进路径",
     14.5, PALE)
rect(s, 0.80, 3.66, 11.7, 0.012, MID)

stats = [("207", "组全量归类"), ("10", "个典型代表"), ("24", "条可核查来源"),
         ("3", "级证据分级")]
for i, (num, cap) in enumerate(stats):
    x = 0.80 + i * 2.98
    rect(s, x, 3.96, 2.70, 1.10, RGBColor(0x1B, 0x3E, 0x66), radius=True)
    text(s, x + 0.18, 4.06, 2.34, 0.48, num, 26, WHITE, True, EN)
    text(s, x + 0.18, 4.60, 2.34, 0.26, cap, 10.5, PALE)

rect(s, 0.80, 5.42, 11.7, 0.86, ORANGE_BG, radius=True)
text(s, 1.02, 5.56, 11.2, 0.56,
     "用途：staff 会前培训与现场答疑参考 · 本件不是评分依据、不是合规认定、不是法律意见\n"
     "口径：先看失败回合，再谈正常流程；一组一条建议，只评价边界是否到位。",
     11, ORANGE, spacing=1.18)
text(s, 0.80, 6.62, 11.7, 0.30,
     f"全网检索与官方源交叉核对：{D.SEARCH_DATE}  ·  10 个代表组取自 "
     "《ISA104_项目分类整理与10个典型代表项目》", 10, MID)
notes(s, "封面。检索日期 2026-11-20。\n"
         "调研来源包含官方标准/法规（UNESCO、NIST、OWASP、W3C、中国四部规章与一份政务指引、EU AI Act、UK IAA、GB/T）、"
         "同行评审研究（PNAS、Scientific Reports、Nature/npj、MDPI 等）与行业实践。\n"
         "所有 URL 见末两页来源清单及本备注。\n"
         "既有交付物：ISA104_项目分类整理与10个典型代表项目.docx、12 份分 Lab PPT、5 份分场详细反馈材料。")

# ==========================================================================
# P2 — conclusions
# ==========================================================================
s = new_slide("00 · executive summary", "结论先行：五条跨类发现",
              "这五条在 10 个代表项目里反复出现，也是本轮 207 组最普遍的改进方向")
allcodes = " ".join(c[3] for c in D.CONCLUSIONS)
for i, (num, head, body, code) in enumerate(D.CONCLUSIONS):
    y = 1.32 + i * 1.10
    rect(s, 0.55, y, 12.23, 0.98, CARD, BORDER, radius=True)
    rect(s, 0.55, y, 0.72, 0.98, NAVY, radius=True)
    text(s, 0.55, y + 0.30, 0.72, 0.34, num, 15, WHITE, True, EN,
         align=PP_ALIGN.CENTER)
    text(s, 1.45, y + 0.10, 9.9, 0.28, head, 13, NAVY, True)
    text(s, 1.45, y + 0.40, 10.35, 0.52, body, 10, DARK, spacing=1.10)
    src_note(s, code, 11.75, y + 0.12, 0.92)
notes(s, "五条结论的出处：\n" + source_block(s, allcodes) +
      "\n\n注意：Bastani 的 48%/127%/17% 是单一学校、单一学科、GPT-4、短期移除后测验的组间相对差异；"
      "引用时须连同限定条件。")

# ==========================================================================
# P3 — method
# ==========================================================================
s = new_slide("01 · method", "调研方法与证据分级",
              "先定每类项目的应用域与检索主题，再用官方源核对版本日期，最后映射到可现场验证的动作")
cols = [
    ("检索范围", BLUE,
     ["10 个代表组各对应一个应用域：教学脚手架、官方文件 RAG、引用校验、学术诚信、"
      "校园信息治理、法律建议边界、心理危机响应、邮箱权限、适老化、范围收敛。",
      "另设跨类基线：溯源与拒答、评测基线、隐私与人类在环、监管时间轴。",
      "关键数字、法规生效日、标准版本均回查官方页面或一手文献。"]),
    ("证据分级", GREEN,
     ["A｜官方标准 / 法规 / 一手机构指南 —— 可作硬性基线与统一口径。",
      "B｜同行评审研究 —— 可作设计依据，须带样本与期限定。",
      "C｜行业实践 / 工作论文 / 二手综述 —— 只作方法参考，不当作要求讲给学生。",
      "全部 24 条来源在末两页列出名称、版本日期与可核查链接。"]),
    ("引用边界", ORANGE,
     ["法规针对「面向公众提供的服务」，学生课程项目不直接适用；本件只借其设计基线。",
      "UK IAA 是英国法域示例；中国签证 / 居留场景以国家移民管理局与 XJTLU 官方入口为准。",
      "C 类中的单用户预印本、地方自报准确率，不作为普适结论。",
      "本件给的是「可以怎么改」，不是「必须合规什么」。"]),
]
for i, (head, col, items) in enumerate(cols):
    x = 0.55 + i * 4.14
    rect(s, x, 1.32, 3.95, 4.72, CARD, BORDER, radius=True)
    rect(s, x, 1.32, 3.95, 0.44, col, radius=True)
    text(s, x + 0.18, 1.40, 3.6, 0.26, head, 12.5, WHITE, True)
    yy = 1.94
    for it in items:
        rect(s, x + 0.18, yy + 0.07, 0.05, 0.05, col)
        text(s, x + 0.34, yy, 3.42, 0.92, it, 10, DARK, spacing=1.12)
        yy += 1.00
rect(s, 0.55, 6.20, 12.23, 0.62, LIGHT, radius=True)
text(s, 0.76, 6.34, 11.8, 0.34,
     "映射链：207 组互斥归类 → 10 个主类各挑 1 组 → 每组 4 条有出处的最佳实践 → "
     "1 个当天可做动作 + 1 句可现场验证的英文问句（与既有 PPT / 详细材料逐字对齐）",
     10.5, NAVY, True)
notes(s, "方法说明。10 个代表组来自此前交付的全量互斥归类（C1–C10 各一个）。\n"
         "现场问句优先逐字复用既有定制 Q1/Q2/Q3，避免与 12 份分 Lab PPT 及 5 份分场详细材料口径打架。\n"
         "调研工具：多路 agentic 检索 + 官方源定向核对（PNAS、NIST、W3C、UNESCO、gov.cn、cac.gov.cn、"
         "EC digital-strategy、GOV.UK、OWASP 官方条目、Nature/npj、MDPI 等）。")

# ==========================================================================
# P4 — matrix
# ==========================================================================
s = new_slide("02 · landscape", "10 个代表项目 × 最佳实践全景矩阵",
              "每组只列最该补的一条；完整的 4 条对照见后续逐项目页")
heads = ["组 / Lab", "项目", "类", "最该补的一条（当天可做）", "证据"]
widths = [0.92, 3.05, 1.62, 5.28, 1.36]
xs = [0.55]
for w in widths[:-1]:
    xs.append(xs[-1] + w)
rect(s, 0.55, 1.34, 12.23, 0.40, NAVY, radius=True)
for x, w, htxt in zip(xs, widths, heads):
    text(s, x + 0.10, 1.42, w - 0.14, 0.24, htxt, 10, WHITE, True)
short_action = {
    32: "补一个失败回合 + 一次闭卷复测，别只展示守住护栏的那一轮",
    17: "把 10 题里答错的那题放 demo 第一屏；给 brief 标 last-checked date",
    83: "展示 1 个误报；写明指南版本核验日与「存疑」判定规则",
    114: "优先级清单标注「仅基于上传材料」；说清上传件留存与删除",
    147: "每条答案加 last checked + 责任部门；写明校历谁发现、谁更新",
    153: "签证 / 居留类改固定转介卡（办公室 + 链接 + 核验日）",
    126: "把「自伤念头」那一回合放 demo 第一屏；固定模型 / 平台归属",
    205: "给排序准确率一个基线（规则排序 / 人工标签）与混淆矩阵",
    98: "找 1 位真实老年用户测 3 个任务，记录卡住的那一转",
    37: "砍到 1 用户 + 1 任务 + 1 条只读、可演示到底的流程",
}
codes_for_rep = ["S16 S17 S24 S21", "S22 S08 S23", "S18 S08 S14 S22",
                 "S14 S03 S23 S22", "S08 S22 S05 S20", "S11 S08 S22 S07",
                 "S13 S09 S19 S03", "S04 S15 S24 S23", "S20 S12 S05 S23",
                 "S23 S04 S02 S24"]
for i, r in enumerate(D.REPS):
    y = 1.78 + i * 0.505
    if i % 2 == 0:
        rect(s, 0.55, y, 12.23, 0.50, LIGHT)
    text(s, xs[0] + 0.10, y + 0.13, widths[0] - 0.14, 0.26,
         f"G{r['g']} / L{r['lab']}", 10, NAVY, True, EN)
    text(s, xs[1] + 0.10, y + 0.13, widths[1] - 0.14, 0.26,
         r["title"].split(" — ")[0][:34], 9.5, DARK)
    text(s, xs[2] + 0.10, y + 0.13, widths[2] - 0.14, 0.26,
         r["cls"].split(" ")[0] + " " + r["cls"].split(" ")[1][:8], 9.5, BLUE)
    text(s, xs[3] + 0.10, y + 0.13, widths[3] - 0.14, 0.26,
         short_action[r["g"]], 9.5, DARK)
    text(s, xs[4] + 0.10, y + 0.13, widths[4] - 0.14, 0.26,
         grade_of(codes_for_rep[i]) + " · " + codes_for_rep[i].split()[0],
         9, GREY, font=EN)
notes(s, "全景矩阵。证据等级由脚本按来源编号客观计算，不是手工标注。\n"
         "C1+C3+C5 = 100 组 = 48.3%，近一半可用同一套追问打底；C8 仅 8 组却集中了全部硬风险。\n"
         "完整来源：\n" + source_block(s, " ".join(codes_for_rep)))

# ==========================================================================
# P5–P8 — cross-cutting baselines
# ==========================================================================
for ci, block in enumerate(D.CROSS):
    s = new_slide("03 · cross-cutting baselines", block["title"],
                  block["sub"] + " · 六条可复用的检查项，适用于全部 10 类项目")
    for i, (head, body, code) in enumerate(block["items"]):
        col, row = i % 2, i // 2
        x = 0.55 + col * 6.17
        y = 1.32 + row * 1.80
        rect(s, x, y, 5.97, 1.64, CARD, BORDER, radius=True)
        chip(s, x + 0.16, y + 0.14, 0.34, 0.28, str(i + 1), BLUE, WHITE, 10)
        text(s, x + 0.62, y + 0.14, 4.30, 0.28, head, 12, NAVY, True)
        src_note(s, code, x + 4.72, y + 0.17, 1.10)
        text(s, x + 0.20, y + 0.52, 5.58, 1.00, body, 10, DARK, spacing=1.12)
    notes(s, f"{block['title']}\n出处：\n" +
          source_block(s, " ".join(i[2] for i in block["items"])))

# ==========================================================================
# P9 — regulation timeline
# ==========================================================================
s = new_slide("04 · standards & regulation", "标准与监管时间轴（按生效 / 发布日）",
              "本页只作设计基线索引；适用性边界见第 22 页")
for i, (date, name, desc, code) in enumerate(D.TIMELINE):
    col, row = i % 2, i // 2
    x = 0.55 + col * 6.17
    y = 1.32 + row * 1.10
    rect(s, x, y, 5.97, 0.98, CARD, BORDER, radius=True)
    rect(s, x, y, 1.16, 0.98, NAVY, radius=True)
    text(s, x, y + 0.34, 1.16, 0.28, date, 11, WHITE, True, EN,
         align=PP_ALIGN.CENTER)
    text(s, x + 1.32, y + 0.10, 4.00, 0.28, name, 11, NAVY, True)
    text(s, x + 1.32, y + 0.40, 4.48, 0.50, desc, 9.5, DARK, spacing=1.08)
    src_note(s, code, x + 5.30, y + 0.12, 0.52)
notes(s, "时间轴注意事项：\n"
         "- EU AI Act 2024-08-01 生效；第 50 条透明度义务 2026-08-02 适用；Annex III 高风险义务分阶段且适用日期有后续调整，"
         "以官方最新文本为准，本页不写死未定日期。\n"
         "- 中国第 21 号令 2026-04-10 公布、2026-07-15 施行，第 2 条明确排除「学习教育等不涉持续情感互动」。\n"
         "- GB/T 45272—2025 是推荐性国标且对象为家居产品，对话式软件只借鉴其 5.4 节要素。\n"
         "完整链接：\n" + source_block(s, " ".join(t[3] for t in D.TIMELINE)))

# ==========================================================================
# P10–P19 — one analysis slide per representative project
# ==========================================================================
for idx, r in enumerate(D.REPS):
    s = new_slide(
        f"05 · representative {idx + 1:02d}/10  ·  {r['cls']}",
        f"G{r['g']} · {r['title']}",
        f"Lab {r['lab']} · {r['tags']} · 证据 {r['level']}")
    # left card: current design + gaps
    rect(s, 0.55, 1.32, 4.02, 4.54, CARD, BORDER, radius=True)
    text(s, 0.76, 1.46, 3.60, 0.26, "项目在做什么", 11.5, BLUE, True)
    bullets(s, 0.76, 1.80, 3.60, r["now"], size=10, gap=0.66, dot=BLUE)
    rect(s, 0.76, 3.90, 3.60, 0.012, BORDER)
    text(s, 0.76, 4.02, 3.60, 0.26, "调研发现的主要缺口", 11.5, ORANGE, True)
    bullets(s, 0.76, 4.36, 3.60, r["gap"], size=10, gap=0.48, dot=ORANGE)
    # right card: four best practices
    rect(s, 4.76, 1.32, 8.02, 4.54, WHITE, BORDER, radius=True)
    text(s, 4.96, 1.44, 5.4, 0.24, "BEST PRACTICE · 4 条有出处的对照", 10, GREY, True)
    for i, (head, body, code) in enumerate(r["bps"]):
        y = 1.78 + i * 1.02
        if i % 2 == 0:
            rect(s, 4.92, y - 0.04, 7.70, 0.96, LIGHT, radius=True)
        chip(s, 4.98, y + 0.02, 0.30, 0.26, str(i + 1), NAVY, WHITE, 9)
        text(s, 5.40, y, 5.55, 0.26, head, 11.5, NAVY, True)
        src_note(s, code, 11.00, y + 0.02, 1.62)
        text(s, 5.40, y + 0.30, 7.18, 0.64, body, 9.8, DARK, spacing=1.10)
    # action + verification
    rect(s, 0.55, 5.98, 12.23, 0.44, ORANGE_BG, radius=True)
    text(s, 0.74, 6.07, 11.85, 0.26, "当天可做  " + r["action"], 10.2, ORANGE, True)
    rect(s, 0.55, 6.47, 12.23, 0.44, LIGHT, radius=True)
    text(s, 0.74, 6.56, 11.85, 0.26,
         "现场验证（英文）  \"" + r["verify"] + "\"", 10.2, NAVY, True, EN)
    notes(s, f"G{r['g']} · {r['title']}（{r['cls']} · Lab {r['lab']}）\n"
             f"标签：{r['tags']}\n\n"
             "现场既有三句必问（逐字沿用既有详细材料 / PPT）：\n"
             f"  Q1 {r['q1']}\n  Q2 {r['q2']}\n  Q3 {r['q3']}\n\n"
             f"教学提示：{r['note']}\n\n"
             "本页四条最佳实践的来源：\n" +
             source_block(s, " ".join(b[2] for b in r["bps"])) +
             "\n\n【适用性提醒】法规类来源只作设计基线，学生课程项目不是面向公众的商用服务；"
             "心理 / 医疗 / 法律类只评价转介与官方入口是否到位，不给专业建议、不当场判合规。")

# ==========================================================================
# P20 — field checklist
# ==========================================================================
s = new_slide("06 · in the lab", "现场落地清单（8 条，按优先级）",
              "10 分钟含换组过渡：9 分钟问答 + 1 分钟过渡；一组一条建议、用建议语气")
for i, (num, head, body, code) in enumerate(D.FIELD):
    col, row = i % 2, i // 2
    x = 0.55 + col * 6.17
    y = 1.32 + row * 1.36
    rect(s, x, y, 5.97, 1.22, CARD, BORDER, radius=True)
    chip(s, x + 0.16, y + 0.14, 0.42, 0.28, num, GREEN, WHITE, 9)
    text(s, x + 0.70, y + 0.12, 4.10, 0.28, head, 11.5, NAVY, True)
    src_note(s, code, x + 4.36, y + 0.14, 1.46)
    text(s, x + 0.20, y + 0.48, 5.58, 0.68, body, 9.8, DARK, spacing=1.10)
notes(s, "现场清单与既有主准备包口径一致：formative 不评分、不留书面记录；"
         "Guide §7 的 assessed Q&A 在 Week 13，本轮不替代。\n"
         "出处：\n" + source_block(s, " ".join(f[3] for f in D.FIELD)))

# ==========================================================================
# P21 — staff training
# ==========================================================================
s = new_slide("07 · staff briefing", "会前 20 分钟怎么讲这 10 张卡",
              "四段式，不逐张念；把 C1/C3/C5 的共性讲透，把 C7/C8 的边界守住")
for i, (mins, head, body) in enumerate(D.TRAINING):
    y = 1.34 + i * 1.20
    rect(s, 0.55, y, 12.23, 1.06, CARD, BORDER, radius=True)
    rect(s, 0.55, y, 1.30, 1.06, NAVY, radius=True)
    text(s, 0.55, y + 0.37, 1.30, 0.30, mins, 13, WHITE, True, EN,
         align=PP_ALIGN.CENTER)
    text(s, 2.04, y + 0.12, 3.30, 0.28, head, 12.5, NAVY, True)
    text(s, 2.04, y + 0.44, 10.40, 0.54, body, 10.2, DARK, spacing=1.10)
rect(s, 0.55, 6.20, 12.23, 0.62, GREEN_BG, radius=True)
text(s, 0.76, 6.32, 11.80, 0.40,
     "统一开场：" + D.OPENING, 10.2, GREEN, True)
notes(s, "staff 培训四段与此前《ISA104_项目分类整理与10个典型代表项目》§5 一致。\n"
         "明确说明「示范做法」不是排名；不作优劣比较、不说「最好」。")

# ==========================================================================
# P22 — boundaries
# ==========================================================================
s = new_slide("08 · caveats", "证据边界与待确认事项",
              "这一页请务必先读：它决定哪些话可以在现场说，哪些不能")
for i, item in enumerate(D.BOUNDARY):
    head, body = item[0], item[1]
    code = item[2] if len(item) > 2 else ""
    y = 1.32 + i * 0.79
    rect(s, 0.55, y, 12.23, 0.71, CARD if i % 2 == 0 else LIGHT, BORDER, radius=True)
    text(s, 0.74, y + 0.13, 1.75, 0.44, head, 10.5, NAVY, True)
    text(s, 2.54, y + 0.10, 8.88, 0.56, body, 9.6, DARK, spacing=1.10)
    if code:
        src_note(s, code, 11.48, y + 0.10, 1.20)
notes(s, "边界页。最重要的三条：\n"
         "1) 中国《人工智能拟人化互动服务管理暂行办法》第 2 条排除「学习教育等不涉持续情感互动」，"
         "且规范对象是向境内公众提供的服务 —— 学生课程项目不直接适用。\n"
         "2) 所有研究数字都带样本与期限定，不得当普适结论。\n"
         "3) Group Project Task Sheet 原件未在所给材料内，五个维度按转述整理。\n"
         "出处：\n" + source_block(s, " ".join(i[2] for i in D.BOUNDARY if len(i) > 2)))

# ==========================================================================
# P23–P24 — source list
# ==========================================================================
for page in range(2):
    subset = D.SOURCES[page * 12:(page + 1) * 12]
    s = new_slide("09 · references", f"来源清单（{page + 1}/2）· S{subset[0]['id'][1:]}–S{subset[-1]['id'][1:]}",
                  "A = 官方标准 / 法规 / 一手指南 · B = 同行评审研究 · C = 行业实践 / 工作论文 / 二手综述")
    rect(s, 0.55, 1.32, 12.23, 0.36, NAVY, radius=True)
    for x, w, htxt in [(0.65, 0.55, "ID"), (1.24, 0.42, "级"),
                       (1.72, 3.85, "名称"), (5.62, 3.55, "版本 / 日期"),
                       (9.22, 3.45, "短链接 / 说明")]:
        text(s, x, 1.40, w, 0.22, htxt, 9.5, WHITE, True)
    for i, src in enumerate(subset):
        y = 1.72 + i * 0.435
        if i % 2 == 0:
            rect(s, 0.55, y, 12.23, 0.43, LIGHT)
        text(s, 0.65, y + 0.11, 0.55, 0.22, src["id"], 9.3, NAVY, True, EN)
        gcol = {"A": GREEN, "B": BLUE, "C": ORANGE}[src["grade"]]
        chip(s, 1.25, y + 0.09, 0.34, 0.25, src["grade"], gcol, WHITE, 8.5)
        text(s, 1.72, y + 0.11, 3.85, 0.24, src["name"], 9.3, DARK, True)
        text(s, 5.62, y + 0.11, 3.55, 0.24, short_ver(src["ver"]), 8.8, GREY)
        text(s, 9.22, y + 0.11, 3.45, 0.24, src["short"], 8.8, BLUE, font=EN)
    notes(s, f"来源清单 {page + 1}/2。完整链接与用途说明：\n\n" +
          "\n\n".join(f"{q['id']} [{q['grade']}] {q['name']}\n"
                      f"  版本：{q['ver']}\n  链接：{q['url']}\n  用途：{q['note']}"
                      for q in subset))

# ==========================================================================
# P25 — closing
# ==========================================================================
s = new_slide(dark=True)
rect(s, 0.80, 1.02, 0.09, 0.62, ORANGE)
text(s, 1.05, 1.04, 11.0, 0.30, "ONE LINE TO REMEMBER", 11, PALE, True, EN)
text(s, 1.05, 1.62, 11.3, 1.10,
     "先看失败回合，再看正常流程；\n把边界做成机制，而不是一句声明。",
     27, WHITE, True, spacing=1.22)
rect(s, 1.05, 3.10, 11.2, 0.012, MID)
for i, (h, b) in enumerate([
    ("不评分", "Formative verbal feedback only. No mark, no written record from us today."),
    ("不越界", "心理 / 医疗 / 法律类只评价转介与官方入口；平台边界只问「平台内 / 外」，不当场判合规。"),
    ("不代做", "一组一条建议、可当天执行、用建议语气；不代学生改 prompt、不替小组定方案。"),
]):
    y = 3.38 + i * 0.78
    chip(s, 1.05, y, 1.02, 0.34, h, RGBColor(0x1B, 0x3E, 0x66), WHITE, 10)
    text(s, 2.28, y + 0.02, 9.90, 0.50, b, 11, PALE, spacing=1.10)
rect(s, 1.05, 6.02, 11.2, 0.70, RGBColor(0x1B, 0x3E, 0x66), radius=True)
text(s, 1.28, 6.14, 10.7, 0.46,
     "配套文件：12 份分 Lab PPT（219 页）· 5 份分场详细反馈材料（87 组）· "
     "主准备包与速查卡 · 分类整理与 10 个代表项目\n"
     "可复算：bp_data.py → build_best_practices_ppt.py → verify_best_practices_ppt.py",
     9.8, PALE, spacing=1.14)
notes(s, "结束页。统一口径与既有主准备包 §6 一致。\n"
         "如需扩展：可把本 deck 翻成全英文给其他 staff 共用，或按同一模板补齐其余 7 场的逐组深稿。")

# --------------------------------------------------------------------------
prs.save(str(OUT))
print(f"saved: {OUT}")
print(f"slides: {len(prs.slides.__iter__.__self__._sldIdLst)}")
print(f"representatives: {len(D.REPS)}  sources: {len(D.SOURCES)}")
