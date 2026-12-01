# -*- coding: utf-8 -*-
"""Verify the 12 lab decks: page counts, group coverage, questions, notes, overflow."""
import json
import math
import pathlib
import re

from pptx import Presentation
from pptx.util import Emu

HERE = pathlib.Path(__file__).parent
OUT = HERE / "PPT"
data = json.loads((HERE / "_topics.json").read_text(encoding="utf-8"))

expected = {}
for lab in range(1, 13):
    body = [r for r in data[f"Lab {lab}"][4:] if r and r[0].strip().isdigit()]
    expected[lab] = [int(r[0]) for r in body]

seen_groups = []
problems = []
overflow = []
total_slides = 0

for lab in range(1, 13):
    fn = OUT / f"ISA104_Lab{lab:02d}_项目反馈.pptx"
    if not fn.exists():
        problems.append(f"MISSING {fn.name}")
        continue
    prs = Presentation(str(fn))
    n = len(prs.slides)
    total_slides += n
    if n != len(expected[lab]) + 1:
        problems.append(f"Lab {lab}: slides {n} != {len(expected[lab])+1}")

    cover = "\n".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    for key in ["OPENING LINE", "FORMATIVE ONLY", f"Lab {lab}", "10-MINUTE RHYTHM"]:
        if key not in cover:
            problems.append(f"Lab {lab} cover missing {key}")

    lab_groups = []
    for i in range(1, n):
        slide = prs.slides[i]
        shapes = [sh for sh in slide.shapes if sh.has_text_frame]
        texts = [sh.text for sh in shapes]
        joined = "\n".join(texts)

        gm = re.search(r"^G(\d+)$", joined, flags=re.M)
        if not gm:
            problems.append(f"Lab {lab} slide {i}: no group chip")
            continue
        g = int(gm.group(1))
        lab_groups.append(g)
        seen_groups.append(g)

        for key in ["PROJECT DESCRIPTION", "FEEDBACK QUESTIONS", "Q1", "Q2", "Q3",
                    "OPTIONAL 30-SECOND PROBE"]:
            if key not in joined:
                problems.append(f"Lab {lab} G{g}: missing {key}")

        # question texts: the shape right after each Qn label
        for qi in ["Q1", "Q2", "Q3"]:
            try:
                k = texts.index(qi)
            except ValueError:
                problems.append(f"Lab {lab} G{g}: no {qi} label")
                continue
            q = texts[k + 1] if k + 1 < len(texts) else ""
            if len(q) < 30 or "**" in q:
                problems.append(f"Lab {lab} G{g}: bad {qi} text = {q[:60]!r}")

        # description body
        try:
            kd = next(k for k, t in enumerate(texts)
                      if t.startswith("PROJECT DESCRIPTION"))
            desc_txt = texts[kd + 1]
            if len(desc_txt) < 20:
                problems.append(f"Lab {lab} G{g}: description too short")
            if "[excerpt" in desc_txt and "speaker notes" not in desc_txt:
                problems.append(f"Lab {lab} G{g}: broken excerpt marker")
        except (StopIteration, IndexError):
            problems.append(f"Lab {lab} G{g}: no description body")

        # speaker notes hold the full verbatim description
        try:
            notes = slide.notes_slide.notes_text_frame.text
            if "FULL PROJECT DESCRIPTION" not in notes:
                problems.append(f"Lab {lab} G{g}: notes missing full description")
        except Exception as e:
            problems.append(f"Lab {lab} G{g}: notes unreadable ({e})")

        # rough overflow estimate for the two dense text boxes
        for sh in shapes:
            if not sh.has_text_frame or not sh.text.strip():
                continue
            sizes = [r.font.size.pt for p in sh.text_frame.paragraphs
                     for r in p.runs if r.font.size]
            if not sizes:
                continue
            fs = max(sizes)
            w_in = Emu(sh.width).inches
            h_in = Emu(sh.height).inches
            cpl = max(8, int(w_in / (fs * 0.0088)))   # rough chars per line
            lines = sum(max(1, math.ceil(len(seg) / cpl))
                        for seg in sh.text.split("\n"))
            line_h = fs * 1.12 / 72
            if lines * line_h > h_in * 1.10 and len(sh.text) > 120:
                overflow.append((lab, g, round(lines * line_h, 2),
                                 round(h_in, 2), sh.text[:45].replace("\n", " ")))

    if lab_groups != expected[lab]:
        problems.append(f"Lab {lab}: group order mismatch "
                        f"{lab_groups[:3]}... vs {expected[lab][:3]}...")

print("=== VERIFY ===")
print("decks:", len(list(OUT.glob('ISA104_Lab*_项目反馈.pptx'))),
      "total slides:", total_slides, "group slides:", len(seen_groups))
print("group coverage:", len(seen_groups), "unique:", len(set(seen_groups)),
      "min/max:", min(seen_groups), max(seen_groups),
      "missing:", [g for g in range(1, 208) if g not in seen_groups],
      "dupes:", [g for g in set(seen_groups) if seen_groups.count(g) > 1])
print("problems:", len(problems))
for p in problems[:25]:
    print("  !", p)
print("possible overflow boxes:", len(overflow))
for o in overflow[:12]:
    print("  ~", o)
if not problems:
    print("RESULT: ALL CHECKS PASSED")
