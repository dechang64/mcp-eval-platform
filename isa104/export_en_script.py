# -*- coding: utf-8 -*-
"""Export a printable English speaker-script handout (md) from the deck
manifest. Convert to docx with md2docx.py (Python310)."""
from __future__ import annotations

import json
import pathlib
import re

import bp_en_data as D

HERE = pathlib.Path(__file__).parent
OUT = HERE / "ISA104_10_Representative_Projects_EN_Speaker_Script.md"
M = json.loads((HERE / "_en_deck_manifest.json").read_text(encoding="utf-8"))


def to_sec(v):
    a, b = v.split(":")
    return int(a) * 60 + int(b)


total = sum(to_sec(m["duration"]) for m in M)

out = []
out += [
    "# ISA104 | Ten Representative AI Agent Projects",
    "# English Presenter Edition - Speaker Script",
    "",
    f"2026-27 S1 | Formative verbal feedback only | No mark | No written record | "
    f"Research cross-checked {D.SEARCH_DATE}",
    "",
    f"**Deck:** `ISA104_10_Representative_Projects_Best_Practice_EN_Presenter.pptx` "
    f"({len(M)} slides). **Full run:** {total//60} min {total%60} s. "
    f"**Short run:** {D.SHORT_RUN}.",
    "",
    "Every script below is also embedded verbatim in the speaker notes of the "
    "corresponding slide. The text under SAY is written to be read aloud.",
    "",
    "## How to use this handout",
    "",
    "| Route | Time | Slides | When |",
    "|---|---|---|---|",
    f"| Full | {D.FULL_RUN} | All {len(M)} | Course-team walkthrough, induction, or a recorded briefing |",
    f"| Short | {D.SHORT_RUN} | P03, P05, P12/14/16/18/20/22/24/26/28/30, P36 | Pre-lab staff briefing |",
    "",
    "On the short route, present only the B page of each project: four sourced "
    "practices, one action, one verbatim question. The A page (what they built "
    "and where it breaks) is there for follow-up discussion.",
    "",
    "**Uniform opening for every group:** " + D.OPENING,
    "",
    "## Timing at a glance",
    "",
    "| Page | Slide | Time |",
    "|---|---|---|",
]
for m in M:
    out.append(f"| P{m['page']:02d} | {m['title'].replace('|', '-')} | {m['duration']} |")
out += [f"| **Total** | {len(M)} slides | **{total//60} min {total%60} s** |", ""]

out += ["## Per-slide speaker scripts", ""]
for m in M:
    out += [
        f"### P{m['page']:02d} | {m['title']} | ~{m['duration']}",
        "",
        "**SAY**",
        "",
        m["say"],
        "",
    ]
    if m["transition"]:
        out += ["**TRANSITION**", "", m["transition"], ""]
    if m["shortcut"]:
        out += ["**IF SHORT ON TIME**", "", m["shortcut"], ""]
    if m["questions"]:
        out += ["**VERBATIM QUESTIONS (identical to the per-lab decks)**", ""]
        for i, q in enumerate(m["questions"], 1):
            out.append(f"- Q{i}: {q}")
        out.append("")
    if m["teaching"]:
        out += ["**TEACHING NOTE**", "", m["teaching"], ""]
    if m["sources"]:
        codes = re.findall(r"S\d\d", m["sources"])
        out += ["**SOURCES ON THIS SLIDE**", ""]
        for c in dict.fromkeys(codes):
            s = next((q for q in D.SOURCES if q["id"] == c), None)
            if s:
                out.append(f"- {c} [{s['grade']}] {s['name']} | {s['ver']} | {s['url']}")
        out.append("")

out += [
    "## Appendix A | Ten verbatim verification questions",
    "",
    "| Group | Lab | Category | Ask this (verbatim) |",
    "|---|---|---|---|",
]
for r in D.REPS:
    out.append(f"| G{r['g']} | {r['lab']} | {D.CLASS_EN[r['cls'].split(' ')[0]]} | "
               f"{r['verify'].replace('|', '-')} |")
out += ["", "## Appendix B | Complete source list (24)", "",
        "| ID | Grade | Source | Version / date | URL |",
        "|---|---|---|---|---|"]
for s in D.SOURCES:
    out.append(f"| {s['id']} | {s['grade']} | {s['name'].replace('|', '-')} | "
               f"{s['ver'].replace('|', '-')} | {s['url']} |")
out += ["", "## Appendix C | Boundaries and open items", "",
        "| Item | What it means for delivery |", "|---|---|"]
for head, body, code in D.BOUNDARY:
    out.append(f"| {head} | {body.replace('|', '-')} |")
out += [
    "",
    "## Appendix D | Rebuild path",
    "",
    "`bp_en_data.py` (single source of truth) > "
    "`build_bp_presenter_en.py` > `verify_bp_presenter_en.py` > "
    "`export_en_script.py` > `md2docx.py`.",
    "",
    "Use the Python310 interpreter for pptx and docx generation. "
    "The Chinese analytical deck and the 12 per-lab decks are unchanged; "
    "this English presenter edition is a separate deliverable.",
    "",
]

OUT.write_text("\n".join(out), encoding="utf-8")
print(f"saved: {OUT}")
print(f"slides scripted: {len(M)} | total {total//60} min {total%60} s | chars {len(chr(10).join(out))}")
