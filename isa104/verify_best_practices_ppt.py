# -*- coding: utf-8 -*-
"""Verify the best-practice deck: coverage, cross-file consistency, sources,
notes, and a conservative text-overflow estimate."""
from __future__ import annotations

import math
import pathlib
import re

from pptx import Presentation
from pptx.util import Inches

import bp_data as D

HERE = pathlib.Path(__file__).parent
DECK = HERE / "ISA104_10代表项目_最佳实践调研.pptx"
PROB = []


def check(cond, msg):
    if not cond:
        PROB.append(msg)


prs = Presentation(str(DECK))
slides = list(prs.slides)
print(f"slides = {len(slides)}  (expect 25)")
check(len(slides) == 25, f"slide count {len(slides)} != 25")

# ---- per-slide text extraction -------------------------------------------
def slide_text(s):
    return "\n".join(sh.text_frame.text for sh in s.shapes
                     if sh.has_text_frame and sh.text_frame.text.strip())


def slide_notes(s):
    try:
        return s.notes_slide.notes_text_frame.text
    except Exception:
        return ""


texts = [slide_text(s) for s in slides]
alltext = "\n".join(texts)

# ---- 1. ten representative projects ---------------------------------------
proj_slides = list(range(9, 19))   # zero-based: P10..P19
for i, (si, r) in enumerate(zip(proj_slides, D.REPS)):
    t = texts[si]
    check(f"G{r['g']}" in t, f"P{si+1}: missing G{r['g']}")
    check("BEST PRACTICE" in t, f"P{si+1}: missing best-practice header")
    check("当天可做" in t and r["action"][:12] in t,
          f"P{si+1}: missing action")
    check(r["verify"][:30] in t, f"P{si+1}: missing verify question")
    check("项目在做什么" in t and "调研发现的主要缺口" in t,
          f"P{si+1}: missing left-card sections")
    for head, _, _ in r["bps"]:
        check(head[:10] in t, f"P{si+1}: missing bp head {head[:10]}")
    n = len(re.findall(r"S\d\d", t))
    check(n >= 4, f"P{si+1}: only {n} source codes on slide")
    nt = slide_notes(slides[si])
    check(r["q1"][:25] in nt and r["q2"][:25] in nt and r["q3"][:25] in nt,
          f"P{si+1}: Q1/Q2/Q3 missing in notes")
    check("https://" in nt, f"P{si+1}: no full URL in notes")

print("representative slides P10-P19: 10/10 checked")

# ---- 2. verify questions match the delivered per-lab PPTs -----------------
LAB_START = {1: 1, 2: 19, 3: 36, 4: 55, 5: 73, 6: 92, 7: 106, 8: 121,
             9: 137, 10: 152, 11: 171, 12: 189}
mismatch = []
for r in D.REPS:
    deck = HERE / "PPT" / f"ISA104_Lab{r['lab']:02d}_项目反馈.pptx"
    if not deck.exists():
        mismatch.append(f"G{r['g']}: lab deck missing")
        continue
    p = Presentation(str(deck))
    idx = 1 + (r["g"] - LAB_START[r["lab"]])
    body = "\n".join(sh.text_frame.text for sh in p.slides[idx].shapes
                     if sh.has_text_frame)
    if r["verify"] not in body:
        mismatch.append(f"G{r['g']}: verify not verbatim in Lab {r['lab']} deck")
PROB.extend(mismatch)
print(f"verify-vs-delivered-PPT: {len(D.REPS) - len(mismatch)}/{len(D.REPS)} verbatim")
for m in mismatch:
    print("   MISMATCH", m)

# ---- 3. sources ------------------------------------------------------------
ids = [s["id"] for s in D.SOURCES]
check(len(ids) == 24 and len(set(ids)) == 24, "source ids not unique/24")
ref_text = texts[22] + texts[23]
for i in ids:
    check(i in ref_text, f"source {i} missing from reference slides")
cited_blob = " ".join([
    " ".join(c[3] for c in D.CONCLUSIONS),
    " ".join(i[2] for b in D.CROSS for i in b["items"]),
    " ".join(t[3] for t in D.TIMELINE),
    " ".join(b[2] for r in D.REPS for b in r["bps"]),
    " ".join(f[3] for f in D.FIELD),
    " ".join(i[2] for i in D.BOUNDARY if len(i) > 2),
    " ".join(x for x in [D.OPENING]),
])
used = set(re.findall(r"S\d\d", cited_blob))
unknown = used - set(ids)
unused = set(ids) - used
check(not unknown, f"unknown source codes: {sorted(unknown)}")
check(not unused, f"listed but never cited: {sorted(unused)}")
print(f"sources: {len(ids)} listed, {len(used)} cited, "
      f"unknown={sorted(unknown)}, unused={sorted(unused)}")

# ---- 4. notes contain full URLs -------------------------------------------
for i in [0, 1, 2, 3, 8, 19, 20, 21, 22, 23, 24]:
    check(len(slide_notes(slides[i])) > 40, f"P{i+1}: notes too short")
check(all(q["url"] in slide_notes(slides[22]) + slide_notes(slides[23])
          for q in D.SOURCES), "some full URLs missing from reference notes")

# ---- 5. overflow estimate --------------------------------------------------
def cjk_ratio(txt):
    cjk = len(re.findall(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]", txt))
    return 0.85 if cjk / max(1, len(txt)) > 0.35 else 0.55


def est_lines(txt, width_in, size_pt):
    factor = cjk_ratio(txt)
    per_line = max(6, int(width_in * 72 / (size_pt * factor)))
    total = 0
    for seg in txt.split("\n"):
        total += max(1, math.ceil(len(seg) / per_line))
    return total


overflow = []
for si, s in enumerate(slides):
    for sh in s.shapes:
        if not sh.has_text_frame or not sh.text_frame.text.strip():
            continue
        tf = sh.text_frame
        sizes = [r.font.size.pt for p in tf.paragraphs for r in p.runs
                 if r.font.size]
        if not sizes:
            continue
        size = max(sizes)
        w = sh.width / 914400
        h = sh.height / 914400
        lines = est_lines(tf.text, w, size)
        need = lines * size * 1.16 / 72 + 0.02 * (len(tf.text.split("\n")) - 1)
        if need > h * 1.30 and need - h > 0.10:
            overflow.append((si + 1, round(w, 2), round(h, 2), size, lines,
                             round(need, 2), tf.text[:46].replace("\n", " / ")))
print(f"overflow candidates: {len(overflow)}")
for o in overflow[:40]:
    print("   P%-2d w=%.2f h=%.2f sz=%.1f lines=%d need=%.2f | %s" % o)
check(not overflow, f"{len(overflow)} possible text overflows")

# ---- 6. no markdown leftovers ---------------------------------------------
for mark in ["**", "|---", "### ", "```"]:
    check(mark not in alltext, f"markdown leftover {mark!r}")

# ---- 7. footer / uniform wording ------------------------------------------
for si in range(1, 24):
    check("formative verbal feedback" in texts[si].lower(),
          f"P{si+1}: missing formative footer")
check("No mark" in texts[24] or "no written record" in texts[24].lower(),
      "closing slide missing uniform wording")

print()
if PROB:
    print(f"FAIL: {len(PROB)} problem(s)")
    for p in PROB[:30]:
        print("  -", p)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
