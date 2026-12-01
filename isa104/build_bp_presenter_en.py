# -*- coding: utf-8 -*-
"""Build the ALL-ENGLISH PRESENTER deck (36 slides) with verbatim speaker
scripts in the notes.

Run with Python310 (has python-pptx):
  "C:/Program Files/Python310/python" build_bp_presenter_en.py

Data: bp_en_data.py   Verify: verify_bp_presenter_en.py
Handout: export_en_script.py
"""
from __future__ import annotations

import pathlib
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import bp_en_data as D

HERE = pathlib.Path(__file__).parent
OUT = HERE / "ISA104_10_Representative_Projects_Best_Practice_EN_Presenter.pptx"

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
TOTAL = 36

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]
PAGE = [0]

# Registry used by the script exporter so the handout and the deck stay in sync.
SLIDE_META = []   # (page_no, title, duration, script_key, extra)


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
         align=PP_ALIGN.LEFT, italic=False, spacing=1.06,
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
        r.font.name = EN
        r.font.color.rgb = color
    return box


def notes(slide, body):
    slide.notes_slide.notes_text_frame.text = body


def chip(slide, x, y, w, h, label, fill, fg, size=9):
    rect(slide, x, y, w, h, fill, radius=True)
    text(slide, x, y + 0.015, w, h - 0.02, label, size, fg, True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)


def bullets(slide, x, y, w, items, size=10, gap=0.68, dot=BLUE):
    for i, item in enumerate(items):
        yy = y + gap * i
        rect(slide, x, yy + 0.075, 0.055, 0.055, dot)
        text(slide, x + 0.16, yy, w - 0.16, gap - 0.03, item, size, DARK,
             spacing=1.08)


def grade_of(codes):
    ids = re.findall(r"S\d\d", codes)
    grades = {next(s["grade"] for s in D.SOURCES if s["id"] == i) for i in ids}
    return "+".join(sorted(grades)) if grades else "-"


def src_note(slide, codes, x, y, w=1.6):
    text(slide, x, y, w, 0.34, codes, 8.2, BLUE,
         align=PP_ALIGN.RIGHT, spacing=1.02)


def short_ver(v, limit=46):
    return v if len(v) <= limit else v[:limit - 1].rstrip() + "..."


def source_block(codes):
    ids = re.findall(r"S\d\d", codes)
    out = []
    for i in ids:
        s = next((q for q in D.SOURCES if q["id"] == i), None)
        if s:
            out.append(f"{i} [{s['grade']}] {s['name']} | {s['ver']}\n    {s['url']}")
    return "\n".join(out)


def script_note(page, title, duration, say, transition="", shortcut="",
                questions=None, teaching="", sources=""):
    parts = [f"SPEAKER SCRIPT | P{page:02d} / {TOTAL} | ~{duration}",
             f"SLIDE: {title}", "", "SAY:", say]
    if transition:
        parts += ["", "TRANSITION:", transition]
    if shortcut:
        parts += ["", "IF SHORT ON TIME:", shortcut]
    if questions:
        parts += ["", "VERBATIM QUESTIONS (also printed in the per-lab decks):",
                  f"  Q1 {questions[0]}", f"  Q2 {questions[1]}",
                  f"  Q3 {questions[2]}"]
    if teaching:
        parts += ["", "TEACHING NOTE:", teaching]
    if sources:
        parts += ["", "SOURCES ON THIS SLIDE:", source_block(sources)]
    return "\n".join(parts)


def new_slide(kicker=None, title=None, subtitle=None, dark=False,
              duration="1:00", key=None):
    s = prs.slides.add_slide(BLANK)
    PAGE[0] += 1
    if dark:
        rect(s, 0, 0, W, H, NAVY)
        return s
    rect(s, 0, 0, W, H, WHITE)
    rect(s, 0, 0, W, 0.10, NAVY)
    if kicker:
        text(s, 0.55, 0.22, 10.5, 0.22, kicker.upper(), 9, BLUE, True)
    if title:
        text(s, 0.55, 0.45, 11.9, 0.46, title, 21, NAVY, True)
    if subtitle:
        text(s, 0.55, 0.92, 11.9, 0.24, subtitle, 10, GREY)
    text(s, 11.70, 0.32, 1.08, 0.22, f"P{PAGE[0]:02d} / {TOTAL}", 9, GREY,
         align=PP_ALIGN.RIGHT)
    rect(s, 0.55, 1.16 if subtitle else 1.08, 12.23, 0.014, BORDER)
    rect(s, 0.55, 7.02, 12.23, 0.012, BORDER)
    text(s, 0.55, 7.10, 10.0, 0.22,
         "ISA104 | Formative verbal feedback | No mark | No written record | "
         f"Research checked {D.SEARCH_DATE}", 8.5, GREY)
    text(s, 10.30, 7.10, 2.48, 0.22, f"~{duration} | Script in notes", 8.5, BLUE,
         align=PP_ALIGN.RIGHT)
    return s


def add_script(page, title, duration, say, transition="", shortcut="",
               questions=None, teaching="", sources="", key=""):
    SLIDE_META.append((page, title, duration, key, say, transition, shortcut,
                       questions or [], teaching, sources))
    return script_note(page, title, duration, say, transition, shortcut,
                       questions, teaching, sources)


# ==========================================================================
# P01 - cover
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["cover"]
s = new_slide(dark=True, duration=dur, key="cover")
rect(s, 0.55, 0.72, 0.09, 0.52, ORANGE)
text(s, 0.80, 0.72, 11.3, 0.28, "ISA104 | 2026-27 S1 | AI AGENT GROUP PROJECT",
     11, PALE, True)
text(s, 0.80, 1.22, 11.8, 1.50,
     "Ten Representative AI Agent Projects\nBest Practice from the Literature",
     32, WHITE, True, spacing=1.12)
text(s, 0.80, 2.92, 11.5, 0.60,
     "From 207 groups to ten categories: standards, regulation and research mapped to one action per group",
     14.5, PALE)
rect(s, 0.80, 3.66, 11.7, 0.012, MID)
for i, (num, cap) in enumerate([("207", "groups classified"),
                                ("10", "representative cases"),
                                ("24", "checkable sources"),
                                ("2", "delivery routes")]):
    x = 0.80 + i * 2.98
    rect(s, x, 3.96, 2.70, 1.10, RGBColor(0x1B, 0x3E, 0x66), radius=True)
    text(s, x + 0.18, 4.06, 2.34, 0.48, num, 26, WHITE, True)
    text(s, x + 0.18, 4.60, 2.34, 0.26, cap, 10.5, PALE)
rect(s, 0.80, 5.42, 11.7, 0.86, ORANGE_BG, radius=True)
text(s, 1.02, 5.56, 11.2, 0.56,
     "ENGLISH PRESENTER EDITION | Full run 45 min / Short run 20 min\n"
     "Every slide has a verbatim speaker script in the notes and in the companion handout.",
     11, ORANGE, spacing=1.18)
text(s, 0.80, 6.62, 11.7, 0.30,
     f"Web research cross-checked against official sources: {D.SEARCH_DATE} | "
     "Companion: 12 per-lab decks, detailed feedback cards, main preparation pack",
     10, MID)
notes(s, add_script(1, "Cover", dur, say, trans, short, key="cover"))

# ==========================================================================
# P02 - roadmap / how to present
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["roadmap"]
s = new_slide("00 | how to present", "Two routes through this deck",
              "Pick a route before you start; the short route is designed for a pre-lab staff briefing",
              duration=dur, key="roadmap")
heads = ["Section", "Slides", "Time", "What you do"]
widths = [2.30, 1.45, 1.25, 7.23]
xs = [0.55]
for w in widths[:-1]:
    xs.append(xs[-1] + w)
rect(s, 0.55, 1.34, 12.23, 0.40, NAVY, radius=True)
for x, w, h in zip(xs, widths, heads):
    text(s, x + 0.10, 1.42, w - 0.14, 0.24, h, 10, WHITE, True)
for i, (sec, pages, mins, what) in enumerate(D.ROADMAP):
    y = 1.78 + i * 0.63
    if i % 2 == 0:
        rect(s, 0.55, y, 12.23, 0.62, LIGHT)
    text(s, xs[0] + 0.10, y + 0.18, widths[0] - 0.14, 0.26, sec, 11, NAVY, True)
    text(s, xs[1] + 0.10, y + 0.18, widths[1] - 0.14, 0.26, pages, 10.5, DARK)
    text(s, xs[2] + 0.10, y + 0.18, widths[2] - 0.14, 0.26, mins, 10.5, GREEN, True)
    text(s, xs[3] + 0.10, y + 0.18, widths[3] - 0.14, 0.26, what, 10.5, DARK)
rect(s, 0.55, 5.08, 5.97, 1.66, GREEN_BG, BORDER, radius=True)
text(s, 0.76, 5.22, 5.55, 0.28, "SHORT ROUTE | 20 min", 12, GREEN, True)
text(s, 0.76, 5.56, 5.55, 1.06,
     "Five findings > landscape > only the second page of each project "
     "(one action + one question) > closing line. Use this before a lab session.",
     10.5, DARK, spacing=1.14)
rect(s, 6.72, 5.08, 6.06, 1.66, CARD, BORDER, radius=True)
text(s, 6.93, 5.22, 5.62, 0.28, "READING A PROJECT PAIR", 12, BLUE, True)
text(s, 6.93, 5.56, 5.62, 1.06,
     "Page A: what they built and where it breaks. "
     "Page B: four sourced practices, one action, one verbatim question. "
     "The script in the notes is written to be read aloud.",
     10.5, DARK, spacing=1.14)
notes(s, add_script(2, "Two routes through this deck", dur, say, trans, short,
                    key="roadmap"))

# ==========================================================================
# P03 - five findings
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["conclusions"]
s = new_slide("01 | executive summary", "Five cross-cutting findings",
              "These five recur across all ten cases and across the wider 207-group cohort",
              duration=dur, key="conclusions")
for i, (num, head, body, code) in enumerate(D.CONCLUSIONS):
    y = 1.32 + i * 1.10
    rect(s, 0.55, y, 12.23, 0.98, CARD, BORDER, radius=True)
    rect(s, 0.55, y, 0.72, 0.98, NAVY, radius=True)
    text(s, 0.55, y + 0.30, 0.72, 0.34, num, 15, WHITE, True,
         align=PP_ALIGN.CENTER)
    text(s, 1.45, y + 0.10, 9.9, 0.28, head, 13, NAVY, True)
    text(s, 1.45, y + 0.40, 10.20, 0.52, body, 9.8, DARK, spacing=1.10)
    src_note(s, " ".join(re.findall(r"S\d\d", code)), 11.60, y + 0.12, 1.08)
notes(s, add_script(3, "Five cross-cutting findings", dur, say, trans, short,
                    sources=" ".join(c[3] for c in D.CONCLUSIONS),
                    key="conclusions"))

# ==========================================================================
# P04 - method
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["method"]
s = new_slide("02 | method", "How the research was assembled",
              "One application domain per category, official sources for every date, one lab-ready action per group",
              duration=dur, key="method")
for i, (head, colname, items) in enumerate(D.METHOD_COLS):
    col = {"BLUE": BLUE, "GREEN": GREEN, "ORANGE": ORANGE}[colname]
    x = 0.55 + i * 4.14
    rect(s, x, 1.32, 3.95, 4.72, CARD, BORDER, radius=True)
    rect(s, x, 1.32, 3.95, 0.44, col, radius=True)
    text(s, x + 0.18, 1.40, 3.60, 0.26, head, 12, WHITE, True)
    yy = 1.92
    for it in items:
        rect(s, x + 0.18, yy + 0.07, 0.05, 0.05, col)
        text(s, x + 0.34, yy, 3.42, 0.96, it, 9.8, DARK, spacing=1.10)
        yy += 1.06
rect(s, 0.55, 6.20, 12.23, 0.62, LIGHT, radius=True)
text(s, 0.76, 6.34, 11.80, 0.34,
     "Chain: 207 groups classified > one case per category > four sourced practices "
     "> one same-day action + one verbatim question already printed in the per-lab decks",
     10.2, NAVY, True)
notes(s, add_script(4, "How the research was assembled", dur, say, trans,
                    short, key="method"))

# ==========================================================================
# P05 - landscape matrix
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["matrix"]
s = new_slide("03 | landscape", "Ten cases, one missing piece each",
              "Full four-practice comparisons follow on the second page of each project",
              duration=dur, key="matrix")
heads = ["Group / Lab", "Project", "Category", "One thing to add today", "Evidence"]
widths = [1.02, 3.10, 1.72, 5.05, 1.34]
xs = [0.55]
for w in widths[:-1]:
    xs.append(xs[-1] + w)
rect(s, 0.55, 1.34, 12.23, 0.40, NAVY, radius=True)
for x, w, h in zip(xs, widths, heads):
    text(s, x + 0.10, 1.42, w - 0.14, 0.24, h, 10, WHITE, True)
for i, r in enumerate(D.REPS):
    y = 1.78 + i * 0.505
    if i % 2 == 0:
        rect(s, 0.55, y, 12.23, 0.50, LIGHT)
    text(s, xs[0] + 0.10, y + 0.13, widths[0] - 0.14, 0.26,
         f"G{r['g']} / L{r['lab']}", 10, NAVY, True)
    title = r["title"].replace("(title cell blank) ", "")
    text(s, xs[1] + 0.10, y + 0.13, widths[1] - 0.14, 0.26, title[:36], 9.4, DARK)
    text(s, xs[2] + 0.10, y + 0.13, widths[2] - 0.14, 0.26,
         D.CLASS_EN[r["cls"].split(" ")[0]], 9.4, BLUE)
    text(s, xs[3] + 0.10, y + 0.13, widths[3] - 0.14, 0.26,
         D.MATRIX_ACTION[r["g"]], 9.4, DARK)
    code = D.MATRIX_CODES[i]
    text(s, xs[4] + 0.10, y + 0.13, widths[4] - 0.14, 0.26,
         grade_of(code) + " | " + code.split()[0], 9, GREY)
notes(s, add_script(5, "Ten cases, one missing piece each", dur, say, trans,
                    short, sources=" ".join(D.MATRIX_CODES), key="matrix"))

# ==========================================================================
# P06-P09 - cross-cutting baselines
# ==========================================================================
for ci, block in enumerate(D.CROSS):
    dur, say, trans, short = D.SCRIPTS["cross"][ci]
    s = new_slide("04 | cross-cutting baselines", block["title"],
                  block["sub"] + " | six reusable checks for all ten categories",
                  duration=dur, key=f"cross_{ci + 1}")
    for i, (head, body, code) in enumerate(block["items"]):
        col, row = i % 2, i // 2
        x = 0.55 + col * 6.17
        y = 1.32 + row * 1.80
        rect(s, x, y, 5.97, 1.64, CARD, BORDER, radius=True)
        chip(s, x + 0.16, y + 0.14, 0.34, 0.28, str(i + 1), BLUE, WHITE, 10)
        text(s, x + 0.62, y + 0.14, 4.20, 0.28, head, 11.5, NAVY, True)
        src_note(s, " ".join(re.findall(r"S\d\d", code)), x + 4.60, y + 0.17, 1.22)
        text(s, x + 0.20, y + 0.52, 5.58, 1.00, body, 9.7, DARK, spacing=1.10)
    notes(s, add_script(6 + ci, block["title"], dur, say, trans, short,
                        sources=" ".join(i[2] for i in block["items"]),
                        key=f"cross_{ci + 1}"))

# ==========================================================================
# P10 - timeline
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["timeline"]
s = new_slide("05 | standards and regulation", "Standards and regulation timeline",
              "An index of design baselines - applicability limits are on the caveats slide (P33)",
              duration=dur, key="timeline")
for i, (date, name, desc, code) in enumerate(D.TIMELINE):
    col, row = i % 2, i // 2
    x = 0.55 + col * 6.17
    y = 1.32 + row * 1.10
    rect(s, x, y, 5.97, 0.98, CARD, BORDER, radius=True)
    rect(s, x, y, 1.16, 0.98, NAVY, radius=True)
    text(s, x, y + 0.34, 1.16, 0.28, date, 11, WHITE, True,
         align=PP_ALIGN.CENTER)
    text(s, x + 1.32, y + 0.10, 4.00, 0.28, name, 10.5, NAVY, True)
    text(s, x + 1.32, y + 0.40, 4.42, 0.50, desc, 9.4, DARK, spacing=1.08)
    src_note(s, code, x + 5.30, y + 0.12, 0.52)
notes(s, add_script(10, "Standards and regulation timeline", dur, say, trans,
                    short, sources=" ".join(t[3] for t in D.TIMELINE),
                    key="timeline"))

# ==========================================================================
# P11-P30 - ten projects, two slides each
# ==========================================================================
for idx, r in enumerate(D.REPS):
    # ---------- Page A: snapshot ----------
    dA, sayA, transA = r["script_a"]
    sA = new_slide(f"06 | case {idx + 1:02d}/10 (A) | {r['cls']}",
                   f"G{r['g']} | {r['title']}",
                   f"Lab {r['lab']} | {r['tags']} | Evidence {r['level']} | PAGE A - WHAT THEY BUILT",
                   duration=dA, key=f"rep_{r['g']}_a")
    rect(sA, 0.55, 1.32, 5.97, 4.60, CARD, BORDER, radius=True)
    rect(sA, 0.55, 1.32, 5.97, 0.44, BLUE, radius=True)
    text(sA, 0.76, 1.40, 5.55, 0.26, "WHAT THEY BUILT", 11.5, WHITE, True)
    bullets(sA, 0.76, 1.94, 5.55, r["now"], size=10.2, gap=1.12, dot=BLUE)
    rect(sA, 6.72, 1.32, 6.06, 4.60, CARD, BORDER, radius=True)
    rect(sA, 6.72, 1.32, 6.06, 0.44, ORANGE, radius=True)
    text(sA, 6.93, 1.40, 5.64, 0.26, "WHERE IT BREAKS", 11.5, WHITE, True)
    bullets(sA, 6.93, 1.94, 5.64, r["gap"], size=10.2, gap=1.12, dot=ORANGE)
    rect(sA, 0.55, 6.06, 12.23, 0.80, LIGHT, radius=True)
    text(sA, 0.76, 6.17, 1.75, 0.26, "WHY THIS CASE", 10, NAVY, True)
    text(sA, 2.52, 6.17, 10.05, 0.56, r["why"], 10.5, DARK, spacing=1.12)
    notes(sA, add_script(10 + idx * 2 + 1,
                         f"G{r['g']} | {r['title']} (A - what they built)",
                         dA, sayA, transA,
                         questions=[r["q1"], r["q2"], r["q3"]],
                         teaching=r["note"],
                         key=f"rep_{r['g']}_a"))

    # ---------- Page B: best practices + action + question ----------
    dB, sayB, transB = r["script_b"]
    sB = new_slide(f"06 | case {idx + 1:02d}/10 (B) | {r['cls']}",
                   f"G{r['g']} | Four sourced practices, one action, one question",
                   f"Lab {r['lab']} | {r['tags']} | Evidence {r['level']} | PAGE B - WHAT TO DO",
                   duration=dB, key=f"rep_{r['g']}_b")
    for i, (head, body, code) in enumerate(r["bps"]):
        col, row = i % 2, i // 2
        x = 0.55 + col * 6.17
        y = 1.32 + row * 2.08
        rect(sB, x, y, 5.97, 1.92, CARD if i % 2 == 0 else LIGHT, BORDER,
             radius=True)
        chip(sB, x + 0.16, y + 0.14, 0.34, 0.28, str(i + 1), NAVY, WHITE, 9.5)
        text(sB, x + 0.62, y + 0.13, 4.00, 0.28, head, 11.3, NAVY, True)
        src_note(sB, " ".join(re.findall(r"S\d\d", code)), x + 4.55, y + 0.15, 1.26)
        text(sB, x + 0.20, y + 0.52, 5.58, 1.26, body, 9.6, DARK, spacing=1.08)
    rect(sB, 0.55, 5.56, 12.23, 0.44, ORANGE_BG, radius=True)
    text(sB, 0.74, 5.65, 11.85, 0.28,
         "ONE THING TO DO TODAY  |  " + r["action"], 10, ORANGE, True)
    rect(sB, 0.55, 6.10, 12.23, 0.60, LIGHT, radius=True)
    text(sB, 0.74, 6.22, 11.85, 0.40,
         "ASK THIS (verbatim)  |  \"" + r["verify"] + "\"", 10, NAVY, True)
    notes(sB, add_script(10 + idx * 2 + 2,
                        f"G{r['g']} | {r['title']} (B - best practice)",
                        dB, sayB, transB,
                        questions=[r["q1"], r["q2"], r["q3"]],
                        teaching=r["note"],
                        sources=" ".join(b[2] for b in r["bps"]),
                        key=f"rep_{r['g']}_b"))

# ==========================================================================
# P31 - field checklist
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["field"]
s = new_slide("07 | in the lab", "Eight habits for the room",
              "Ten minutes includes the handover: nine for questions, one to move | one suggestion per group",
              duration=dur, key="field")
for i, (num, head, body, code) in enumerate(D.FIELD):
    col, row = i % 2, i // 2
    x = 0.55 + col * 6.17
    y = 1.32 + row * 1.36
    rect(s, x, y, 5.97, 1.22, CARD, BORDER, radius=True)
    chip(s, x + 0.16, y + 0.14, 0.42, 0.28, num, GREEN, WHITE, 9)
    text(s, x + 0.70, y + 0.12, 4.10, 0.28, head, 11, NAVY, True)
    if code.startswith("S"):
        src_note(s, " ".join(re.findall(r"S\d\d", code)), x + 4.34, y + 0.14, 1.48)
    else:
        text(s, x + 4.34, y + 0.14, 1.48, 0.28, code, 8.2, GREY,
             align=PP_ALIGN.RIGHT)
    text(s, x + 0.20, y + 0.48, 5.58, 0.68, body, 9.6, DARK, spacing=1.10)
notes(s, add_script(31, "Eight habits for the room", dur, say, trans, short,
                    sources=" ".join(f[3] for f in D.FIELD), key="field"))

# ==========================================================================
# P32 - staff briefing
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["training"]
s = new_slide("08 | staff briefing", "Twenty minutes before the lab",
              "Four blocks, not twenty slides - teach the majority, the exemplars and the boundaries",
              duration=dur, key="training")
for i, (mins, head, body) in enumerate(D.TRAINING):
    y = 1.34 + i * 1.20
    rect(s, 0.55, y, 12.23, 1.06, CARD, BORDER, radius=True)
    rect(s, 0.55, y, 1.30, 1.06, NAVY, radius=True)
    text(s, 0.55, y + 0.37, 1.30, 0.30, mins, 13, WHITE, True,
         align=PP_ALIGN.CENTER)
    text(s, 2.04, y + 0.12, 3.60, 0.28, head, 12, NAVY, True)
    text(s, 2.04, y + 0.44, 10.40, 0.54, body, 9.9, DARK, spacing=1.10)
rect(s, 0.55, 6.20, 12.23, 0.62, GREEN_BG, radius=True)
text(s, 0.76, 6.32, 11.80, 0.40, "UNIFORM OPENING  |  " + D.OPENING,
     9.8, GREEN, True)
notes(s, add_script(32, "Twenty minutes before the lab", dur, say, trans,
                    short, key="training"))

# ==========================================================================
# P33 - caveats
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["boundary"]
s = new_slide("09 | caveats", "Evidence limits and open items",
              "Read this before using the deck with students - it decides what may be said out loud",
              duration=dur, key="boundary")
for i, item in enumerate(D.BOUNDARY):
    head, body, code = item
    y = 1.32 + i * 0.79
    rect(s, 0.55, y, 12.23, 0.71, CARD if i % 2 == 0 else LIGHT, BORDER,
         radius=True)
    text(s, 0.74, y + 0.13, 1.90, 0.44, head, 10, NAVY, True)
    text(s, 2.68, y + 0.10, 8.74, 0.56, body, 9.4, DARK, spacing=1.08)
    if code:
        src_note(s, " ".join(re.findall(r"S\d\d", code)), 11.44, y + 0.10, 1.24)
notes(s, add_script(33, "Evidence limits and open items", dur, say, trans,
                    short, sources=" ".join(i[2] for i in D.BOUNDARY if i[2]),
                    key="boundary"))

# ==========================================================================
# P34-P35 - references
# ==========================================================================
for page in range(2):
    dur, say, trans, short = D.SCRIPTS["references"][page]
    subset = D.SOURCES[page * 12:(page + 1) * 12]
    s = new_slide("10 | references",
                  f"Sources ({page + 1}/2) | {subset[0]['id']}-{subset[-1]['id']}",
                  "A = official standard / regulation  |  B = peer-reviewed  |  C = industry practice / working paper",
                  duration=dur, key=f"references_{page + 1}")
    rect(s, 0.55, 1.32, 12.23, 0.36, NAVY, radius=True)
    for x, w, h in [(0.65, 0.55, "ID"), (1.24, 0.42, "Grade"),
                    (1.72, 3.85, "Source"), (5.62, 3.55, "Version / date"),
                    (9.22, 3.45, "Short link")]:
        text(s, x, 1.40, w, 0.22, h, 9.5, WHITE, True)
    for i, src in enumerate(subset):
        y = 1.72 + i * 0.435
        if i % 2 == 0:
            rect(s, 0.55, y, 12.23, 0.43, LIGHT)
        text(s, 0.65, y + 0.11, 0.55, 0.22, src["id"], 9.3, NAVY, True)
        gcol = {"A": GREEN, "B": BLUE, "C": ORANGE}[src["grade"]]
        chip(s, 1.25, y + 0.09, 0.34, 0.25, src["grade"], gcol, WHITE, 8.5)
        text(s, 1.72, y + 0.11, 3.85, 0.24, src["name"][:52], 8.9, DARK, True)
        text(s, 5.62, y + 0.11, 3.55, 0.24, short_ver(src["ver"]), 8.7, GREY)
        text(s, 9.22, y + 0.11, 3.45, 0.24, src["short"][:52], 8.7, BLUE)
    full = "\n\n".join(f"{q['id']} [{q['grade']}] {q['name']}\n"
                       f"  Version: {q['ver']}\n  URL: {q['url']}\n"
                       f"  Used for: {q['note']}" for q in subset)
    notes(s, add_script(34 + page, f"Sources ({page + 1}/2)", dur, say, trans,
                       short, key=f"references_{page + 1}") +
          "\n\nFULL SOURCE RECORDS:\n" + full)

# ==========================================================================
# P36 - closing
# ==========================================================================
dur, say, trans, short = D.SCRIPTS["closing"]
s = new_slide(dark=True, duration=dur, key="closing")
rect(s, 0.80, 1.02, 0.09, 0.62, ORANGE)
text(s, 1.05, 1.04, 11.0, 0.30, "ONE LINE TO REMEMBER", 11, PALE, True)
text(s, 1.05, 1.62, 11.3, 1.10,
     "Look at the failure turn before the happy path;\nbuild the boundary as a mechanism, not a sentence.",
     26, WHITE, True, spacing=1.22)
rect(s, 1.05, 3.10, 11.2, 0.012, MID)
for i, (h, b) in enumerate(D.CLOSING_LINES):
    y = 3.38 + i * 0.78
    chip(s, 1.05, y, 1.38, 0.34, h, RGBColor(0x1B, 0x3E, 0x66), WHITE, 9.5)
    text(s, 2.62, y + 0.02, 9.55, 0.50, b, 10.5, PALE, spacing=1.10)
rect(s, 1.05, 6.02, 11.2, 0.70, RGBColor(0x1B, 0x3E, 0x66), radius=True)
text(s, 1.28, 6.14, 10.7, 0.46,
     "Companions: 12 per-lab decks (219 slides) | detailed feedback cards | main preparation pack | English script handout\n"
     "Rebuild: bp_en_data.py > build_bp_presenter_en.py > verify_bp_presenter_en.py > export_en_script.py",
     9.6, PALE, spacing=1.14)
notes(s, add_script(36, "One line to remember", dur, say, trans, short,
                    key="closing"))

# --------------------------------------------------------------------------
prs.save(str(OUT))
print(f"saved: {OUT}")
print(f"slides: {PAGE[0]}   (expect {TOTAL})")
print(f"representatives: {len(D.REPS)}   sources: {len(D.SOURCES)}")
print(f"script entries: {len(SLIDE_META)}")

# Export a plain manifest for the handout builder / verifier.
import json
(HERE / "_en_deck_manifest.json").write_text(
    json.dumps([{"page": m[0], "title": m[1], "duration": m[2], "key": m[3],
                 "say": m[4], "transition": m[5], "shortcut": m[6],
                 "questions": m[7], "teaching": m[8], "sources": m[9]}
                for m in SLIDE_META], ensure_ascii=False, indent=1),
    encoding="utf-8")
