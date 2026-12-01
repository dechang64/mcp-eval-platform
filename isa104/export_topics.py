# -*- coding: utf-8 -*-
"""Export every visible sheet of the ISA104 topic workbook to JSON, verbatim."""
import json
import pathlib
import openpyxl

SRC = r"C:\Users\decha\OneDrive\桌面\ISA104 Project\ISA104_Group_Project_Topics_by_Lab.xlsx"
DST = pathlib.Path(__file__).with_name("_topics.json")

wb = openpyxl.load_workbook(SRC, data_only=True)
out = {}
for ws in wb.worksheets:
    rows = []
    for r in ws.iter_rows(values_only=True):
        rows.append(["" if v is None else str(v) for v in r])
    out[ws.title] = rows
DST.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("sheets:", len(out))
for name, rows in out.items():
    print(f"  {name}: {len(rows)} rows x {max((len(r) for r in rows), default=0)} cols")
print("json bytes:", DST.stat().st_size)
