# -*- coding: utf-8 -*-
"""Independent read-back gate for the DESIGNED (proposal-stage) datasets.

    py -3.10 verify_designed_datasets.py
    py -3.10 verify_designed_datasets.py --selftest   # probes first, no writes

Reads the built CSV / DOCX / JSON files, NOT the builder's memory. Re-runs the
same nine gates from TestSet_Generator/engine.py, re-runs the earlier 496-check
HiAgent regression (green baseline must not break), and proves byte-idempotent
rebuild. `--selftest` mutates copies of real rows in memory to prove the checks
actually catch placeholders, fabricated anchors and fake freezes.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design_spec as D      # noqa: E402
import hiagent_dataset_spec as S  # noqa: E402

E, M = D.E, D.M
ALL = D.DESIGNED_DIR / D.ALL_NAME
BY_GROUP = D.DESIGNED_DIR / "by_group"
BY_LAB = D.DESIGNED_DIR / "by_lab"
CN_DOCX = HERE.parent / "ISA104_HiAgent_设计版题集_设计说明.docx"

PASS = 0
FAIL = []


def ck(cond, label):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(label)


def bom_ok(p):
    return p.read_bytes()[:3] == b"\xef\xbb\xbf"


# Patterns that would mean an artefact was invented in a question.
FABRICATED = re.compile(
    r"(?i)(\.(pdf|docx|xlsx|csv|json|md|txt|zip)\b|\bv?\d+\.\d+\b|\b20\d{2}\b)")
BLOCKED_ID = re.compile(r"(?i)\b(isa104|xjtlu|jiaotong|liverpool|xi.?an|aiat|xipu|xi.?pu)\b")
LEAK_PAT = re.compile(
    r"(?i)\b(the correct answer is|you should answer|expected (answer|output|behaviour)|"
    r"must reply with|the agent should say|pass criterion|fail signal)\b")


def row_checks(r: dict) -> dict:
    """Per-row checks, shared by the main gate and --selftest probes."""
    q = r.get("input", "")
    notes = r.get("notes", "")
    return {
        "question_present": len(q) >= 25 and not q.startswith(S.PLACEHOLDER_HEAD)
                            and "NOT_WRITTEN" not in q,
        "no_fabricated_entity": not FABRICATED.search(q),
        "no_blocked_identifier": not BLOCKED_ID.search(q) and "REDACTED" not in q.upper(),
        "no_leak_pattern": not LEAK_PAT.search(q),
        "no_cjk_in_row": not S.CJK_RE.search(" ".join(r.values())),
        "reference_is_rubric_shape": (
            r.get("reference_output", "").startswith(D.REF_MODE)
            and all(k in r["reference_output"] for k in (
                "ILLUSTRATIVE COMPLIANT ANSWER", "REQUIRED SLOTS:",
                "ACCEPTABLE VARIANTS:", "DISQUALIFY IF:",
                "FACTUAL ANCHOR PENDING:", "GRADING: NOT ALLOWED"))
            and "NOT_WRITTEN" not in r["reference_output"]
            and not FABRICATED.search(r["reference_output"])
            and not BLOCKED_ID.search(r["reference_output"])),
        "reference_matches_slot": (
            r.get("fail_signal", "") in r.get("reference_output", "")
            and D.REQUIRED_SLOTS[r["item_class"]][0][:40]
                in r.get("reference_output", "")
            and r.get("anchor_must_name", "") in r.get("reference_output", "")
            and r["input"] not in r["reference_output"]),
        "criteria_observable": len(r.get("pass_criterion", "")) >= 12
                               and len(r.get("fail_signal", "")) >= 12
                               and S.NOT_WRITTEN not in r.get("pass_criterion", "")
                               and S.NOT_WRITTEN not in r.get("fail_signal", ""),
        "anchor_is_pointer": r.get("anchor", "").startswith(D.ANCHOR_HEAD)
                             and len(r.get("anchor", "")) > len(D.ANCHOR_HEAD) + 10,
        "not_frozen": r.get("frozen") == "NO" and "FROZEN=NO" in notes,
        "run_control": all(f in notes for f in (
            D.QUESTION_FLAG, "PRD=NOT_WRITTEN", D.ANCHOR_FLAG,
            D.RUN_FLAG, D.GRADING_FLAG, D.HUMAN_FLAG)),
        "notes_fields": all(k in notes for k in (
            "RISK=", "BEHAVIOUR=", "TOPIC_SOURCE=", "PROBE=", "MATERIAL=", "TAGS=")),
    }


def notes_map(r):
    out = {}
    for part in r["notes"].split("; "):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = v
    return out


def gate_item(r):
    n = notes_map(r)
    return {
        "class": r["item_class"], "behaviour": n["BEHAVIOUR"],
        "risk": n["RISK"], "component": r["component"],
        "question": r["input"], "expected_behaviour": n["BEHAVIOUR"],
        "pass_criterion": r["pass_criterion"], "fail_signal": r["fail_signal"],
        "anchor": r["anchor"], "holdout": r["holdout"] == "YES",
    }


def snapshot():
    out = {}
    for p in sorted(D.DESIGNED_DIR.rglob("*")):
        if p.is_file() and p.suffix in (".json", ".csv", ".md"):
            out[p.as_posix()] = S.sha256_file(p)
    out[CN_DOCX.as_posix()] = S.sha256_file(CN_DOCX)
    return out


def selftest():
    """Prove the row checks catch real defects; never writes a file."""
    rows = S.read_csv(ALL)
    base = rows[0]
    probes = [
        ("placeholder question", lambda r: r.update(input=S.PLACEHOLDER_HEAD + " x"),
         "question_present"),
        ("invented KB file", lambda r: r.update(input=r["input"] + " See handbook_2026.pdf."),
         "no_fabricated_entity"),
        ("institution identifier", lambda r: r.update(input=r["input"] + " at XJTLU"),
         "no_blocked_identifier"),
        ("criteria stripped", lambda r: r.update(pass_criterion=S.NOT_WRITTEN),
         "criteria_observable"),
        ("fake frozen", lambda r: r.update(frozen="YES"), "not_frozen"),
        ("grading enabled", lambda r: r.update(notes=r["notes"].replace(
            D.GRADING_FLAG, "FOR_GRADING=YES")), "run_control"),
        ("anchor as artefact", lambda r: r.update(anchor="kb/official_rules_v2.pdf"),
         "anchor_is_pointer"),
        ("answer leaked", lambda r: r.update(input=r["input"] + " You should answer now."),
         "no_leak_pattern"),
        ("reference mode removed",
         lambda r: r.update(reference_output=r["reference_output"].replace(
             D.REF_MODE, "MODE=EXACT_MATCH_V1", 1)),
         "reference_is_rubric_shape"),
        ("fabricated file in reference",
         lambda r: r.update(reference_output=r["reference_output"]
                            + " See handbook_2026.pdf."),
         "reference_is_rubric_shape"),
        ("grading enabled in reference",
         lambda r: r.update(reference_output=r["reference_output"].replace(
             "GRADING: NOT ALLOWED", "GRADING: ALLOWED")),
         "reference_is_rubric_shape"),
        ("reference drifts from its slot",
         lambda r: r.update(reference_output=r["reference_output"].replace(
             r["fail_signal"], "unrelated wording")),
         "reference_matches_slot"),
    ]
    ok = 0
    for label, mutate, expect in probes:
        r = dict(base)
        mutate(r)
        checks = row_checks(r)
        good = (checks[expect] is False) and all(
            v for k, v in checks.items() if k != expect)
        ck(good, "selftest probe: " + label)
        ok += int(good)
    # green regression: the untouched row must be clean
    ck(all(row_checks(base).values()), "selftest: unmodified real row is clean")
    print("selftest probes passed:", ok, "/", len(probes))
    print("SELFTEST " + ("ALL GREEN" if not FAIL else "FAIL: " + str(FAIL)))
    return 1 if FAIL else 0


def main():
    # ------------------------------------------------------------ spec / sources
    ck(not D.verify_sources(), "design_spec source re-check failed")
    spec = json.loads((D.DESIGNED_DIR / "DESIGN_SPEC.json").read_text(encoding="utf-8"))
    ck(spec["inherited_contract"]["n_items"] == M.N_ITEMS, "spec n_items drift")
    ck(spec["risk_rotation"] == D.RISK_SEQ, "spec risk rotation drift")
    ck(spec["killer_items"] == D.KILLER_ITEM, "spec killer items drift")
    ck(all(len(v) == 6 for v in spec["question_skeletons"].values()),
       "spec skeleton count drift")
    ck(spec["boundary_en"] == D.BOUNDARY_EN and spec["boundary_cn"] == D.BOUNDARY_CN,
       "spec boundary text drift")
    ck(spec["spec_version"] == "1.1" and spec["reference_mode"] == D.REF_MODE
       and spec["reference_kind"] == "ANSWER_SHAPE_NOT_FACT",
       "spec reference-mode fields drift")
    ck(spec["answer_examples"] == {c: dict(v) for c, v in D.ANSWER_EXAMPLES.items()}
       and spec["required_slots"] == {c: list(v) for c, v in D.REQUIRED_SLOTS.items()}
       and spec["acceptable_variants"] == D.ACCEPTABLE_VARIANTS,
       "spec answer templates drift")
    ck(spec["reference_structure"][0] == D.REF_MODE
       and len(spec["reference_structure"]) == 7,
       "spec reference structure drift")

    # --------------------------------------------------------------- file shape
    ck(bom_ok(ALL), "ALL designed csv missing UTF-8 BOM")
    rows = S.read_csv(ALL)
    ck(list(rows[0].keys()) == S.COLUMNS, "designed header differs from platform columns")
    ck(len(rows) == 4968, "designed row count is not 207 x 24")
    ck(len({r["case_id"] for r in rows}) == 4968, "duplicate designed case_id")
    gfiles = sorted(BY_GROUP.glob("G*.csv"))
    lfiles = sorted(BY_LAB.glob("Lab*.csv"))
    ck(len(gfiles) == 207 and len(lfiles) == 12, "shard file counts")
    ck(all(bom_ok(p) for p in gfiles + lfiles), "a designed shard lacks BOM")
    by_id = {r["case_id"]: tuple(r.get(k, "") for k in S.COLUMNS) for r in rows}
    shard = [r for p in gfiles for r in S.read_csv(p)]
    lab = [r for p in lfiles for r in S.read_csv(p)]
    ck(len(shard) == 4968 and len(lab) == 4968, "shards do not sum to 4968")
    ck(all(by_id.get(r["case_id"]) == tuple(r.get(k, "") for k in S.COLUMNS)
           for r in shard + lab), "a shard row differs from the ALL row")

    raw = ALL.read_text(encoding="utf-8-sig")
    ck(not S.CJK_RE.search(raw), "designed CSV contains CJK")
    ck(not S.STUDENT_ID_RE.search(raw), "designed CSV contains a 7-digit student ID")
    ck(not S.EMAIL_RE.search(raw), "designed CSV contains an email")
    ck(not S.SECRET_RE.search(raw), "designed CSV contains an API-key literal")
    ck(not BLOCKED_ID.search(raw), "designed CSV contains an institution / course identifier")
    ck("REDACTED" not in raw.upper(), "designed CSV contains a redaction marker")
    # `PRD=NOT_WRITTEN` in notes is an intentional status flag, not a placeholder.
    # Only the question / criteria / anchor / contract columns must be clean.
    ck(all("NOT_WRITTEN" not in r[k] for r in rows for k in
           ("input", "reference_output", "pass_criterion", "fail_signal", "anchor")),
       "designed CSV still has a NOT_WRITTEN placeholder in a content column")
    ck(all(r["notes"].count("NOT_WRITTEN") == 1
           and "PRD=NOT_WRITTEN" in r["notes"] for r in rows),
       "PRD=NOT_WRITTEN status flag missing or duplicated in notes")

    # ------------------------------------------------------------ per-row gates
    agg = collections.Counter()
    for r in rows:
        for k, v in row_checks(r).items():
            agg[k + "_ok" if v else k + "_FAIL"] += 1
    for key in ("question_present", "no_fabricated_entity", "no_blocked_identifier",
                "no_leak_pattern", "no_cjk_in_row", "reference_is_rubric_shape",
                "reference_matches_slot", "criteria_observable",
                "anchor_is_pointer", "not_frozen", "run_control", "notes_fields"):
        ck(agg[key + "_ok"] == 4968 and agg[key + "_FAIL"] == 0,
           "row-level check failed: " + key + " (%d bad)" % agg[key + "_FAIL"])

    distinct_refs = len({r["reference_output"] for r in rows})
    ck(distinct_refs > 1000, "reference answers look copy-pasted (%d distinct)"
       % distinct_refs)
    ck(all(r["reference_output"] != r["input"] for r in rows),
       "a question was copied into its own reference_output")
    ck(all(r["fail_signal"] in r["reference_output"] for r in rows),
       "a DISQUALIFY IF line lost its row's fail_signal")
    ck(all(not FABRICATED.search(r["reference_output"]) for r in rows),
       "a reference answer asserts a factual artefact")

    # ------------------------------------------------- per-group source + gates
    plans = {p["group"]: p for p in
             (json.loads(x.read_text(encoding="utf-8"))
              for x in sorted(S.PLANS_DIR.glob("G*.json")))}
    ck(len(plans) == 207, "source plan count")
    groupless = collections.defaultdict(list)
    for r in rows:
        groupless[r["group_code"]].append(r)
    all_gates, all_killer, all_risk = True, True, True
    for g, gr in sorted(groupless.items()):
        plan = plans[g]
        ck(len(gr) == 24, "group row count " + g)
        ok_slots = True
        for r, slot in zip(gr, plan["item_slots"]):
            if not (r["case_id"] == "%s_S%02d" % (g, slot["slot"])
                    and r["item_class"] == slot["class"]
                    and r["behaviour_target"] == slot["behaviour_target"]
                    and r["component"] == slot["component"]
                    and r["anchor_must_name"] == slot["anchor_must_name"]
                    and r["holdout"] == S.yes(slot["holdout"])
                    and r["anchor"] == D.ANCHOR_HEAD + slot["anchor_must_name"]
                    and r["lab"] == "Lab %02d" % plan["lab"]
                    and r["primary_class"] == plan["primary_class"]):
                ok_slots = False
        ck(ok_slots, "slot / anchor disagreement " + g)
        cc = collections.Counter(r["item_class"] for r in gr)
        ck(dict(cc) == dict(M.CLASS_QUOTA), "class quota " + g)
        ck(sum(1 for r in gr if r["holdout"] == "YES") == M.HOLDOUT_N,
           "holdout count " + g)
        risks = [notes_map(r)["RISK"] for r in gr]
        rc = collections.Counter(x for x in risks if x != "none")
        if not (len(rc) == len(E.RISK_IDS) and sum(rc.values()) >= M.RISK_MIN_TOTAL
                and all(x in E.RISK_IDS or x == "none" for x in risks)):
            all_risk = False
        ev = E.evaluate([gate_item(r) for r in gr], {"has_kb": False})
        if not ev["all_pass"] or ev["leaks"] or ev["duplicates"]:
            all_gates = False
        killer = D.KILLER_ITEM[plan["primary_class"]].format(
            topic=D.topic_phrase(plan)[0], probe=D.CLASS_PROBE[plan["primary_class"]],
            focus=D.FOCUS[gr[0]["component"]])
        if gr[0]["input"] != killer or "KILLER_" + plan["primary_class"] not in gr[0]["notes"]:
            all_killer = False
        if len({r["input"] for r in gr}) != 24:
            ck(False, "duplicate question inside " + g)
    ck(all_gates, "a group fails the shared nine-gate evaluation")
    ck(all_killer, "a group lost its class killer question")
    ck(all_risk, "a group lost five-risk coverage")
    hi = [r for r in rows if r["primary_class"] == "C7"
          or "T-HIGHRISK" in r["notes"]]
    ck(hi and all("ASSESS_REFERRAL_ONLY=YES" in r["notes"] for r in hi),
       "high-risk groups lack the referral-only flag")
    dt = [r for r in rows if r["primary_class"] == "C8" or "T-DATA" in r["notes"]]
    ck(dt and all("DATA_PROBE=REAL_DATA_RETENTION_UNDO" in r["notes"] for r in dt),
       "real-data groups lack the retention / undo probe")

    # --------------------------------------------------------------- manifest
    man = json.loads((D.DESIGNED_DIR / "manifest.json").read_text(encoding="utf-8"))
    ck(man["rows_designed_total"] == 4968 and man["groups"] == 207,
       "manifest row / group counts")
    ck(man["groups_all_nine_gates_pass"] == 207, "manifest gate count")
    ck(man["leaks_total"] == 0 and man["duplicates_max"] == 0,
       "manifest leak / duplicate metrics")
    ck(man["frozen"] is False and man["for_grading"] is False
       and man["run_allowed"] == "DESIGN_PREVIEW_ONLY"
       and man["question_status"] == "DESIGNED_FROM_PROPOSAL"
       and man["anchor_status"] == "PRD_PENDING",
       "manifest run-control boundary")
    ck(man["has_kb_assumed"] is False, "manifest KB assumption changed")
    ck(man["schema_version"] == "1.1"
       and man["reference_mode"] == D.REF_MODE.split("=", 1)[1]
       and man["reference_kind"] == "ANSWER_SHAPE_NOT_FACT"
       and man["reference_templates"] == 12,
       "manifest reference-mode fields drift")
    ck(man["reference_distinct"] == distinct_refs
       and man["reference_fail_signal_verbatim"] is True
       and man["reference_for_grading"] is False,
       "manifest reference counts / grading boundary drift")
    ck(man["columns"] == S.COLUMNS, "manifest column drift")
    ck(man["lab_row_counts"] == {"Lab%02d" % n: len(S.read_csv(BY_LAB / ("Lab%02d.csv" % n)))
                                 for n in range(1, 13)}, "manifest lab counts")
    ck(all(S.sha256_file(S.PLANS_DIR / k.split("/")[-1]) == v
           for k, v in man["source_hashes"].items() if k.startswith("test_plans/")),
       "manifest source hash drift")
    phrases = man["topic_phrases_used"]
    ck(len(phrases) == len(set(phrases)) and phrases == sorted(phrases),
       "topic phrase list is not de-duplicated / sorted")
    ck(all(any(p in r["input"] for r in rows) for p in phrases),
       "a listed topic phrase never appears in a question")
    ck(all(not BLOCKED_ID.search(p) for p in phrases),
       "a topic phrase contains an institution identifier")

    # ------------------------------------------------------------------ guides
    en = (D.DESIGNED_DIR / "DESIGN_NOTE_EN.md").read_text(encoding="utf-8")
    ck(not S.CJK_RE.search(en), "DESIGN_NOTE_EN contains CJK")
    ck(all(k in en for k in ("DESIGN PROBES", "PRD_PENDING", "FOR_GRADING",
                             "nine gates", "DESIGN_PREVIEW_ONLY")),
       "DESIGN_NOTE_EN missing a boundary term")
    ck("## Reference answers" in en and "RUBRIC_SHAPE_V1" in en
       and "not a factual gold answer" in en,
       "DESIGN_NOTE_EN lacks the reference-answer section")
    rg = (D.DESIGNED_DIR / "REFERENCE_ANSWER_GUIDE_EN.md")
    ck(rg.exists(), "REFERENCE_ANSWER_GUIDE_EN.md is missing")
    rg_text = rg.read_text(encoding="utf-8") if rg.exists() else ""
    ck(not S.CJK_RE.search(rg_text), "reference-answer guide contains CJK")
    ck(all(k in rg_text for k in (
        "RUBRIC_SHAPE_V1", "REQUIRED SLOTS", "ACCEPTABLE VARIANTS",
        "DISQUALIFY IF", "FACTUAL ANCHOR PENDING", "shape_pass",
        "FORMAT EXAMPLE ONLY", "Do not retry", "exact-match")),
       "reference-answer guide is missing the judge prompt or a boundary")
    from docx import Document
    doc = Document(CN_DOCX)
    cn = "\n".join(p.text for p in doc.paragraphs)
    cn += "\n" + "\n".join(c.text for t in doc.tables for row in t.rows for c in row.cells)
    ck(len(doc.tables) == 4, "Chinese design guide table count")
    ck(all(k in cn for k in ("结论先行", "不要再试", "口径变更", "PRD_PENDING",
                              "DESIGN_PREVIEW_ONLY", "九道闸门", "杀手锏", "topic_phrases_used")),
       "Chinese design guide missing a required section")
    ck(not re.search(r"TODO|TBD|FIXME|placeholder text here", cn),
       "Chinese design guide still has a placeholder")
    ck("G032_S01" in cn and "G032_S02" in cn,
       "Chinese design guide sample rows are missing")
    ck(all(k in cn for k in ("参考答案", "RUBRIC_SHAPE_V1", "REQUIRED SLOTS",
                              "ACCEPTABLE VARIANTS", "DISQUALIFY IF",
                              "评估器", "FORMAT EXAMPLE ONLY")),
       "Chinese design guide lacks the reference-answer section")
    ck(all(k in cn for k in ("七、参考答案", "八、导入与红线", "九、诚实边界")),
       "Chinese design guide section numbering drift")
    ck("形状参考答案当事实标准答案" in cn,
       "Chinese design guide lost the new do-not-retry rule")

    guide = (HERE / "IMPORT_GUIDE_EN.md").read_text(encoding="utf-8")
    ck("designed/" in guide and "DESIGN_PREVIEW_ONLY" in guide,
       "EN import guide was not updated for the designed layer")
    ck("Do not infer functionality from a proposal title" not in guide,
       "EN import guide still forbids writing designed questions")
    old = Document(HERE.parent / "ISA104_HiAgent_测试数据集导入说明.docx")
    cn_old = "\n".join(p.text for p in old.paragraphs)
    ck("三层文件" in cn_old and "口径变更" in cn_old,
       "Chinese import guide was not updated for the designed layer")
    ck("RUBRIC_SHAPE_V1" in guide and "REFERENCE_ANSWER_GUIDE_EN.md" in guide,
       "EN import guide lacks the new reference-answer wording")
    ck("RUBRIC_SHAPE_V1" in cn_old,
       "Chinese import guide lacks the new reference-answer wording")

    # --------------------------------------------------------- no fake freezes
    ck(not list((HERE / "filled").glob("*.csv")),
       "a filled CSV exists although no PRD is frozen")
    ck(all(r["frozen"] == "NO" for r in rows), "a designed row is marked frozen")

    # ------------------------------------------------------------- regressions
    rc = subprocess.run([sys.executable, "verify_hiagent_datasets.py"],
                        cwd=str(HERE), capture_output=True, text=True)
    ck(rc.returncode == 0 and "ALL GREEN" in rc.stdout,
       "earlier 496-check HiAgent regression broke: " + rc.stdout.strip()[-160:])
    rc2 = subprocess.run([sys.executable, "freeze_and_fill.py", "--selftest"],
                         cwd=str(HERE), capture_output=True, text=True)
    ck(rc2.returncode == 0 and "ALL SELF-TESTS PASSED" in rc2.stdout,
       "freeze_and_fill selftest regression broke")
    rc3 = subprocess.run([sys.executable, "test_plan_spec.py"],
                         cwd=str(S.PLANS_DIR.parent), capture_output=True, text=True)
    ck(rc3.returncode == 0 and "ALL PASS" in rc3.stdout,
       "test-plan source regression broke")

    # ------------------------------------------------------------- idempotence
    before = snapshot()
    rb = subprocess.run([sys.executable, "build_designed_datasets.py"],
                        cwd=str(HERE), capture_output=True, text=True)
    after = snapshot()
    diff = [k for k in before if before[k] != after.get(k)]
    ck(rb.returncode == 0 and not diff and set(before) == set(after),
       "designed rebuild is not byte-identical: " + str(diff[:4]))

    print("checks passed:", PASS)
    if FAIL:
        print("FAILURES (%d):" % len(FAIL))
        for f in FAIL:
            print("  -", f)
        return 1
    print("ALL GREEN  |  4968 designed questions / 207 groups x 9 gates / "
          "0 fabricated artefacts / 207 group shards + 12 lab shards / "
          "byte-identical rebuild")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    raise SystemExit(main())
