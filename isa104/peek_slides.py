# -*- coding: utf-8 -*-
"""Peek at a few slides as plain text, to sanity-check the wording."""
import pathlib
from pptx import Presentation

HERE = pathlib.Path(__file__).parent
OUT = HERE / "PPT"

CASES = [
    ("ISA104_Lab01_项目反馈.pptx", [0, 1, 4]),      # cover, G1 (blank), G4 (bespoke)
    ("ISA104_Lab05_项目反馈.pptx", [14]),           # G86 not submitted
    ("ISA104_Lab02_项目反馈.pptx", [1, 17]),        # generated questions
    ("ISA104_Lab08_项目反馈.pptx", [6]),            # G126 high-risk bespoke
]
for fn, idxs in CASES:
    prs = Presentation(str(OUT / fn))
    for i in idxs:
        if i >= len(prs.slides):
            continue
        slide = prs.slides[i]
        print(f"\n===== {fn}  slide {i+1}/{len(prs.slides)} =====")
        for sh in slide.shapes:
            if sh.has_text_frame and sh.text.strip():
                t = sh.text.replace("\n", " / ")
                print("  ", t[:220])
        try:
            nt = slide.notes_slide.notes_text_frame.text
            print("   [notes]", nt[:150].replace("\n", " / "), "...")
        except Exception:
            pass
