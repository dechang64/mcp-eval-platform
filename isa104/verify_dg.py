# -*- coding: utf-8 -*-
"""Verify the proposal-stage design guidance deck.

Checks framing, English-only, 10 archetypes, sourced practices, verbatim
consistency with the 12 delivered per-lab decks, notes/scripts, and overflow.
"""
from __future__ import annotations

import json
import pathlib
import re

from pptx import Presentation

import bp_en_data as BASE
import dg_data as D

HERE = pathlib.Path(__file__).parent
FN = HERE / "ISA104_Proposal_Stage_Design_Guidance_EN.pptx"
START = {1: 1, 2: 19, 3: 36, 4: 55, 5: 73, 6: 92,
         7: 106, 8: 121, 9: 137, 10: 152, 11: 171, 12: 189}

problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


prs = Presentation(str(FN))
slides = list(prs.slides)
meta = json.loads((HERE / "_dg_meta.json").read_text(encoding="utf-8"))
overflows = json.loads((HERE / "_dg_overflows.json").read_text(encoding="utf-8"))

print(f"=== {FN.name} ===")
print(f"slides: {len(slides)} (expected {D.TOTAL})")
check(len(slides) == D.TOTAL, f"slide count {len(slides)} != {D.TOTAL}")
check(len(meta) == D.TOTAL, "meta row count != slide count")
check([m["p"] for m in meta] == list(range(1, D.TOTAL + 1)), "meta page numbers not 1..N")

# ---- collect visible text and notes ---------------------------------------
visible, note_txt = [], []
for i, s in enumerate(slides, 1):
    vt = "\n".join(sh.text_frame.text for sh in s.shapes
                   if sh.has_text_frame and sh.text_frame.text.strip())
    visible.append(vt)
    nt = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    note_txt.append(nt)
    check("SAY:" in nt, f"P{i:02d} notes missing SAY block")
    check(len(nt) > 220, f"P{i:02d} notes suspiciously short ({len(nt)} chars)")
all_visible = "\n".join(visible)
all_notes = "\n".join(note_txt)

# ---- English only ----------------------------------------------------------
CJK = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
hits_v = CJK.findall(all_visible)
hits_n = CJK.findall(all_notes)
print(f"CJK / full-width chars: visible={len(hits_v)} notes={len(hits_n)}")
check(not hits_v, f"CJK on slides: {sorted(set(hits_v))[:12]}")
check(not hits_n, f"CJK in notes: {sorted(set(hits_n))[:12]}")

# ---- framing: no assessment language -------------------------------------
BANNED = ["What they built", "Where it breaks", "ONE THING TO DO TODAY",
          "调研发现的主要缺口", "最该补的一条", "现状 / 缺口"]
for b in BANNED:
    check(b not in all_visible, f"assessment framing still on a slide: {b!r}")
# the correction is allowed to name old framing explicitly, but must state it is wrong
check("not a product" in all_visible.lower(), "framing correction missing")
check("design blueprint" in all_visible.lower() or "DESIGN BLUEPRINT" in all_visible,
      "no design blueprint on slides")
check("ASK BEFORE THEY BUILD" in all_visible, "no forward-looking question label")

# ---- 10 archetypes --------------------------------------------------------
print(f"blueprints: {len(D.BLUEPRINTS)}")
check(len(D.BLUEPRINTS) == 10, "not 10 blueprints")
check(sorted((b["cls"] for b in D.BLUEPRINTS), key=lambda c: int(c[1:])) ==
      [f"C{i}" for i in range(1, 11)], "blueprint class codes not C1..C10")
check(sum(b["n"] for b in D.BLUEPRINTS) == 207,
      f"archetype counts sum to {sum(b['n'] for b in D.BLUEPRINTS)}, not 207")
for i, bp in enumerate(D.BLUEPRINTS):
    p = 11 + i
    t = visible[p - 1]
    check(bp["cls"] + " " + bp["name"] in t, f"P{p} missing archetype heading")
    check("DESIGN BLUEPRINT" in t, f"P{p} missing blueprint")
    check("SOURCED PRACTICES" in t, f"P{p} missing practices")
    check("WRITE INTO THE DESIGN SPEC" in t, f"P{p} missing spec decision")
    check("ASK BEFORE THEY BUILD" in t, f"P{p} missing forward question")
    check("IF A DEMO EXISTS" in t, f"P{p} missing optional demo branch")
    check(bp["forward_q"] in t, f"P{p} forward question not verbatim on slide")
    check(len(bp["spec"]) == 6, f"{bp['cls']} spec != 6 cells")
    check(len(bp["practices"]) >= 3, f"{bp['cls']} practices < 3")
    check(bp["forward_q"].startswith("Before you build:"),
          f"{bp['cls']} forward question is not design-stage phrased")
    check(f"G{bp['rep']}" in t, f"P{p} missing illustrative group number")
    # every practice must cite a known source id
    for head, body, codes in bp["practices"]:
        check(bool(re.findall(r"S\d\d", codes)), f"{bp['cls']} practice without source")

# ---- verbatim consistency with the 12 delivered per-lab decks -------------
rep_by_g = {r["g"]: r for r in BASE.REPS}
matched, missing = 0, []
for bp in D.BLUEPRINTS:
    rep = rep_by_g[bp["rep"]]
    q = rep["verify"]
    lab, g = rep["lab"], bp["rep"]
    deck = HERE / "PPT" / f"ISA104_Lab{lab:02d}_项目反馈.pptx"
    check(deck.exists(), f"missing per-lab deck {deck.name}")
    if not deck.exists():
        continue
    ppt = Presentation(str(deck))
    idx = 1 + (g - START[lab])
    page = "\n".join(sh.text_frame.text for sh in ppt.slides[idx].shapes
                    if sh.has_text_frame)
    if q in page:
        matched += 1
    else:
        missing.append(f"G{g} (Lab {lab} slide {idx + 1})")
print(f"verbatim demo questions matching per-lab decks: {matched}/10")
check(matched == 10, f"verbatim mismatch: {missing}")

# ---- source register ------------------------------------------------------
ids = {s["id"] for s in D.SOURCES}
print(f"source register: {len(ids)}")
check(len(ids) == 24, "source register != 24")
used = set()
for bp in D.BLUEPRINTS:
    used |= set(re.findall(r"S\d\d", bp["codes"]))
for sh in D.CROSS_SHORT:
    used |= set(re.findall(r"S\d\d", sh[3]))
check(not (used - ids), f"unknown source codes: {sorted(used - ids)}")
check("pnas.org" in all_notes and "unesdoc.unesco.org" in all_notes,
      "full URLs missing from notes")
register = note_txt[22]          # P23 carries the full 24-source register
in_register = set(re.findall(r"S\d\d", register))
check(ids <= in_register, f"source register on P23 misses {sorted(ids - in_register)}")
check(all(q["url"] in register for q in D.SOURCES),
      "P23 register does not carry all 24 full URLs")
print(f"source ids cited in blueprints/baselines: {len(used)}; "
      f"full register on P23: {len(in_register)}/24")

# ---- timing ---------------------------------------------------------------
def secs(mmss):
    m, s = mmss.split(":")
    return int(m) * 60 + int(s)


total = sum(secs(m["dur"]) for m in meta)
print(f"scripted total: {total // 60} min {total % 60} s (label {D.FULL_RUN})")
check(D.FULL_RUN == f"{total // 60} min", "FULL_RUN label != sum of page durations")
check(len(D.SHORT_ROUTE) == 15, f"short route has {len(D.SHORT_ROUTE)} pages, expected 15")
for k in D.SHORT_ROUTE:
    check(k in D.SCRIPTS or k.startswith("P1") or k.startswith("P2"),
          f"short route page {k} has no script")

# ---- overflow -------------------------------------------------------------
print(f"overflow candidates: {len(overflows)}")
for row in overflows:
    print("   ", row)
check(not overflows, f"{len(overflows)} text boxes may overflow")

# ---- summary --------------------------------------------------------------
print()
if problems:
    print(f"*** {len(problems)} PROBLEM(S) ***")
    for p in problems:
        print("  -", p)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
