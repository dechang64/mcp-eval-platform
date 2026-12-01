# Redaction note (public repository)

`mcp-eval-platform` is a **public** GitHub repository. Before the ISA104
teaching assets were committed, every copied file was scanned for live keys,
email addresses and student identity data. The original course exports contain
a "Member names (student ID)" column and several decks reproduce names with
7-digit student IDs. Those are personal data and were removed.

## What was replaced

Every match below was replaced with the literal `[REDACTED]`. Replacement is
one-way: the original strings are not present anywhere in this directory.

| Pattern | Example shape (illustrative, not real data) |
|---|---|
| `Given Family (1234567)` | name + ID in parentheses |
| `Given.Family 1234567` | dotted name + ID (used in Lab feedback slides) |
| `Given Family 1234567` | name + ID separated by a space |
| `中文姓名 (1234567)` / `中文姓名 1234567` | Chinese name + ID |
| standalone `2xxxxxx` / `25xxxxx` / `24xxxxx` | bare student ID in text nodes |

## Files changed

- `_topics.json`, `_all_projects.json`, `_all_projects_compact.txt`,
  `_lab7_dump.txt` — raw course exports; just over 2,100 substitutions across
  text and Office text nodes, mostly the member column.
- `ISA104_现场答疑与指导准备包.md` / `.docx` — the "Lab anomalies" note naming
  two unassigned students.
- `PPT/ISA104_Lab09_项目反馈.pptx` (10 matches),
  `ISA104_测试问题集生成_方法与实跑对照.docx`,
  `ISA104_40_Cases_EN_Presenter.pptx` and other decks were scanned; only files
  with actual matches were rewritten.
- `TestSet_Generator/build_docs.py` and `archive_v1/build_docs_v1.py` — a
  deliberately non-personal seed string was briefly caught by an over-wide
  Chinese-name pattern and was **restored** (`seed 20261201`); these files
  contain no personal data.
- A WPS lock file (`~$...docx`) was removed as a temporary artefact.

Office files were edited at the XML text-node level (`<a:t>` / `<w:t>`), so
layout, slide geometry and all other content are preserved. All 873 copied
files still parse: JSON dumps are valid JSON, Python files compile, and Office
packages remain readable ZIP/OOXML containers.

## Verification performed before the push

- final text + OOXML text-node scan: **0** remaining name/ID patterns;
- key scan: only the documented fake masking fixture `sk-abcdef…` in
  `MVP_Runnable/verify_streamlit.py` (a test fixture, not a live key);
- no email addresses belonging to real students; the only address present is
  the synthetic `student@uni.edu` in a demo LLM reply;
- no file larger than 20 MB (largest is the 12.4 MB designed CSV);
- all 64 Python files in this directory compile.

Local runtime state (`MVP_Runnable/data/kb.json`, `data/profile.json`,
`.streamlit/secrets.toml`, `__pycache__/`) is excluded by the checked-in
`.gitignore` files and was never committed. Those files can contain uploaded
documents and must stay local.

## Not changed

The unredacted originals remain in the instructor's local workspace
(`ISA104 Project/答疑准备/`). Anyone regenerating these assets locally must
re-run the same redaction before publishing. Group codes (`G001`–`G207`) and
project titles/descriptions are retained: they are not personal identifiers,
except for the G149 title which was already redacted upstream.
