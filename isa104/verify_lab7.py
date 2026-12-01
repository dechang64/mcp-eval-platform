# -*- coding: utf-8 -*-
"""Verify Lab 7 detailed-feedback card, DOCX, and the synced PPT deck."""
import pathlib
import re

from docx import Document
from pptx import Presentation

HERE = pathlib.Path(__file__).parent
MD = HERE / "Lab07_详细反馈材料.md"
DOCX = HERE / "Lab07_详细反馈材料.docx"
PPTX = HERE / "PPT" / "ISA104_Lab07_项目反馈.pptx"

md = MD.read_text(encoding="utf-8")
blocks = re.split(r"(?=^### G\d+ · )", md, flags=re.M)
cards = {}
for b in blocks:
    m = re.match(r"^### G(\d+) · (.+)", b)
    if not m:
        continue
    g = int(m.group(1))
    qs = {int(k): v.strip().strip('"').strip()
          for k, v in re.findall(r"^\*\*Q([123])\*\*\s+(.+)$", b, flags=re.M)}
    cards[g] = {
        "title": m.group(2).strip(),
        "qs": qs,
        "fields": {k: b.count("**" + k + "**")
                   for k in ["定位", "观察", "必问", "探针", "建议", "维度"]},
    }

print("=== MARKDOWN ===")
print("cards:", len(cards), "range:", min(cards), "-", max(cards),
      "missing:", [g for g in range(106, 121) if g not in cards])
assert len(cards) == 15 and set(cards) == set(range(106, 121))
for g, c in cards.items():
    assert len(c["qs"]) == 3, (g, c["qs"])
    for k in ["定位", "观察", "必问", "探针", "建议", "维度"]:
        assert c["fields"][k] >= 1, (g, k, c["fields"])
print("15/15 cards have 定位/观察/必问/探针/建议/维度 and 3 English questions")

print("\n=== DOCX ===")
d = Document(str(DOCX))
ps = [p.text for p in d.paragraphs]
body = "\n".join(ps) + "\n" + "\n".join(
    "|".join(c.text for c in r.cells) for t in d.tables for r in t.rows)
heads = [t for t in ps if re.match(r"^G\d+ · ", t)]
qs = [t for t in ps if re.match(r'^Q[123] "', t)]
print("paragraphs:", len(ps), "tables:", len(d.tables),
      "card headings:", len(heads), "English Q lines:", len(qs),
      "chars:", len(body))
for k in ["formative", "Task Sheet", "不评分", "G117", "G116", "G109", "G120",
          "D1–D5 全部（口头补述）"]:
    assert k in body, k
for mark in ["**", "```", "|---", "### "]:
    assert mark not in body, (mark, body.count(mark))
assert len(heads) == 15 and len(qs) == 45
print("DOCX clean: 15 headings / 45 Q lines / no residual Markdown")

print("\n=== PPTX (synced bespoke questions) ===")
prs = Presentation(str(PPTX))
print("slides:", len(prs.slides))
assert len(prs.slides) == 16
mismatch = []
for i, g in enumerate(range(106, 121), start=1):
    texts = [sh.text for sh in prs.slides[i].shapes if sh.has_text_frame]
    chip = re.search(r"^G(\d+)$", "\n".join(texts), flags=re.M)
    assert chip and int(chip.group(1)) == g, (i, g)
    for qi in (1, 2, 3):
        q = texts[texts.index(f"Q{qi}") + 1]
        if q != cards[g]["qs"][qi]:
            mismatch.append((g, qi, q[:60], cards[g]["qs"][qi][:60]))
print("group/question mismatches:", len(mismatch))
for m in mismatch[:8]:
    print("  !", m)
assert not mismatch
print("PPT pages 2-16 match the card's Q1/Q2/Q3 verbatim")

print("\nRESULT: ALL LAB 7 CHECKS PASSED")
