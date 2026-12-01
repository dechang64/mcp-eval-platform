# -*- coding: utf-8 -*-
"""Build the PROPOSAL-STAGE DESIGN GUIDANCE deck (24 slides, all English).

Run with Python310 (has python-pptx):
  "C:/Program Files/Python310/python" build_design_guidance_ppt.py

Data: dg_data.py + bp_en_data.py   Verify: verify_dg.py
Handout: export_dg_script.py

Framing: the input is a one-paragraph sign-up proposal, NOT a built agent.
No slide assesses, ranks or gap-finds a group.
"""
from __future__ import annotations

import math
import pathlib
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import bp_en_data as BASE
import dg_data as D

HERE = pathlib.Path(__file__).parent
OUT = HERE / "ISA104_Proposal_Stage_Design_Guidance_EN.pptx"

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
W, H = 13.333, 7.5
TOTAL = D.TOTAL

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]
PAGE = [0]
SLIDE_META = []          # (page, title, duration, script_key, extra)
OVERFLOWS = []           # text boxes whose estimated height exceeds the box

PAL = {"BLUE": BLUE, "GREEN": GREEN, "ORANGE": ORANGE}
BG = {"BLUE": LIGHT, "GREEN": GREEN_BG, "ORANGE": ORANGE_BG}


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
         align=PP_ALIGN.LEFT, italic=False, spacing=1.06,
         anchor=MSO_ANCHOR.TOP, space_after=2, tag=""):
    body = str(body)
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    # Conservative fit estimate: ~0.53 em average glyph width for Calibri.
    cpl = max(8, int(w * 72 / (size * 0.53)))
    for i, line in enumerate(body.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.name = EN
        r.font.color.rgb = color
    lines = sum(max(1, math.ceil(len(seg) / cpl)) for seg in body.split("\n"))
    need = lines * size * spacing * 1.02 / 72 + 0.02
    if need > h * 1.10:
        OVERFLOWS.append((PAGE[0], tag or body[:36], round(need, 2), round(h, 2)))
    return box


def chip(slide, x, y, w, h, label, fill, fg, size=9):
    rect(slide, x, y, w, h, fill, radius=True)
    text(slide, x, y + 0.01, w, h - 0.02, label, size, fg, True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0,
         tag="chip:" + label[:24])


def src_note(slide, codes, x, y, w=1.5):
    text(slide, x, y, w, 0.30, codes, 8.2, BLUE,
         align=PP_ALIGN.RIGHT, spacing=1.02, tag="source:" + codes)


def source_block(codes):
    ids = re.findall(r"S\d\d", codes)
    out = []
    for i in ids:
        s = next((q for q in D.SOURCES if q["id"] == i), None)
        if s:
            out.append(f"{i} [{s['grade']}] {s['name']} | {s['ver']}\n    {s['url']}")
    return "\n".join(out)


def new_slide(kicker, title, duration="1:00", dark=False, sub=""):
    PAGE[0] += 1
    s = prs.slides.add_slide(BLANK)
    bg = NAVY if dark else WHITE
    rect(s, 0, 0, W, H, bg)
    fg = WHITE if dark else NAVY
    if not dark:
        rect(s, 0, 0, 0.14, H, BLUE)
    text(s, 0.62, 0.30, 8.6, 0.26, kicker.upper(), 9.2,
         PALE if dark else BLUE, True, tag="kicker")
    text(s, 0.62, 0.62, 12.05, 0.54, title, 23 if len(title) < 66 else 20,
         fg, True, spacing=0.98, tag="title")
    if sub:
        text(s, 0.62, 1.15, 12.05, 0.32, sub, 10.6,
             PALE if dark else GREY, tag="subtitle")
    if not dark:
        rect(s, 0.62, 1.47 if sub else 1.29, 12.05, 0.018, BORDER)
    text(s, 0.62, 7.13, 8.9, 0.22,
         "ISA104 | Proposal-stage design guidance | input = sign-up proposals, not final submissions",
         8.2, MID if dark else GREY, tag="footer")
    text(s, 10.60, 7.13, 2.05, 0.22,
         f"P{PAGE[0]:02d} / {TOTAL}  |  {duration}", 8.2,
         MID if dark else GREY, align=PP_ALIGN.RIGHT, tag="footer-page")
    return s


def script_of(key):
    """(duration, say, transition) -> (say, transition)."""
    return D.SCRIPTS[key][1], D.SCRIPTS[key][2]


def notes(slide, say, transition="", shortcut="", extra=""):
    parts = [f"SPEAKER SCRIPT | P{PAGE[0]:02d} / {TOTAL}",
             "", "SAY:", say]
    if transition:
        parts += ["", "TRANSITION:", transition]
    if shortcut:
        parts += ["", "IF SHORT ON TIME:", shortcut]
    if extra:
        parts += ["", extra]
    slide.notes_slide.notes_text_frame.text = "\n".join(parts)


# ---------------------------------------------------------------------------
# P01 Cover
# ---------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
PAGE[0] = 1
rect(s, 0, 0, W, H, NAVY)
rect(s, 0.62, 0.78, 0.10, 1.30, ORANGE)
text(s, 0.92, 0.80, 11.4, 0.30, "ISA104  |  2026-27 S1  |  FORMATIVE FEEDBACK & Q&A",
     11, PALE, True, tag="cover-kicker")
text(s, 0.92, 1.42, 11.4, 1.32,
     "Under This Topic,\nWhat Would Best Practice Look Like?", 32, WHITE, True,
     spacing=1.02, tag="cover-title")
text(s, 0.92, 3.02, 11.0, 0.72, D.SUBTITLE, 13, PALE, spacing=1.12,
     tag="cover-sub")
rect(s, 0.92, 4.06, 11.45, 0.86, RGBColor(0x1B, 0x3E, 0x63), radius=True)
text(s, 1.14, 4.22, 11.0, 0.54,
     "FRAMING CORRECTION  |  We read a one-paragraph sign-up proposal, not the final submitted "
     "agent. This deck gives design guidance under each topic - it does not assess any group.",
     11.4, WHITE, True, spacing=1.08, tag="cover-framing")
text(s, 0.92, 5.32, 11.4, 0.30,
     f"10 topic archetypes  |  207 proposals  |  24 sourced references  |  searched {D.SEARCH_DATE}",
     10.6, PALE, tag="cover-meta")
text(s, 0.92, 5.76, 11.4, 0.30,
     f"Full run {D.FULL_RUN}  /  Short route {D.SHORT_RUN}  |  every page has a verbatim speaker script in the notes",
     10.6, PALE, tag="cover-route")
text(s, 0.92, 6.98, 11.4, 0.24,
     "Replaces the assessment framing of the earlier 36-slide presenter edition (v1, retained as research archive).",
     9, MID, tag="cover-v1")
SLIDE_META.append((1, "Cover: Under This Topic, What Would Best Practice Look Like?",
                   "0:45", "P01", "cover"))
say, trans = script_of("P01")
notes(s, say, trans,
      "Use P02, P03, P05, the ten blueprint pages and P21 + P24 - about 12 minutes.")

# ---------------------------------------------------------------------------
# P02 What we actually read
# ---------------------------------------------------------------------------
s = new_slide("P02 | framing", "What we actually read - and what we have not seen",
              "1:30", sub="A proposal is not a product. Absence in a short proposal is not absence in the project.")
for i, (head, colname, items) in enumerate(D.CORRECTION):
    x = 0.62 + i * 4.10
    c = PAL[colname]
    rect(s, x, 1.66, 3.86, 5.24, BG[colname], BORDER, radius=True)
    chip(s, x + 0.18, 1.82, 2.30, 0.30, head, c, WHITE, 9.2)
    for j, item in enumerate(items):
        yy = 2.32 + j * 1.48
        rect(s, x + 0.20, yy + 0.08, 0.05, 0.05, c)
        text(s, x + 0.36, yy, 3.30, 1.32, item, 9.8, DARK, spacing=1.08,
             tag=f"P02-{i}-{j}")
SLIDE_META.append((2, "What we actually read - and what we have not seen", "1:30", "P02", ""))
notes(s, *script_of("P02"),
      "Read the middle column only. It is the whole justification for this edition.")

# ---------------------------------------------------------------------------
# P03 Verb discipline
# ---------------------------------------------------------------------------
s = new_slide("P03 | wording", "Ask about design decisions, not about a demo",
              "1:30", sub="Left: what we should stop saying. Right: the design-stage replacement.")
rect(s, 0.62, 1.70, 12.05, 0.38, NAVY, radius=True)
text(s, 0.80, 1.78, 5.70, 0.24, "DON'T SAY (presupposes a built agent)", 9.8, WHITE, True,
     tag="P03-head-L")
text(s, 6.86, 1.78, 5.60, 0.24, "SAY INSTEAD (asks about a decision)", 9.8, WHITE, True,
     tag="P03-head-R")
for i, (bad, good) in enumerate(D.VERB_SWAPS):
    y = 2.14 + i * 0.58
    rect(s, 0.62, y, 12.05, 0.54, CARD if i % 2 == 0 else LIGHT, radius=True)
    text(s, 0.80, y + 0.12, 5.68, 0.34, bad, 10.4, ORANGE, spacing=1.02,
         tag=f"P03-bad-{i}")
    text(s, 6.86, y + 0.12, 5.60, 0.34, good, 10.4, NAVY, spacing=1.02,
         tag=f"P03-good-{i}")
text(s, 0.62, 6.86, 12.05, 0.26,
     "Exception: the verbatim verification questions already in the per-lab decks remain valid - "
     "but only as a SECOND branch when a group volunteers a demo.", 9.4, GREY, italic=True,
     tag="P03-note")
SLIDE_META.append((3, "Ask about design decisions, not about a demo", "1:30", "P03", ""))
notes(s, *script_of("P03"),
      "Read three pairs aloud; staff will copy the right-hand column instinctively.")

# ---------------------------------------------------------------------------
# P04 Frame
# ---------------------------------------------------------------------------
s = new_slide("P04 | method", "Topic -> decisions -> blueprint -> one question",
              "1:00", sub="Four steps. We never jump from a topic to a verdict.")
for i, (num, head, body) in enumerate(D.FRAME):
    x = 0.62 + i * 3.07
    rect(s, x, 1.86, 2.86, 4.28, CARD, BORDER, radius=True)
    chip(s, x + 0.18, 2.04, 0.44, 0.30, num, BLUE, WHITE, 9.4)
    text(s, x + 0.18, 2.52, 2.50, 0.54, head, 12.2, NAVY, True, spacing=1.02,
         tag=f"P04-head-{i}")
    text(s, x + 0.18, 3.18, 2.50, 2.62, body, 10.2, DARK, spacing=1.10,
         tag=f"P04-body-{i}")
    if i < 3:
        text(s, x + 2.90, 3.66, 0.20, 0.30, ">", 15, BLUE, True,
             align=PP_ALIGN.CENTER, tag=f"P04-arrow-{i}")
rect(s, 0.62, 6.34, 12.05, 0.50, GREEN_BG, radius=True)
text(s, 0.80, 6.44, 11.70, 0.30,
     "OUTPUT OF THIS DECK: a design brief per topic archetype, not an evaluation of any group.",
     10.6, GREEN, True, tag="P04-bottom")
SLIDE_META.append((4, "Topic -> decisions -> blueprint -> one question", "1:00", "P04", ""))
notes(s, *script_of("P04"))

# ---------------------------------------------------------------------------
# P05 Landscape
# ---------------------------------------------------------------------------
s = new_slide("P05 | landscape", "Ten topic archetypes, one design imperative each",
              "1:30", sub="207 proposals, mutually exclusive main classes. Group numbers are illustrations, not judgements.")
heads = ["CLASS", "TOPIC ARCHETYPE", "GROUPS", "ONE DESIGN IMPERATIVE", "EVIDENCE"]
xs = [0.62, 1.62, 4.62, 5.62, 11.42]
ws = [0.94, 2.94, 0.94, 5.74, 1.25]
rect(s, 0.62, 1.70, 12.05, 0.36, NAVY, radius=True)
for x, w, h in zip(xs, ws, heads):
    text(s, x + 0.10, 1.78, w - 0.12, 0.24, h, 9.2, WHITE, True, tag="P05-head")
for i, bp in enumerate(D.BLUEPRINTS):
    y = 2.10 + i * 0.465
    rect(s, 0.62, y, 12.05, 0.445, CARD if i % 2 == 0 else LIGHT, radius=True)
    text(s, xs[0] + 0.10, y + 0.10, ws[0] - 0.12, 0.26, bp["cls"], 9.8, BLUE, True,
         tag=f"P05-cls-{i}")
    text(s, xs[1] + 0.10, y + 0.10, ws[1] - 0.12, 0.26, bp["name"], 9.6, DARK,
         tag=f"P05-name-{i}")
    text(s, xs[2] + 0.10, y + 0.10, ws[2] - 0.12, 0.26, str(bp["n"]), 9.8, NAVY, True,
         tag=f"P05-n-{i}")
    text(s, xs[3] + 0.10, y + 0.09, ws[3] - 0.12, 0.30, bp["imperative"], 9.0, DARK,
         spacing=1.0, tag=f"P05-imp-{i}")
    text(s, xs[4] + 0.02, y + 0.10, ws[4] - 0.08, 0.26,
         " ".join(re.findall(r"S\d\d", bp["codes"])), 7.6, BLUE,
         align=PP_ALIGN.RIGHT, tag=f"P05-src-{i}")
text(s, 0.62, 6.86, 12.05, 0.26,
     "C1 + C3 + C5 = 100 of 207 groups (48.3%). C8 has only 8 groups but carries account, grade, "
     "financial, location and auto-send risk.", 9.4, GREY, tag="P05-note")
SLIDE_META.append((5, "Ten topic archetypes, one design imperative each", "1:30", "P05", ""))
notes(s, *script_of("P05"),
      "Show only the C1, C7 and C8 rows, then move to the blueprints.")

# ---------------------------------------------------------------------------
# P06-P09 Four cross-cutting design baselines
# ---------------------------------------------------------------------------
for i, cross in enumerate(BASE.CROSS):
    pno = 6 + i
    letter = "ABCD"[i]
    short = D.CROSS_SHORT[i]
    s = new_slide(f"P{pno:02d} | cross-cutting baseline {letter}",
                  f"Baseline {letter} | {cross['sub']}", "1:15",
                  sub=D.BASELINE_INTRO)
    text(s, 0.62, 1.72, 12.05, 0.34, cross["title"], 13.2, NAVY, True,
         tag=f"P{pno}-title")
    for j, (head, body, codes) in enumerate(cross["items"]):
        col, row = j % 2, j // 2
        x = 0.62 + col * 6.12
        y = 2.20 + row * 1.44
        rect(s, x, y, 5.93, 1.32, CARD, BORDER, radius=True)
        chip(s, x + 0.14, y + 0.12, 0.34, 0.26, str(j + 1), BLUE, WHITE, 9)
        text(s, x + 0.60, y + 0.11, 4.18, 0.28, head, 10.8, NAVY, True,
             tag=f"P{pno}-h-{j}")
        src_note(s, codes, x + 4.62, y + 0.11, 1.20)
        text(s, x + 0.18, y + 0.48, 5.56, 0.78, body, 9.3, DARK, spacing=1.06,
             tag=f"P{pno}-b-{j}")
    rect(s, 0.62, 6.62, 12.05, 0.42, GREEN_BG, radius=True)
    text(s, 0.80, 6.67, 11.70, 0.34,
         "WRITE THIS INTO THE DESIGN SPEC  |  " + short[2], 9.0, GREEN, True,
         spacing=1.0, tag=f"P{pno}-spec")
    SLIDE_META.append((pno, f"Baseline {letter} | {cross['sub']}", "1:15", f"P{pno:02d}", ""))
    notes(s, *script_of(f"P{pno:02d}"),
          "State the one-line design-spec sentence at the bottom and move on.",
          "SOURCES\n" + source_block(short[3]))

# ---------------------------------------------------------------------------
# P10 Field protocol
# ---------------------------------------------------------------------------
s = new_slide("P10 | in the lab", "Ten minutes per group: 9 dialogue + 1 handover",
              "1:15", sub="Two must-asks, one rotating question, one suggestion. No mark, no written record.")
for i, (label, body) in enumerate(D.PROTOCOL):
    col, row = i % 2, i // 2
    x = 0.62 + col * 6.12
    y = 1.76 + row * 1.66
    rect(s, x, y, 5.93, 1.52, CARD, BORDER, radius=True)
    chip(s, x + 0.16, y + 0.14, 2.10, 0.30, label, NAVY, WHITE, 9.2)
    text(s, x + 0.18, y + 0.56, 5.56, 0.88, body, 9.8, DARK, spacing=1.08,
         tag=f"P10-b-{i}")
text(s, 0.62, 6.78, 12.05, 0.34, "UNIFORM OPENING  |  " + D.OPENING, 8.6, GREY,
     italic=True, spacing=1.0, tag="P10-opening")
SLIDE_META.append((10, "Ten minutes per group: 9 dialogue + 1 handover", "1:15", "P10", ""))
notes(s, *script_of("P10"),
      "Read the uniform opening and the 9+1 rule only.")

# ---------------------------------------------------------------------------
# P11-P20 Ten blueprint pages
# ---------------------------------------------------------------------------
rep_by_g = {r["g"]: r for r in BASE.REPS}
for i, bp in enumerate(D.BLUEPRINTS):
    pno = 11 + i
    rep = rep_by_g[bp["rep"]]
    demo_q = rep["verify"]          # verbatim from the delivered per-lab decks
    s = new_slide(
        f"P{pno:02d} | blueprint {bp['cls']} of C10",
        f"{bp['cls']} {bp['name']}: what best practice looks like", "1:15",
        sub=f"{bp['n']} groups in this archetype  |  Illustration: G{bp['rep']} (Lab {bp['lab']}) - "
            f"a topic example, not a judgement  |  {bp['imperative']}")

    # left: six-cell design blueprint
    text(s, 0.62, 1.70, 5.90, 0.26, "DESIGN BLUEPRINT - SIX CELLS TO SPECIFY BEFORE BUILDING",
         9.4, BLUE, True, tag=f"P{pno}-lh")
    for j, (label, body) in enumerate(bp["spec"]):
        y = 2.02 + j * 0.78
        rect(s, 0.62, y, 5.90, 0.72, CARD if j % 2 == 0 else LIGHT, BORDER, radius=True)
        text(s, 0.76, y + 0.08, 2.10, 0.24, label, 8.8, BLUE, True,
             tag=f"P{pno}-lab-{j}")
        text(s, 2.72, y + 0.07, 3.68, 0.58, body, 8.5, DARK, spacing=1.02,
             tag=f"P{pno}-spec-{j}")

    # right: three sourced practices
    text(s, 6.78, 1.70, 5.89, 0.26, "SOURCED PRACTICES FOR THIS TOPIC", 9.4, BLUE, True,
         tag=f"P{pno}-rh")
    for j, (head, body, codes) in enumerate(bp["practices"]):
        y = 2.02 + j * 1.52
        rect(s, 6.78, y, 5.89, 1.42, CARD, BORDER, radius=True)
        chip(s, 6.92, y + 0.12, 0.32, 0.26, str(j + 1), NAVY, WHITE, 9)
        text(s, 7.34, y + 0.11, 3.86, 0.30, head, 10.4, NAVY, True,
             tag=f"P{pno}-ph-{j}")
        src_note(s, codes, 11.22, y + 0.11, 1.32)
        text(s, 6.94, y + 0.48, 5.60, 0.88, body, 8.9, DARK, spacing=1.04,
             tag=f"P{pno}-pb-{j}")

    # bottom: decision / forward question / optional demo question
    rect(s, 0.62, 6.02, 12.05, 0.36, GREEN_BG, radius=True)
    text(s, 0.76, 6.08, 11.80, 0.26,
         "WRITE INTO THE DESIGN SPEC  |  " + bp["decision"], 8.9, GREEN, True,
         tag=f"P{pno}-decision")
    rect(s, 0.62, 6.42, 12.05, 0.36, ORANGE_BG, radius=True)
    text(s, 0.76, 6.48, 11.80, 0.26,
         'ASK BEFORE THEY BUILD  |  "' + bp["forward_q"] + '"', 8.7, ORANGE, True,
         tag=f"P{pno}-forward")
    text(s, 0.62, 6.83, 12.05, 0.26,
         'IF A DEMO EXISTS (optional second branch, verbatim from the per-lab deck)  |  "' + demo_q + '"',
         8.4, GREY, italic=True, tag=f"P{pno}-demo")

    nxt = D.BLUEPRINTS[i + 1]["name"] if i + 1 < len(D.BLUEPRINTS) else "the question bank"
    say = (
        f"Topic archetype {i + 1} of ten: {bp['name']}, covering {bp['n']} of the 207 proposals. "
        f"I want to be careful with the framing: G{bp['rep']} from Lab {bp['lab']} is only an "
        f"illustration of this topic. We have read a one-paragraph sign-up proposal, we have not "
        f"seen the built agent, and we are not assessing this group. The question is: under a "
        f"topic like this, what would a well-designed agent have to specify? Six cells on the left - "
        f"{bp['spec'][0][0].lower()}, {bp['spec'][1][0].lower()}, {bp['spec'][2][0].lower()} "
        f"and so on. The one design imperative for this archetype is: {bp['imperative']} "
        f"Three sourced practices on the right: {bp['practices'][0][0]}, "
        f"{bp['practices'][1][0]}, and {bp['practices'][2][0]}. "
        f"One decision to write into the design spec now: {bp['decision']} "
        f"And the question to ask in the lab is forward-looking - {bp['forward_q']} "
        f"Use the verbatim verification question on screen only if the group volunteers a demo. "
        f"Teaching note: {bp['teaching']}")
    trans = f"Next archetype: {nxt}."
    extra = ("EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)\n"
             f"  Q1: {rep['q1']}\n  Q2: {rep['q2']}\n  Q3: {rep['q3']}\n\n"
             + "SOURCES\n" + source_block(bp["codes"]))
    notes(s, say, trans,
          "Read only the design imperative, the one decision and the forward-looking question.",
          extra)
    SLIDE_META.append((pno, f"{bp['cls']} {bp['name']}: what best practice looks like",
                       "1:15", f"P{pno:02d}", f"G{bp['rep']}"))

# ---------------------------------------------------------------------------
# P21 Question bank
# ---------------------------------------------------------------------------
s = new_slide("P21 | field question bank", "One design-stage question per archetype",
              "1:30", sub="Use the left column first. The right column is a verbatim, optional branch only when a demo exists.")
rect(s, 0.62, 1.70, 12.05, 0.34, NAVY, radius=True)
text(s, 0.78, 1.77, 0.66, 0.24, "CLASS", 9.0, WHITE, True, tag="P21-h0")
text(s, 1.50, 1.77, 5.46, 0.24, "ASK BEFORE THEY BUILD", 9.0, WHITE, True, tag="P21-h1")
text(s, 7.10, 1.77, 5.34, 0.24, "IF A DEMO EXISTS (verbatim, per-lab deck)", 9.0, WHITE, True,
     tag="P21-h2")
for i, bp in enumerate(D.BLUEPRINTS):
    y = 2.10 + i * 0.465
    demo_q = rep_by_g[bp["rep"]]["verify"]
    rect(s, 0.62, y, 12.05, 0.445, CARD if i % 2 == 0 else LIGHT, radius=True)
    text(s, 0.78, y + 0.11, 0.62, 0.26, bp["cls"], 9.2, BLUE, True,
         tag=f"P21-cls-{i}")
    text(s, 1.50, y + 0.085, 5.46, 0.32, bp["forward_q"], 8.4, DARK, spacing=1.0,
         tag=f"P21-fwd-{i}")
    text(s, 7.10, y + 0.085, 5.34, 0.32, demo_q, 8.4, GREY, spacing=1.0,
         tag=f"P21-demo-{i}")
text(s, 0.62, 6.86, 12.05, 0.26,
     "The right column is reproduced verbatim from the 12 delivered per-lab decks so the two "
     "sets of material never contradict each other in the room.", 9.0, GREY, italic=True,
     tag="P21-note")
SLIDE_META.append((21, "One design-stage question per archetype", "1:30", "P21", ""))
notes(s, *script_of("P21"),
      "Print this page. It is the one staff will hold.")

# ---------------------------------------------------------------------------
# P22 Staff briefing
# ---------------------------------------------------------------------------
s = new_slide("P22 | staff briefing", "Twenty minutes before the lab",
              "1:30", sub="What to say, what a good design explanation sounds like, and the boundaries we hold.")
for i, (mins, head, body) in enumerate(D.STAFF):
    y = 1.74 + i * 1.28
    rect(s, 0.62, y, 12.05, 1.16, CARD, BORDER, radius=True)
    chip(s, 0.78, y + 0.16, 0.92, 0.30, mins, NAVY, WHITE, 9.2)
    text(s, 1.88, y + 0.14, 3.32, 0.34, head, 11.2, NAVY, True,
         tag=f"P22-h-{i}")
    text(s, 1.88, y + 0.52, 10.50, 0.58, body, 9.5, DARK, spacing=1.06,
         tag=f"P22-b-{i}")
rect(s, 0.62, 6.92, 12.05, 0.24, ORANGE_BG, radius=True)
text(s, 0.76, 6.94, 11.80, 0.20,
     "Say out loud: these groups are illustrations of topics, not a ranking.", 8.8, ORANGE, True,
     tag="P22-note")
SLIDE_META.append((22, "Twenty minutes before the lab", "1:30", "P22", ""))
notes(s, *script_of("P22"))

# ---------------------------------------------------------------------------
# P23 Evidence & caveats
# ---------------------------------------------------------------------------
s = new_slide("P23 | evidence and caveats", "Evidence grades and the limits of this guidance",
              "1:15", sub="Regulation is cited as a design baseline only - never as a compliance finding.")
for i, (label, body) in enumerate(D.CAVEATS):
    y = 1.76 + i * 1.00
    rect(s, 0.62, y, 12.05, 0.90, CARD if i % 2 == 0 else LIGHT, BORDER, radius=True)
    chip(s, 0.78, y + 0.14, 1.86, 0.28, label, BLUE, WHITE, 9.0)
    text(s, 2.82, y + 0.13, 9.62, 0.66, body, 9.6, DARK, spacing=1.06,
         tag=f"P23-b-{i}")
text(s, 0.62, 6.86, 12.05, 0.26,
     f"24 sources searched {D.SEARCH_DATE}; full names, version dates and URLs are in the "
     "speaker notes of every baseline and blueprint page, and in the companion handout.",
     9.0, GREY, tag="P23-note")
SLIDE_META.append((23, "Evidence grades and the limits of this guidance", "1:15", "P23", ""))
notes(s, *script_of("P23"), "",
      "SOURCE REGISTER (24)\n" + "\n".join(
          f"{q['id']} [{q['grade']}] {q['name']} | {q['ver']}\n    {q['url']}"
          for q in D.SOURCES))

# ---------------------------------------------------------------------------
# P24 Closing
# ---------------------------------------------------------------------------
s = new_slide("P24 | close", "One line to take into the lab", "0:45", dark=True)
text(s, 0.80, 1.90, 11.7, 0.86,
     "We read a proposal, not a product.", 29, WHITE, True, tag="P24-main")
rect(s, 0.80, 3.00, 0.10, 1.66, ORANGE)
for i, line in enumerate(D.CLOSING_LINES[1:]):
    text(s, 1.06, 3.06 + i * 0.52, 11.20, 0.42, line, 14, PALE, spacing=1.06,
         tag=f"P24-line-{i}")
text(s, 0.80, 6.42, 11.70, 0.30,
     "ISA104 | formative verbal feedback | no mark, no written record | Week 13 is the assessed Q&A",
     10, MID, tag="P24-foot")
SLIDE_META.append((24, "One line to take into the lab", "0:45", "P24", ""))
notes(s, *script_of("P24"))

# ---------------------------------------------------------------------------
prs.save(str(OUT))
import json
(HERE / "_dg_meta.json").write_text(
    json.dumps([{"p": a, "title": b, "dur": c, "key": d, "extra": e}
                for a, b, c, d, e in SLIDE_META],
               ensure_ascii=False, indent=1), encoding="utf-8")
(HERE / "_dg_overflows.json").write_text(
    json.dumps(OVERFLOWS, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"saved: {OUT.name}  |  slides={len(prs.slides.__iter__.__self__._sldIdLst)}")
print(f"text boxes with possible overflow: {len(OVERFLOWS)}")
for row in OVERFLOWS[:20]:
    print("  ", row)
