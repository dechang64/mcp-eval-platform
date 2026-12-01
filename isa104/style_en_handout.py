# -*- coding: utf-8 -*-
"""Add Word heading levels to the speaker-script docx produced by
md2docx.py, so the 36 slide scripts are navigable and foldable.

Run AFTER md2docx.py:
  "C:/Program Files/Python310/python" style_en_handout.py
"""
from __future__ import annotations

import pathlib
import re

from docx import Document
from docx.shared import Pt, RGBColor

HERE = pathlib.Path(__file__).parent
FN = HERE / "ISA104_10_Representative_Projects_EN_Speaker_Script.docx"

d = Document(str(FN))
H1 = {
    "How to use this handout", "Timing at a glance", "Per-slide speaker scripts",
}
NAVY = RGBColor(0x12, 0x30, 0x4F)
BLUE = RGBColor(0x1F, 0x5C, 0x99)

n_title = n_h1 = n_h2 = 0
for i, p in enumerate(d.paragraphs):
    t = p.text.strip()
    if not t or p.style.name.startswith("Heading"):
        continue
    if i < 2:
        p.style = d.styles["Title"] if i == 0 else d.styles["Heading 1"]
        n_title += 1
    elif t in H1 or re.match(r"^Appendix [A-D] \|", t):
        p.style = d.styles["Heading 1"]
        n_h1 += 1
    elif re.match(r"^P\d\d \|", t):
        p.style = d.styles["Heading 2"]
        n_h2 += 1

# Consistent colours / sizes for the new headings.
for p in d.paragraphs:
    if p.style.name == "Heading 1":
        for r in p.runs:
            r.font.color.rgb = NAVY
            r.font.size = Pt(15)
    elif p.style.name == "Heading 2":
        for r in p.runs:
            r.font.color.rgb = BLUE
            r.font.size = Pt(12.5)

d.save(str(FN))
print(f"styled: title blocks={n_title}, H1={n_h1}, H2={n_h2}, file={FN.name}")
