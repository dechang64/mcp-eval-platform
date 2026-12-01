# -*- coding: utf-8 -*-
"""Export a printable companion handout (Markdown) from bp_data.py.

PPT slides carry short links; this handout carries full URLs and the verbatim
Q1/Q2/Q3 for all ten representative groups.
"""
from __future__ import annotations

import pathlib

import bp_data as D

HERE = pathlib.Path(__file__).parent
OUT = HERE / "ISA104_10代表项目_最佳实践调研_备查稿.md"

L = []
a = L.append

a("# ISA104 · 10 个典型代表项目 × 全网最佳实践调研（备查稿）\n")
a(f"检索与官方源交叉核对日期：{D.SEARCH_DATE} · 配套主件："
  "`ISA104_10代表项目_最佳实践调研.pptx`（25 页）\n")
a("本件是 staff 备课与现场答疑用的教学分析，不是法律意见、不是合规认定、不是评分依据，"
  "也不构成对任何小组的优劣评价。formative 不评分、不留书面记录。\n")
a("证据分级：A = 官方标准 / 法规 / 一手机构指南；B = 同行评审研究；"
  "C = 行业实践 / 工作论文 / 二手综述。C 类只作方法参考。\n")

a("\n## 一、五条跨类结论\n")
a("| # | 结论 | 依据 |\n|---|---|---|")
for num, head, body, code in D.CONCLUSIONS:
    a(f"| {num} | **{head}** — {body} | {code} |")

a("\n## 二、跨类通用基线（24 条）\n")
for block in D.CROSS:
    a(f"\n### {block['title']} · {block['sub']}\n")
    a("| # | 检查项 | 做法 | 来源 |\n|---|---|---|---|")
    for i, (h, b, c) in enumerate(block["items"], 1):
        a(f"| {i} | {h} | {b} | {c} |")

a("\n## 三、标准与监管时间轴\n")
a("| 日期 | 文件 | 与本轮相关点 | 来源 |\n|---|---|---|---|")
for date, name, desc, code in D.TIMELINE:
    a(f"| {date} | {name} | {desc} | {code} |")

a("\n## 四、10 个代表项目逐组分析\n")
for r in D.REPS:
    a(f"\n### G{r['g']} · {r['title']}\n")
    a(f"Lab {r['lab']} · {r['cls']} · {r['tags']} · 证据 {r['level']}\n")
    a("**项目在做什么**\n")
    for x in r["now"]:
        a(f"- {x}")
    a("\n**调研发现的主要缺口**\n")
    for x in r["gap"]:
        a(f"- {x}")
    a("\n**有出处的最佳实践（4 条）**\n")
    a("| # | 做法 | 说明 | 来源 |\n|---|---|---|---|")
    for i, (h, b, c) in enumerate(r["bps"], 1):
        a(f"| {i} | {h} | {b} | {c} |")
    a(f"\n**当天可做**：{r['action']}\n")
    a(f"\n**现场验证（英文）**：\"{r['verify']}\"\n")
    a("\n**既有三句必问（与 12 份分 Lab PPT 逐字一致）**\n")
    a(f"- Q1 {r['q1']}")
    a(f"- Q2 {r['q2']}")
    a(f"- Q3 {r['q3']}")
    a(f"\n**教学提示**：{r['note']}\n")

a("\n## 五、现场落地清单\n")
a("| # | 动作 | 说明 | 来源 |\n|---|---|---|---|")
for num, head, body, code in D.FIELD:
    a(f"| {num} | {head} | {body} | {code} |")

a("\n## 六、证据边界与待确认\n")
a("| 项 | 说明 | 来源 |\n|---|---|---|")
for item in D.BOUNDARY:
    head, body = item[0], item[1]
    code = item[2] if len(item) > 2 else "课程口径"
    a(f"| {head} | {body} | {code} |")

a("\n## 七、完整来源清单（24 条）\n")
for s in D.SOURCES:
    a(f"\n**{s['id']} · {s['grade']} 级 · {s['name']}**\n")
    a(f"- 版本 / 日期：{s['ver']}")
    a(f"- 链接：{s['url']}")
    a(f"- 用途：{s['note']}")

a("\n## 八、可复算路径\n")
a("`bp_data.py`（调研数据）→ `build_best_practices_ppt.py`（生成 25 页 PPTX）"
  "→ `verify_best_practices_ppt.py`（页数 / 10 组覆盖 / 问句与既有 PPT 逐字一致 / "
  "24 条来源 / 溢出检查）→ `export_bp_handout.py`（本备查稿）。\n")
a("读 xlsx 用 Anaconda；生成 pptx / docx 用 Python310（两个解释器的库不通用）。\n")
a("\n**统一口径**：" + D.OPENING + "\n")

OUT.write_text("\n".join(L), encoding="utf-8")
print(f"saved: {OUT}  chars={sum(len(x) for x in L)}")
