# -*- coding: utf-8 -*-
"""Export a compact, readable inventory of all 207 ISA104 projects.

Reads _topics.json (produced by export_topics.py) and writes:
  _all_projects_compact.txt  - one line per group: G | lab | title | description lead
  _all_projects.json         - structured records for later classification
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
data = json.loads((HERE / "_topics.json").read_text(encoding="utf-8"))

records = []
for lab_name, rows in data.items():
    if not lab_name.startswith("Lab ") or lab_name == "Lab anomalies":
        continue
    lab = int(lab_name.split()[1])
    for r in rows:
        if len(r) < 6:
            r = list(r) + [""] * (6 - len(r))
        g = str(r[0]).strip()
        if not re.fullmatch(r"\d+", g):
            continue
        title = (r[4] or "").strip()
        desc = (r[5] or "").strip()
        rec = {
            "g": int(g),
            "lab": lab,
            "members": str(r[1] or "").strip(),
            "names": (r[2] or "").strip(),
            "direction": (r[3] or "").strip(),
            "title": re.sub(r"\s+", " ", title),
            "desc": desc,
            "desc_len": len(desc),
        }
        records.append(rec)

records.sort(key=lambda x: x["g"])
assert len(records) == 207, len(records)
assert [r["g"] for r in records] == list(range(1, 208))

(HERE / "_all_projects.json").write_text(
    json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8"
)

lines = []
for r in records:
    title = r["title"] or "(TITLE BLANK)"
    if len(title) > 105:
        title = title[:105] + "…"
    lead = re.sub(r"\s+", " ", r["desc"])[:230]
    if len(r["desc"]) > 230:
        lead += "…"
    lines.append(
        f"G{r['g']:03d} L{r['lab']:02d} n={r['members'] or '?'} len={r['desc_len']:4d} | {title} | {lead}"
    )
(HERE / "_all_projects_compact.txt").write_text("\n".join(lines), encoding="utf-8")

print("groups:", len(records))
print("blank desc:", sum(1 for r in records if not r["desc"]))
print("blank title:", sum(1 for r in records if not r["title"]))
print("desc length: min", min(r["desc_len"] for r in records),
      "median", sorted(r["desc_len"] for r in records)[103],
      "max", max(r["desc_len"] for r in records))
from collections import Counter
print("per lab:", dict(sorted(Counter(r["lab"] for r in records).items())))
