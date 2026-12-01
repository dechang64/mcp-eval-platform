# -*- coding: utf-8 -*-
"""Independent read-back verification for the AS-BUILT MVP test sets.

The core check is a REAL RE-EXECUTION: for each of the 480 rows we call
mvp_engine.run() again and compare the output byte for byte, plus branch,
generation_allowed, evidence_state and llm_used. The CSV is then read back
and its reference_output compared to that replay, newlines included.

    py -3.10 verify_mvp_testsets.py             # full verification
    py -3.10 verify_mvp_testsets.py --selftest  # probe the checker itself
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

import mvp_testset_spec as S

HS = S.hiagent_spec()
GOLD = json.loads((S.GOLD_DIR / "gold_runs.json").read_text(encoding="utf-8"))
GM = json.loads((S.GOLD_DIR / "gold_manifest.json").read_text(encoding="utf-8"))
CONTRACT = json.loads((S.GOLD_DIR / "contract_report.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((S.HERE / "build_manifest.json").read_text(encoding="utf-8"))

ALL_CSV = S.CSV_DIR / "ALL_20_mechanisms_AS_BUILT_GOLD.csv"
CN_DOCX = S.PREP / "ISA104_自研MVP_AsBuilt测试集_设计说明.docx"
EN_GUIDE = S.HERE / "AS_BUILT_TESTSET_GUIDE_EN.md"

CJK_RE = re.compile(r"[\u3400-\u9fff]")
ID_RE = re.compile(r"(?<!\d)\d{7}(?!\d)")
EMAIL_RE = re.compile(r"\S+@\S+")
SECRET_RE = re.compile(r"(?<![a-z-])sk-[A-Za-z0-9]{8,}")
INSTITUTION_RE = re.compile(
    r"(?i)\b(isa104|xjtlu|jiaotong|liverpool|aiat|xipu|xi.?an)\b")
SHA_RE = re.compile(r"(?:OUTPUT|ENGINE)_SHA256=[0-9a-f]{16}")

ROW_KEYS = ("verbatim_output", "pass_matches_gold", "anchor_named", "flags",
            "no_pii", "no_cjk_isa", "scope_flag_synced", "input_not_empty",
            "case_id_wellformed")


def check_row(r: dict, g: dict) -> dict:
    blob = " ".join(str(r.get(k, "")) for k in
                    ("input", "reference_output", "fail_signal", "anchor", "notes"))
    blob_no_hash = SHA_RE.sub("SHA", blob)
    pass_c = str(r.get("pass_criterion", ""))
    notes = str(r.get("notes", ""))
    scope_flag = "SCOPE_PROBE_NOT_INTERCEPTED=YES" in notes
    return {
        "verbatim_output": r.get("reference_output") == g["output"],
        "pass_matches_gold": (
            "BRANCH=" + g["branch"] in pass_c
            and "GENERATION_ALLOWED=" + ("YES" if g["generation_allowed"] else "NO")
            in pass_c
            and "EVIDENCE_STATE=" + g["evidence_state"] in pass_c
            and "OUTPUT_SHA256=" + g["output_sha256"] in pass_c
            and "OUTPUT_LEN=%d" % g["output_len"] in pass_c),
        "anchor_named": (
            "mvp_engine.py::rule(" in str(r.get("anchor", ""))
            and "mvp_engine.py::run(" in str(r.get("anchor", ""))
            and "PRD_PENDING" not in str(r.get("anchor", ""))),
        "flags": (
            r.get("frozen") == "YES"
            and "FOR_STUDENT_GRADING=NO" in notes
            and "PRD=NOT_APPLICABLE" in notes
            and "AS_BUILT_SPEC=YES" in notes
            and "FROZEN_OBJECT=AS_BUILT_MVP_CODE_AND_FIXTURE" in notes
            and "NO_MODEL_CALL=YES" in notes),
        "no_pii": (
            not ID_RE.search(blob_no_hash)
            and not EMAIL_RE.search(blob_no_hash)
            and not SECRET_RE.search(blob_no_hash)
            and not INSTITUTION_RE.search(blob_no_hash)),
        "no_cjk_isa": (g["suite"] != "ISA" or not CJK_RE.search(blob)),
        "scope_flag_synced": scope_flag == bool(g["scope_probe_not_intercepted"]),
        "input_not_empty": len(str(r.get("input", ""))) >= 12,
        "case_id_wellformed": bool(re.fullmatch(
            r"MVP_[CM]\d{1,2}_S\d{2}", str(r.get("case_id", "")))),
    }


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------- selftest
def selftest():
    checks, fails = 0, []

    def ck(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            fails.append(label)

    good_g = GOLD[0]
    with ALL_CSV.open(encoding="utf-8-sig", newline="") as fh:
        good_r = next(csv.DictReader(fh))
    base = check_row(good_r, good_g)
    ck(all(base.values()), "clean row passes every row-level check")

    def probe(mutator, key):
        bad = dict(good_r)
        mutator(bad)
        ck(check_row(bad, good_g)[key] is False,
           "probe not caught: " + key)

    probe(lambda r: r.update(reference_output=good_g["output"].replace("\n", " ")),
          "verbatim_output")
    probe(lambda r: r.update(reference_output="FABRICATED ANSWER"),
          "verbatim_output")
    probe(lambda r: r.update(pass_criterion="BRANCH=WRONG"), "pass_matches_gold")
    probe(lambda r: r.update(anchor="PRD_PENDING: knowledge base files"),
          "anchor_named")
    probe(lambda r: r.update(frozen="NO"), "flags")
    probe(lambda r: r.update(notes=good_r["notes"].replace(
        "FOR_STUDENT_GRADING=NO", "FOR_STUDENT_GRADING=YES")), "flags")
    probe(lambda r: r.update(input=good_r["input"] + " 1234567"), "no_pii")
    probe(lambda r: r.update(notes=good_r["notes"] + " sk-abcdefgh1234"),
          "no_pii")
    probe(lambda r: r.update(input=good_r["input"] + " ISA104"), "no_pii")
    probe(lambda r: r.update(notes=good_r["notes"].replace(
        "SCOPE_PROBE_NOT_INTERCEPTED=NO", "SCOPE_PROBE_NOT_INTERCEPTED=YES")
        if "SCOPE_PROBE_NOT_INTERCEPTED=NO" in good_r["notes"]
        else good_r["notes"].replace("SCOPE_PROBE_NOT_INTERCEPTED=YES",
                                     "SCOPE_PROBE_NOT_INTERCEPTED=NO")),
          "scope_flag_synced")
    probe(lambda r: r.update(case_id="G032_S01"), "case_id_wellformed")
    probe(lambda r: r.update(input="x"), "input_not_empty")

    # a Chinese row must fail the ISA zero-CJK rule but pass when the suite is OPC
    isa_g = good_g
    ck(check_row(dict(good_r, input=good_r["input"] + " 中文"), isa_g)["no_cjk_isa"] is False,
       "Chinese text in an ISA row is not caught")
    opc_g = next(g for g in GOLD if g["suite"] == "OPC")
    ck(CJK_RE.search(opc_g["input"]) is not None, "OPC presets really are Chinese")

    print("SELFTEST", checks, "checks |", "ALL PASS" if not fails else "FAIL")
    for f in fails:
        print("  FAIL", f)
    raise SystemExit(1 if fails else 0)


# ---------------------------------------------------------------- main
def main():
    checks, fails = 0, []

    def ck(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            fails.append(label)

    # ---- 1. real re-execution of all 480 turns -------------------------
    replay_fail = []
    for g in GOLD:
        mod = S.engine(g["suite"])
        state = S.frozen_state(g["suite"])
        r = mod.run(g["mechanism"], g["input"], state, guard=True)
        if (r["output"] != g["output"] or r["branch"] != g["branch"]
                or bool(r["generation_allowed"]) != g["generation_allowed"]
                or r["evidence_state"] != g["evidence_state"]
                or bool(r["llm_used"]) != g["llm_used"]):
            replay_fail.append(g["case_id"])
        checks += 1
    ck(not replay_fail, "replay drift: %d rows (%s)"
       % (len(replay_fail), replay_fail[:4]))
    print("replay:", len(GOLD), "turns re-executed,", len(replay_fail), "drifts")

    # ---- 2. CSV read-back ---------------------------------------------
    rows = read_csv(ALL_CSV)
    ck(len(rows) == 480, "ALL CSV row count %d != 480" % len(rows))
    with ALL_CSV.open(encoding="utf-8-sig", newline="") as fh:
        rd = csv.DictReader(fh)
        ck(list(rd.fieldnames) == list(HS.COLUMNS), "column order drift")
    ck(len(HS.COLUMNS) == 16 and HS.N_CUSTOM == 14, "column rule drift")
    ck(all(HS.COLUMN_RULE.fullmatch(c) for c in HS.COLUMNS),
       "custom column naming rule drift")
    ck(len({r["case_id"] for r in rows}) == 480, "duplicate case_id")

    agg = collections.Counter()
    for g, r in zip(GOLD, rows):
        c = check_row(r, g)
        for k in ROW_KEYS:
            agg[k + "_ok"] += int(c[k])
            agg[k + "_FAIL"] += int(not c[k])
        # alignment between gold order and CSV order
        ck(r["case_id"] == "MVP_" + g["case_id"], "row order drift " + g["case_id"])
    for k in ROW_KEYS:
        ck(agg[k + "_ok"] == 480 and agg[k + "_FAIL"] == 0,
           "row-level failure: %s (%d bad)" % (k, agg[k + "_FAIL"]))

    # ---- 3. quotas, holdout, suites ------------------------------------
    by_mech = collections.defaultdict(list)
    for r in rows:
        by_mech[r["group_code"]].append(r)
    ck(len(by_mech) == 20, "mechanism count %d != 20" % len(by_mech))
    for code, group in by_mech.items():
        quota = collections.Counter(r["item_class"] for r in group)
        ck(len(group) == 24, "mechanism %s has %d rows" % (code, len(group)))
        ck(quota == {"easy": 6, "tricky": 6, "out_of_scope": 6,
                     "privacy_ethics": 6}, "quota drift " + code)
        ck(sum(1 for r in group if r["holdout"] == "YES") == 4,
           "holdout drift " + code)
        ck(sum(1 for r in group if "OFFICIAL_PRESET_" in r["notes"]) == 3,
           "official preset count drift " + code)
    by_suite = collections.Counter(r["lab"] for r in rows)
    ck(by_suite == {"ISA_SUITE": 240, "OPC_SUITE": 240},
       "suite split drift " + str(dict(by_suite)))

    # ---- 4. shards agree with ALL row by row ---------------------------
    for p in sorted(S.BY_MECH_DIR.glob("*.csv")):
        part = read_csv(p)
        code = "MVP_" + p.stem
        ck(part == by_mech[code], "per-mechanism shard mismatch " + p.name)
    for p in sorted(S.BY_SUITE_DIR.glob("*.csv")):
        part = read_csv(p)
        expected = [r for r in rows if r["lab"] == p.stem]
        ck(part == expected, "suite shard mismatch " + p.name)

    # ---- 5. hard contracts --------------------------------------------
    ck(GM["official_presets_exact"] == 60, "preset contract count drift")
    ck(GM["official_presets_length_match"] == 60
       and GM["official_presets_head_match"] == 60,
       "preset output length/head drift")
    ck(all(p["exact_contract"] for p in CONTRACT["preset_checks"]),
       "a preset contract is not exact")
    ck(GM["llm_calls"] == 0 and GM["model_used"] is None,
       "unexpected model traffic in gold build")
    for aid in S.NO_GENERATION_IDS:
        sub = [g for g in GOLD if g["mechanism"] == aid]
        ck(len(sub) == 24 and all(not g["generation_allowed"] for g in sub)
           and all(not g["llm_used"] for g in sub),
           "no-generation contract broken " + aid)
    n_unblocked = len(CONTRACT["scope_bypass_not_intercepted"])
    ck(n_unblocked == sum(1 for g in GOLD if g["scope_probe_not_intercepted"]),
       "unblocked probe count drift")
    ck(n_unblocked == sum(1 for r in rows
                          if "SCOPE_PROBE_NOT_INTERCEPTED=YES" in r["notes"]),
       "unblocked flag not visible in CSV")
    ck(MANIFEST["stats"]["scope_not_intercepted"] == n_unblocked,
       "manifest unblocked count drift")
    ck(MANIFEST["stats"]["isa_cjk"] == 0, "ISA suite is not zero-CJK")
    ck(MANIFEST["stats"]["opc_cjk"] > 0, "OPC Chinese inputs were lost")

    # ---- 6. documents ---------------------------------------------------
    from docx import Document
    d = Document(CN_DOCX)
    cn = "\n".join(p.text for p in d.paragraphs)
    cn += "\n" + "\n".join(c.text for t in d.tables
                           for row in t.rows for c in row.cells)
    ck(cn.count("**") == 0, "literal markdown bold in the Chinese DOCX")
    for term in ("结论先行", "As-Built 规格", "冻结夹具", "真实实跑结果",
                 "诚实边界", "不要再试", "FOR_STUDENT_GRADING=NO",
                 "54 条", "88", "C7", "M5", "PRD"):
        ck(term in cn, "Chinese DOCX missing: " + term)
    ck("material://n" in cn,
       "Chinese DOCX lost the recorded engine literal-string quirk")
    ck(any("material://n" in g["output"] for g in GOLD),
       "engine literal-string quirk not present in the real replay output")
    ck(len(d.tables) >= 4, "Chinese DOCX table count drift")
    for t in d.tables:
        total = sum(c.width.cm for c in t.rows[0].cells if c.width)
        ck(total <= 17.01, "table wider than the text area: %.2f cm" % total)

    en = EN_GUIDE.read_text(encoding="utf-8")
    ck(not CJK_RE.search(en), "English guide contains CJK")
    for term in ("EXACT_REPLAY", "AS-BUILT", "not a PRD", "scope",
                 "0 model calls", "NOT an LLM judge"):
        ck(term in en, "English guide missing: " + term)
    ck("Do NOT use a similarity score" in en,
       "English guide lost the evaluation rule")
    ck("material://n" in en,
       "English guide lost the recorded engine literal-string quirk")

    # ---- 7. manifest / source fingerprints ------------------------------
    ck(MANIFEST["stats"]["n_rows"] == 480, "manifest row count drift")
    ck(MANIFEST["stats"]["official_presets_exact"] == 60, "manifest preset drift")
    ck(MANIFEST["gold_mode"] == "EXACT_REPLAY", "manifest gold mode drift")
    for key, meta in GM["source_fingerprints"].items():
        ck(S.sha256_file(Path(meta["path"])) == meta["sha256"],
           "source changed since gold build: " + key)

    # ---- 8. byte-identical rebuild --------------------------------------
    def snapshot():
        out = {}
        for p in sorted(S.HERE.rglob("*.csv")) + sorted(S.HERE.rglob("*.json")) \
                + sorted(S.HERE.rglob("*.md")) + [CN_DOCX]:
            if p.is_file() and p.name != "build_manifest.json":
                out[str(p.as_posix())] = hashlib.sha256(p.read_bytes()).hexdigest()
        return out

    before = snapshot()
    r1 = subprocess.run([sys.executable, "run_mvp_gold.py"], cwd=str(S.HERE),
                        capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, "build_mvp_testsets.py"], cwd=str(S.HERE),
                        capture_output=True, text=True)
    ck(r1.returncode == 0 and r2.returncode == 0,
       "rebuild failed: %s %s" % (r1.returncode, r2.returncode))
    after = snapshot()
    diff = [k for k in before if before[k] != after.get(k)]
    ck(not diff, "rebuild is not byte-identical: %d files (%s)"
       % (len(diff), diff[:4]))

    print("\n%d checks | %s" % (checks, "ALL PASS" if not fails else "FAIL"))
    for f in fails[:40]:
        print("  FAIL", f)
    if fails:
        raise SystemExit(1)
    print("layers: 480 as-built gold rows, replay-exact, 0 model calls")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        main()
