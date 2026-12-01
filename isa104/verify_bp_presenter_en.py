# -*- coding: utf-8 -*-
"""Verify the all-English presenter deck: language, coverage, scripts,
verbatim questions, sources, timing and conservative overflow estimate."""
from __future__ import annotations

import json
import math
import pathlib
import re

from pptx import Presentation

import bp_en_data as D

HERE = pathlib.Path(__file__).parent
DECK = HERE / "ISA104_10_Representative_Projects_Best_Practice_EN_Presenter.pptx"
PROB = []


def check(cond, msg):
    if not cond:
        PROB.append(msg)


prs = Presentation(str(DECK))
slides = list(prs.slides)
print(f"slides = {len(slides)} (expect 36)")
check(len(slides) == 36, f"slide count {len(slides)} != 36")


def slide_text(s):
    return "\n".join(sh.text_frame.text for sh in s.shapes
                    if sh.has_text_frame and sh.text_frame.text.strip())


def slide_notes(s):
    try:
        return s.notes_slide.notes_text_frame.text
    except Exception:
        return ""


texts = [slide_text(s) for s in slides]
notestexts = [slide_notes(s) for s in slides]
all_text = "\n".join(texts)
all_notes = "\n".join(notestexts)

# ---- 1. all-English: zero CJK / full-width punctuation anywhere -----------
CJK = re.compile(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef\u3400-\u4dbf]")
for i, t in enumerate(texts):
    hits = CJK.findall(t)
    check(not hits, f"P{i+1}: non-Latin text on slide: {''.join(hits[:20])!r}")
for i, t in enumerate(notestexts):
    hits = CJK.findall(t)
    check(not hits, f"P{i+1}: non-Latin text in notes: {''.join(hits[:20])!r}")
print("all-English: " + ("PASS (slides + notes)" if not any("non-Latin" in p for p in PROB)
                         else "FAIL"))

# ---- 2. speaker scripts on every slide -----------------------------------
for i, t in enumerate(notestexts):
    check("SPEAKER SCRIPT" in t and "SAY:" in t, f"P{i+1}: missing speaker script")
    check(len(t) > 180, f"P{i+1}: notes suspiciously short ({len(t)} chars)")
manifest = json.loads((HERE / "_en_deck_manifest.json").read_text(encoding="utf-8"))
check(len(manifest) == 36, f"manifest entries {len(manifest)} != 36")
for m in manifest:
    p = m["page"]
    check(m["say"] in notestexts[p - 1], f"P{p}: SAY text not verbatim in notes")
    check(m["duration"] in notestexts[p - 1], f"P{p}: duration missing from notes")
print(f"speaker scripts: {len(manifest)}/36 slides, all verbatim in notes")

# ---- 3. timing -------------------------------------------------------------
def to_sec(v):
    a, b = v.split(":")
    return int(a) * 60 + int(b)


total = sum(to_sec(m["duration"]) for m in manifest)
print(f"total scripted time = {total//60} min {total%60} s  (declared {D.FULL_RUN})")
check(35 * 60 <= total <= 50 * 60, f"total timing {total}s outside 35-50 min band")
for i, m in enumerate(manifest):
    check(m["page"] == i + 1, f"manifest page order broken at {i+1}")

# ---- 4. ten representative projects, two pages each ----------------------
for idx, r in enumerate(D.REPS):
    pa, pb = 10 + idx * 2, 11 + idx * 2     # zero-based indices
    ta, tb = texts[pa], texts[pb]
    check(f"G{r['g']}" in ta and "WHAT THEY BUILT" in ta and
          "WHERE IT BREAKS" in ta and "WHY THIS CASE" in ta,
          f"P{pa+1}: snapshot page incomplete for G{r['g']}")
    check(f"G{r['g']}" in tb and "ONE THING TO DO TODAY" in tb and
          "ASK THIS" in tb, f"P{pb+1}: practice page incomplete for G{r['g']}")
    for head, _, _ in r["bps"]:
        check(head[:14] in tb, f"P{pb+1}: missing practice head {head[:14]!r}")
    check(r["verify"] in tb, f"P{pb+1}: verify question not verbatim on slide")
    for q in (r["q1"], r["q2"], r["q3"]):
        check(q in notestexts[pa] and q in notestexts[pb],
              f"G{r['g']}: Q missing from one of the two notes")
    check(r["note"] in notestexts[pa],
          f"G{r['g']}: teaching note missing from notes")
print("representatives: 10/10 with page A + page B, 4 practices, action, question, Q1-Q3")

# ---- 5. verbatim questions vs delivered per-lab PPTs ----------------------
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
print(f"verify-vs-delivered-PPT: {len(D.REPS)-len(mismatch)}/{len(D.REPS)} verbatim")
for m in mismatch:
    print("   MISMATCH", m)

# ---- 6. sources -----------------------------------------------------------
ids = [s["id"] for s in D.SOURCES]
check(len(ids) == 24 and len(set(ids)) == 24, "source ids not unique/24")
ref_text = texts[33] + texts[34]
for i in ids:
    check(i in ref_text, f"source {i} missing from reference slides")
cited = " ".join([
    " ".join(c[3] for c in D.CONCLUSIONS),
    " ".join(i[2] for b in D.CROSS for i in b["items"]),
    " ".join(t[3] for t in D.TIMELINE),
    " ".join(b[2] for r in D.REPS for b in r["bps"]),
    " ".join(f[3] for f in D.FIELD),
    " ".join(i[2] for i in D.BOUNDARY if i[2]),
    " ".join(D.MATRIX_CODES),
])
used = set(re.findall(r"S\d\d", cited))
check(not (used - set(ids)), f"unknown source codes: {sorted(used-set(ids))}")
check(not (set(ids) - used), f"listed but never cited: {sorted(set(ids)-used)}")
for q in D.SOURCES:
    check(q["url"] in notestexts[33] + notestexts[34],
          f"{q['id']}: full URL missing from reference notes")
print(f"sources: {len(ids)} listed, {len(used)} cited, all 24 full URLs in notes")

# ---- 7. overflow estimate (English metrics) ------------------------------
def est_lines(txt, width_in, size_pt):
    per_line = max(6, int(width_in * 72 / (size_pt * 0.55)))
    return sum(max(1, math.ceil(len(seg) / per_line)) for seg in txt.split("\n"))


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
                             round(need, 2), tf.text[:52].replace("\n", " / ")))
print(f"overflow candidates: {len(overflow)}")
for o in overflow[:40]:
    print("   P%-2d w=%.2f h=%.2f sz=%.1f lines=%d need=%.2f | %s" % o)
check(not overflow, f"{len(overflow)} possible text overflows")

# ---- 8. footer / wording / leftovers --------------------------------------
for si in range(1, 35):
    check("Formative verbal feedback" in texts[si],
          f"P{si+1}: missing formative footer")
for mark in ["**", "|---", "### ", "```"]:
    check(mark not in all_text, f"markdown leftover {mark!r}")
check("No mark" in texts[35] or "no written record" in texts[35].lower(),
      "closing slide missing uniform wording")
check("45 min" in texts[0] and "20 min" in texts[0],
      "cover missing the two delivery routes")
check(D.FULL_RUN == f"{total//60} min", "FULL_RUN label != scripted total")
for row in D.ROADMAP:
    check(row[2] in texts[1], f"roadmap timing {row[2]} missing from P02")

print()
if PROB:
    print(f"FAIL: {len(PROB)} problem(s)")
    for p in PROB[:40]:
        print("  -", p)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
