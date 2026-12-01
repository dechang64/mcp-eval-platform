# -*- coding: utf-8 -*-
"""Dump source material for the 10 representative projects (+6 watch-list)."""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
PPT = HERE / "PPT"
records = {r["g"]: r for r in json.loads((HERE / "_all_projects.json").read_text(encoding="utf-8"))}
cls = json.loads((HERE / "_classification.json").read_text(encoding="utf-8"))
g2c = {int(k): v for k, v in cls["group_to_class"].items()}

LAB_START = {1: 1, 2: 19, 3: 36, 4: 55, 5: 73, 6: 92, 7: 106,
             8: 121, 9: 137, 10: 152, 11: 171, 12: 189}
REPS = [32, 17, 83, 114, 147, 153, 126, 205, 98, 37]
WATCH = [90, 109, 86, 6, 150, 207]

def slide_text(g):
    from pptx import Presentation
    lab = records[g]["lab"]
    idx = 1 + (g - LAB_START[lab])
    path = PPT / f"ISA104_Lab{lab:02d}_项目反馈.pptx"
    prs = Presentation(str(path))
    s = prs.slides[idx]
    texts = []
    for sh in s.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if t:
                texts.append(t)
    notes = ""
    if s.has_notes_slide:
        notes = s.notes_slide.notes_text_frame.text.strip()
    return texts, notes

out = []
for g in REPS + WATCH:
    r = records[g]
    out.append("=" * 100)
    out.append(f"G{g:03d}  Lab {r['lab']}  {g2c.get(g)}  tags={','.join(cls['group_to_tags'][str(g)])}")
    out.append(f"TITLE: {r['title'] or '(blank)'}")
    out.append(f"DESC ({r['desc_len']} chars):")
    out.append(r["desc"] or "(BLANK)")
    try:
        texts, notes = slide_text(g)
        out.append("--- PPT slide text ---")
        out.extend("   " + t.replace("\n", " / ") for t in texts)
        out.append("--- PPT notes (first 1400) ---")
        out.append(notes[:1400])
    except Exception as e:
        out.append(f"--- PPT read failed: {e}")
    out.append("")

(HERE / "_reps_dump.txt").write_text("\n".join(out), encoding="utf-8")
print("written:", len(out), "lines,", sum(len(x) for x in out), "chars")

# also extract bespoke cards from the 5 detailed markdown files
cards = []
for fn in ["Lab01_详细反馈材料.md", "Lab05_详细反馈材料.md", "Lab07_详细反馈材料.md",
           "Lab08_详细反馈材料.md", "Lab12_详细反馈材料.md"]:
    txt = (HERE / fn).read_text(encoding="utf-8")
    for g in REPS:
        m = re.search(rf"^### G{g} .*?(?=^### G\d+ |\Z)", txt, re.M | re.S)
        if m:
            cards.append(f"===== {fn} :: G{g} =====\n{m.group(0).strip()}\n")
(HERE / "_reps_bespoke.txt").write_text("\n".join(cards), encoding="utf-8")
print("bespoke cards found:", len(cards))
