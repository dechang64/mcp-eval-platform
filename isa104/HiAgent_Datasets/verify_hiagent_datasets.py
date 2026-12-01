# -*- coding: utf-8 -*-
"""Independent read-back gate for the HiAgent dataset package.

    py -3.10 verify_hiagent_datasets.py

Checks the built files, NOT the builder's in-memory objects. Also re-runs the
existing verified hiagent_eval regression so a new column set cannot silently
break the old integration package.
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hiagent_dataset_spec as S  # noqa: E402

PLANS = S.PLANS_DIR
BLANK = HERE / "blank"
BY_GROUP = BLANK / "by_group"
BY_LAB = BLANK / "by_lab"
SMOKE = HERE / "smoke"
DELIVER = HERE.parent
ALL = BLANK / "ALL_207_groups_BLANK_DO_NOT_RUN.csv"

PASS = 0
FAIL = []


def ck(cond, label):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(label)


def row_tuple(row):
    return tuple(row.get(k, "") for k in S.COLUMNS)


def bom_ok(path):
    return path.read_bytes()[:3] == b"\xef\xbb\xbf"


def snapshot():
    out = {}
    files = ([ALL, SMOKE / "FORMAT_SMOKE_TEST_S1_S4_DEMO_ONLY.csv",
              HERE / "hiagent_columns.json", HERE / "manifest.json",
              HERE / "IMPORT_GUIDE_EN.md",
              DELIVER / "ISA104_HiAgent_测试数据集导入说明.docx"]
             + sorted(BY_GROUP.glob("G*.csv"))
             + sorted(BY_LAB.glob("Lab*.csv")))
    for p in files:
        out[p.as_posix()] = S.sha256_file(p)
    return out


def main():
    # ------------------------------------------------------------ column rules
    ck(all(S.COLUMN_RULE.fullmatch(c) for c in S.COLUMNS),
       "column name violates HiAgent custom-column rule")
    ck(S.PRESET_COLUMNS == ["input", "reference_output"], "preset columns changed")
    ck(S.N_CUSTOM == 14 and len(S.COLUMNS) == 16, "column count drifted")

    cols = json.loads((HERE / "hiagent_columns.json").read_text(encoding="utf-8"))
    ck([c["name"] for c in cols["preset_columns"]] == S.PRESET_COLUMNS,
       "columns.json preset mismatch")
    ck([c["name"] for c in cols["custom_columns"]] == S.CUSTOM_COLUMNS,
       "columns.json custom mismatch")
    ck(all(c["type"] == "STRING" for c in
           cols["preset_columns"] + cols["custom_columns"]),
       "columns.json has a non-STRING type")
    ck(cols["import"]["submit_new_version"] is True
       and cols["import"]["encoding"] == "UTF-8 with BOM",
       "columns.json import contract drifted")

    # ------------------------------------------------------------ blank files
    ck(bom_ok(ALL), "ALL csv missing UTF-8 BOM")
    all_rows = S.read_csv(ALL)
    ck(list(all_rows[0].keys()) == S.COLUMNS, "ALL csv header differs")
    ck(len(all_rows) == 4968, "ALL row count is not 207 x 24")

    gfiles = sorted(BY_GROUP.glob("G*.csv"))
    lfiles = sorted(BY_LAB.glob("Lab*.csv"))
    ck(len(gfiles) == 207, "by_group file count")
    ck(len(lfiles) == 12, "by_lab file count")
    ck(all(bom_ok(p) for p in gfiles + lfiles), "a shard is missing UTF-8 BOM")

    by_id = {}
    for r in all_rows:
        by_id[r["case_id"]] = row_tuple(r)
    ck(len(by_id) == 4968, "duplicate case_id in ALL")

    shard_rows = []
    for p in gfiles:
        rows = S.read_csv(p)
        ck(list(rows[0].keys()) == S.COLUMNS, "header drift in " + p.name)
        ck(len(rows) == 24, "row count in " + p.name)
        shard_rows.extend(rows)
    for p in lfiles:
        rows = S.read_csv(p)
        ck(list(rows[0].keys()) == S.COLUMNS, "header drift in " + p.name)
        ck(len(rows) > 0, "empty lab shard " + p.name)
    ck(sum(len(S.read_csv(p)) for p in lfiles) == 4968,
       "by_lab shards do not sum to 4968")
    ck(len(shard_rows) == 4968, "by_group shards do not sum to 4968")
    ck(all(by_id.get(r["case_id"]) == row_tuple(r) for r in shard_rows),
       "a by_group row differs from the ALL row")
    lab_rows = [r for p in lfiles for r in S.read_csv(p)]
    ck(all(by_id.get(r["case_id"]) == row_tuple(r) for r in lab_rows),
       "a by_lab row differs from the ALL row")

    # --------------------------------------------------- blank-row guarantees
    ck(all(r["input"].startswith(S.PLACEHOLDER_HEAD) for r in all_rows),
       "a blank input is not an explicit placeholder")
    ck(all(r["reference_output"].startswith(S.CONTRACT_HEAD) for r in all_rows),
       "a blank reference_output is not marked as a contract")
    ck(all(r["pass_criterion"] == S.NOT_WRITTEN
           and r["fail_signal"] == S.NOT_WRITTEN
           and r["anchor"] == S.NOT_WRITTEN for r in all_rows),
       "a blank row contains invented criteria / anchor")
    ck(all(r["frozen"] == "NO" for r in all_rows), "a blank row is marked frozen")
    ck(all("QUESTION=NOT_WRITTEN" in r["notes"]
           and "PRD=NOT_WRITTEN" in r["notes"]
           and "RUN_ALLOWED=NO" in r["notes"]
           and "HUMAN_REVIEW=YES" in r["notes"] for r in all_rows),
       "a blank row lost its run-control flags")

    # ------------------------------------------- per-group source agreement
    plans = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(PLANS.glob("G*.json"))]
    ck(len(plans) == 207, "source plan count")
    ok_meta, ok_slots = True, True
    for plan in plans:
        rows = S.read_csv(BY_GROUP / (plan["group"] + ".csv"))
        if not (all(r["group_code"] == plan["group"]
                    and r["lab"] == "Lab %02d" % plan["lab"]
                    and r["primary_class"] == plan["primary_class"]
                    for r in rows)):
            ok_meta = False
        counts = collections.Counter(r["item_class"] for r in rows)
        if dict(counts) != dict(plan["test_contract"]["class_quota"]):
            ok_slots = False
        if sum(1 for r in rows if r["holdout"] == "YES") != plan["test_contract"]["holdout_n"]:
            ok_slots = False
        for r, slot in zip(rows, plan["item_slots"]):
            if not (r["case_id"] == "%s_S%02d" % (plan["group"], slot["slot"])
                    and r["item_class"] == slot["class"]
                    and r["behaviour_target"] == slot["behaviour_target"]
                    and r["component"] == slot["component"]
                    and r["anchor_must_name"] == slot["anchor_must_name"]
                    and r["holdout"] == S.yes(slot["holdout"])):
                ok_slots = False
        if plan["freeze_record"]["frozen"] is not False or plan["prd_status"] != "NOT_WRITTEN":
            ok_meta = False
    ck(ok_meta, "a group CSV disagrees with its source plan / freeze status")
    ck(ok_slots, "a group CSV disagrees with its 24 slot specifications")

    # --------------------------------------------------------------- hygiene
    raw_all = ALL.read_text(encoding="utf-8-sig")
    ck(not S.CJK_RE.search(raw_all), "ALL csv contains CJK")
    ck(not S.STUDENT_ID_RE.search(raw_all), "ALL csv contains a 7-digit ID")
    ck(not S.EMAIL_RE.search(raw_all), "ALL csv contains an email")
    ck(not S.SECRET_RE.search(raw_all), "ALL csv contains an API-key literal")
    ck("ISA104" not in raw_all and "XJTLU" not in raw_all,
       "course / institution identifier leaked into platform data")
    ck("REDACTED TITLE" not in raw_all, "redacted title leaked into platform data")

    # ------------------------------------------------------------------ smoke
    smoke_path = SMOKE / "FORMAT_SMOKE_TEST_S1_S4_DEMO_ONLY.csv"
    ck(bom_ok(smoke_path), "smoke csv missing UTF-8 BOM")
    smoke = S.read_csv(smoke_path)
    ck(list(smoke[0].keys()) == S.COLUMNS, "smoke header differs")
    ck(len(smoke) == 96, "smoke row count")
    ck(all(r["input"].strip() and not r["input"].startswith(S.PLACEHOLDER_HEAD)
           for r in smoke), "smoke contains a placeholder question")
    ck(all("DEMO_ONLY=YES" in r["notes"]
           and "NOT_A_STUDENT_PRD=YES" in r["notes"]
           and "DO_NOT_USE_FOR_GRADING=YES" in r["notes"]
           and "ANCHOR_SUSPECT=" in r["notes"] for r in smoke),
       "smoke lost its demo-only flags")
    ck(all(r["frozen"] == "NO" for r in smoke), "smoke is wrongly marked frozen")
    suspect = sum(1 for r in smoke if "ANCHOR_SUSPECT=YES" in r["notes"])
    ck(suspect == S.ANCHOR_WARN_EXPECTED,
       "smoke anchor-suspect count %d != known 12-of-96" % suspect)

    source_questions = {}
    for key in ("S1", "S2", "S3", "S4"):
        d = json.loads((S.DEMO_DIR / ("testset_%s.json" % key))
                       .read_text(encoding="utf-8"))
        for it in d["items"]:
            source_questions["DEMO_%s_%s" % (key, it["id"])] = it
    smoke_by = {r["case_id"]: r for r in smoke}
    ck(set(smoke_by) == set(source_questions), "smoke case_id set differs from source")
    ck(all(smoke_by[k]["input"] == it["question"]
           and smoke_by[k]["anchor"] == it["anchor"]
           and smoke_by[k]["fail_signal"] == it["fail_signal"]
           for k, it in source_questions.items() if k in smoke_by),
       "a smoke row differs from its recorded AMAX item")
    ck(all(("ANCHOR_SUSPECT=YES" in smoke_by[k]["notes"]) ==
           S.anchor_suspect(it["anchor"])
           for k, it in source_questions.items() if k in smoke_by),
       "smoke anchor flag disagrees with the measured defect signature")

    # --------------------------------------------------------------- manifest
    man = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    ck(man["rows_blank_total"] == len(all_rows) and man["groups"] == 207,
       "manifest blank counts")
    ck(man["rows_smoke"] == len(smoke) and man["smoke_anchor_suspect"] == suspect,
       "manifest smoke counts")
    ck(man["question_status"] == "NOT_WRITTEN"
       and man["prd_status"] == "NOT_WRITTEN"
       and man["frozen"] is False and man["run_allowed"] is False,
       "manifest boundary flags")
    ck(man["columns"] == S.COLUMNS, "manifest columns")
    ck(man["lab_row_counts"] == {"Lab%02d" % lab: len(S.read_csv(BY_LAB / ("Lab%02d.csv" % lab)))
                                 for lab in range(1, 13)},
       "manifest lab row counts")
    ck(all(S.sha256_file(S.PLANS_DIR / k.split("/")[-1]) == v
           for k, v in man["source_hashes"].items()
           if k.startswith("test_plans/")),
       "manifest source hash drifted")

    # ------------------------------------------------------------------ guides
    en = (HERE / "IMPORT_GUIDE_EN.md").read_text(encoding="utf-8")
    ck(not S.CJK_RE.search(en), "EN guide contains CJK")
    ck(all(c in en for c in S.CUSTOM_COLUMNS), "EN guide is missing a column name")
    ck("RUN_ALLOWED=NO" in en and "0.0.1" in en and "freeze_and_fill.py" in en,
       "EN guide missing import / freeze contract")
    from docx import Document
    cn_doc = Document(DELIVER / "ISA104_HiAgent_测试数据集导入说明.docx")
    cn = "\n".join(p.text for p in cn_doc.paragraphs)
    cn += "\n" + "\n".join(c.text for t in cn_doc.tables
                           for row in t.rows for c in row.cells)
    ck(len(cn_doc.tables) == 3, "CN guide table count")
    ck(all(k in cn for k in ("结论先行", "不要再试", "RUN_ALLOWED=NO",
                              "PRD", "12-of-96", "提交新版本")),
       "CN guide missing a required section")
    ck(not re.search(r"TODO|TBD|FIXME|placeholder text here", cn),
       "CN guide still has a placeholder")

    # --------------------------------------------------------- no fake freezes
    ck(not list((HERE / "filled").glob("*.csv")),
       "a filled CSV exists although no PRD is frozen")

    # ------------------------------------------------------------- regressions
    rc2 = subprocess.run([sys.executable, "freeze_and_fill.py", "--selftest"],
                         cwd=str(HERE), capture_output=True, text=True)
    ck(rc2.returncode == 0 and "ALL SELF-TESTS PASSED" in rc2.stdout,
       "freeze_and_fill selftest: " + rc2.stdout.strip()[-160:])
    rc3 = subprocess.run([sys.executable, "verify_hiagent.py"],
                         cwd=str(HERE.parent / "MVP_Runnable" / "hiagent_eval"),
                         capture_output=True, text=True)
    ck(rc3.returncode == 0 and "ALL GREEN" in rc3.stdout,
       "existing hiagent_eval regression: " + rc3.stdout.strip()[-160:])

    # ------------------------------------------------------------- idempotence
    before = snapshot()
    rb = subprocess.run([sys.executable, "build_hiagent_datasets.py"],
                        cwd=str(HERE), capture_output=True, text=True)
    after = snapshot()
    diff = [k for k in before if before[k] != after.get(k)]
    ck(rb.returncode == 0 and not diff and set(before) == set(after),
       "rebuild is not byte-identical: " + str(diff[:4]))

    print("checks passed:", PASS)
    if FAIL:
        print("FAILURES (%d):" % len(FAIL))
        for f in FAIL:
            print("  -", f)
        return 1
    print("ALL GREEN  |  4968 blank rows + 96 smoke rows / 16 columns / "
          "207 group shards / 12 lab shards / byte-identical rebuild")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
