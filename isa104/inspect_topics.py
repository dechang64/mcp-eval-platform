# -*- coding: utf-8 -*-
"""Inspect the exported topic JSON before building slides."""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).parent
data = json.loads((HERE / "_topics.json").read_text(encoding="utf-8"))

for name, rows in data.items():
    if name == "Lab anomalies":
        continue
    print(f"\n=== {name} ===")
    print("  A1:", rows[0][0][:120])
    print("  A2:", rows[1][0][:120])
    print("  header:", [c[:28] for c in rows[3]])
    body = rows[4:]
    empty_title = sum(1 for r in body if len(r) > 4 and not r[4].strip())
    empty_desc = sum(1 for r in body if len(r) > 5 and not r[5].strip())
    lens = [len(r[5]) for r in body if len(r) > 5]
    print(f"  groups={len(body)} empty_title={empty_title} empty_desc={empty_desc} "
          f"desc_len min/median/max={min(lens)}/{sorted(lens)[len(lens)//2]}/{max(lens)}")
    print("  first row:", [c[:70] for c in body[0]])
    print("  last  row:", [c[:70] for c in body[-1]])

print("\n=== Longest descriptions (top 8) ===")
allg = []
for name, rows in data.items():
    if name == "Lab anomalies":
        continue
    for r in rows[4:]:
        if len(r) > 5 and r[0].strip().isdigit():
            allg.append((len(r[5]), name, r[0], r[4][:60]))
for L, name, g, t in sorted(allg, reverse=True)[:8]:
    print(f"  {L:5d}  {name} G{g}  {t}")

print("\n=== Group number coverage ===")
nums = []
for name, rows in data.items():
    if name == "Lab anomalies":
        continue
    for r in rows[4:]:
        if r and r[0].strip().isdigit():
            nums.append(int(r[0]))
print("  total:", len(nums), "min/max:", min(nums), max(nums),
      "missing:", [n for n in range(1, 208) if n not in nums],
      "dupes:", [n for n in set(nums) if nums.count(n) > 1])
