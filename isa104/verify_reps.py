# -*- coding: utf-8 -*-
"""Cross-check the classification deliverable against source data and decks."""
import json
import pathlib
import re

from docx import Document
from pptx import Presentation

HERE = pathlib.Path(__file__).parent
MD = HERE / "ISA104_项目分类整理与10个典型代表项目.md"
DOCX = HERE / "ISA104_项目分类整理与10个典型代表项目.docx"
CLS = json.loads((HERE / "_classification.json").read_text(encoding="utf-8"))
REPS = [32, 17, 83, 114, 147, 153, 126, 205, 98, 37]
LAB_START = {1: 1, 2: 19, 3: 36, 4: 55, 5: 73, 6: 92, 7: 106,
             8: 121, 9: 137, 10: 152, 11: 171, 12: 189}
# (lab of each group comes from the exported records)
records = {r["g"]: r for r in json.loads((HERE / "_all_projects.json").read_text(encoding="utf-8"))}

problems = []

# 1. markdown: 10 cards x 3 questions ---------------------------------------
txt = MD.read_text(encoding="utf-8")
blocks = re.split(r"(?=^### 3\.\d+ 代表卡 )", txt, flags=re.M)
cards = {}
for b in blocks:
    m = re.match(r"^### 3\.\d+ 代表卡 \d+ · G(\d+)", b)
    if not m:
        continue
    g = int(m.group(1))
    qs = {}
    for qm in re.finditer(r'^\*\*Q([123])\*\*\s+"(.+)"\s*$', b, re.M):
        qs[int(qm.group(1))] = qm.group(2).strip()
    cards[g] = qs
    for k in ["**定位**", "**描述要点**", "**为什么典型**", "**探针**", "**一条建议**", "**维度**"]:
        if k not in b:
            problems.append(f"MD G{g}: missing {k}")
    if len(qs) != 3:
        problems.append(f"MD G{g}: {len(qs)} questions, expected 3")
print("representative cards:", len(cards), "of", len(REPS))
if sorted(cards) != sorted(REPS):
    problems.append(f"card set mismatch: {sorted(cards)}")

# 2. PPT pages: questions must match the markdown verbatim -------------------
matched = 0
for g in REPS:
    lab = records[g]["lab"]
    prs = Presentation(str(HERE / "PPT" / f"ISA104_Lab{lab:02d}_项目反馈.pptx"))
    s = prs.slides[1 + (g - LAB_START[lab])]
    texts = [sh.text_frame.text.strip() for sh in s.shapes
             if sh.has_text_frame and sh.text_frame.text.strip()]
    for qi in (1, 2, 3):
        try:
            k = texts.index(f"Q{qi}")
            ppt_q = texts[k + 1]
        except (ValueError, IndexError):
            problems.append(f"PPT Lab{lab} G{g}: no Q{qi}")
            continue
        md_q = cards.get(g, {}).get(qi, "")
        if md_q != ppt_q:
            problems.append(f"PPT/MD MISMATCH G{g} Q{qi}:\n   MD : {md_q}\n   PPT: {ppt_q}")
        else:
            matched += 1
print("verbatim Q matches:", matched, "of 30")

# 3. appendix A == classification json --------------------------------------
app = {}
for m in re.finditer(r"^\| (C\d+|C10) \| (\d+) \| ([\d, ]+) \|$", txt, re.M):
    code = m.group(1)
    app[code] = [int(x) for x in re.findall(r"\d+", m.group(3))]
for code, c in CLS["classes"].items():
    if app.get(code) != sorted(c["groups"]):
        problems.append(f"appendix {code} != classification.json")
print("appendix classes:", len(app), "| total groups:", sum(len(v) for v in app.values()))
assert sum(len(v) for v in app.values()) == 207

# 4. DOCX integrity ----------------------------------------------------------
d = Document(str(DOCX))
paras = [p.text for p in d.paragraphs]
alltxt = "\n".join(paras) + "\n" + "\n".join(
    "|".join(c.text for c in r.cells) for t in d.tables for r in t.rows)
print("docx: paragraphs", len(paras), "tables", len(d.tables), "chars", len(alltxt))
for k in ["结论先行", "10 个典型代表项目", "G32", "G17", "G83", "G114", "G147",
          "G153", "G126", "G205", "G98", "G37", "48 组", "附录 A", "附录 B",
          "207", "formative", "Task Sheet", "不评分"]:
    if k not in alltxt:
        problems.append(f"DOCX missing: {k}")
for mark in ["**Q1**", "|---", "### "]:
    if mark in alltxt:
        problems.append(f"DOCX has residual markdown: {mark}")
qcount = sum(1 for p in paras if re.match(r'^Q[123] "', p))
print("docx Q lines:", qcount)
if qcount < 30:
    problems.append(f"DOCX only {qcount} question lines")

# 5. tag counts printed in the doc ------------------------------------------
for tag, v in CLS["tags"].items():
    print(f"  {tag}: {len(v['groups'])} groups")
if len(CLS["tags"]["T-QUALITY"]["groups"]) != 48:
    problems.append("T-QUALITY count != 48")
if len(CLS["tags"]["T-DATA"]["groups"]) != 13:
    problems.append("T-DATA count != 13")

print("\n=== RESULT ===")
if problems:
    for p in problems[:30]:
        print("  !", p)
    print("FAILED:", len(problems), "problems")
else:
    print("ALL CHECKS PASSED (10 cards / 30 verbatim questions / 207 groups / docx)")
