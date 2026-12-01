# -*- coding: utf-8 -*-
"""Dump verbatim Lab 7 rows for card writing."""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
data = json.loads((HERE / "_topics.json").read_text(encoding="utf-8"))
rows = data["Lab 7"]
out = [f"BANNER: {rows[0][0]}", f"BANNER2: {rows[1][0]}", ""]
for r in rows[4:]:
    r = r + [""] * (6 - len(r))
    out.append("=" * 90)
    out.append(f"G{r[0]}  members={r[1]}  direction={r[3]}")
    out.append(f"TITLE: {r[4]!r}")
    out.append(f"MEMBERS: {r[2].replace(chr(10), ' | ')}")
    out.append(f"DESCRIPTION ({len(r[5])} chars):")
    out.append(r[5] if r[5].strip() else "(EMPTY)")
    out.append("")
dst = HERE / "_lab7_dump.txt"
dst.write_text("\n".join(out), encoding="utf-8")
print("written", dst, dst.stat().st_size, "bytes")
