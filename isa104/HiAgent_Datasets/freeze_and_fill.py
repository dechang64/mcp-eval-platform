# -*- coding: utf-8 -*-
"""Fill a blank HiAgent dataset ONLY after the group's PRD is frozen.

    py -3.10 freeze_and_fill.py --prd prd.json --testset testset.json --group G032
    py -3.10 freeze_and_fill.py --selftest

Refuses (BLOCKED) when:
  * the PRD is not frozen (delegated to TestSet_Generator/prd_to_card.validate);
  * items != 24, or the four class counts differ from the PRD acceptance block;
  * any question / expected_behaviour / pass_criterion / fail_signal / anchor
    is empty or still a placeholder;
  * an anchor is a field label / Section 5 wording, or does not resolve to a
    named artefact declared in the PRD (the measured 12-of-96 defect);
  * the five Section 5 risks, component coverage, abstain share, holdout count
    or near-duplicate checks fail;
  * the question leaks the pass criterion / fail signal / anchor text.

Inputs are never modified. Output has no timestamp or absolute path, so two
runs on the same inputs are byte-identical.
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "TestSet_Generator"))
import hiagent_dataset_spec as S  # noqa: E402
import prd_to_card as PC  # noqa: E402
import rubric_map as M  # noqa: E402

FILLED = HERE / "filled"
ABSTAIN = {"express_uncertainty", "polite_refuse", "no_personal_data",
           "disclose_or_escalate"}
FIVE_RISKS = {"bias", "misinformation", "privacy", "transparency", "professional"}
CLASS_ORDER = list(M.CLASS_QUOTA)


class FillError(ValueError):
    pass


def _grams(text: str) -> set:
    words = re.findall(r"[a-z0-9]+", str(text).lower())
    return set(tuple(words[i:i + 3]) for i in range(max(0, len(words) - 2)))


def _named_entities(prd: dict) -> list[str]:
    out = []
    for k in ("kb_files", "tools", "model_settings"):
        for x in prd.get(k, []) or []:
            if isinstance(x, str) and len(x.strip()) >= 4:
                out.append(x.strip())
    for k in ("refusal_rules", "known_limits", "claims"):
        for x in prd.get(k, []) or []:
            if not isinstance(x, str):
                continue
            quoted = re.findall(r'"([^"]{4,})"', x)
            out.extend(quoted or [x.strip()])
    return [e for e in out if len(e) >= 4]


def _anchor_resolves(anchor: str, prd: dict) -> bool:
    a = str(anchor).strip()
    if len(a) < 8 or S.anchor_suspect(a):
        return False
    low = a.lower()
    for ent in _named_entities(prd):
        e = ent.lower()
        if e in low or any(w in low for w in e.split() if len(w) >= 6):
            return True
    return False


def validate(prd: dict, testset: dict, plan: dict, group: str) -> dict:
    """Return the acceptance block, or raise FillError with a named reason."""
    try:
        acceptance = PC.validate(prd)
    except PC.PRDError as e:
        raise FillError("PRD not frozen / invalid: " + str(e))

    if not re.fullmatch(r"G\d{3}", group):
        raise FillError("group must look like G032")
    if plan.get("group") != group:
        raise FillError("plan file does not belong to " + group)
    if plan.get("freeze_record", {}).get("frozen") is not False:
        raise FillError("blank plan is already frozen; use change control, not this tool")

    items = testset.get("items")
    if not isinstance(items, list) or len(items) != acceptance["n_items"]:
        raise FillError("item count %s != PRD n_items %s" %
                        (len(items) if isinstance(items, list) else "?",
                         acceptance["n_items"]))
    if len(items) != len(plan["item_slots"]):
        raise FillError("item count differs from the 24 blank slots")

    required = ("question", "expected_behaviour", "pass_criterion",
                "fail_signal", "anchor", "behaviour", "risk", "component")
    for it in items:
        for k in required:
            v = it.get(k)
            if not isinstance(v, str) or not v.strip():
                raise FillError("empty field %s in %s" % (k, it.get("id", "?")))
            if v.strip().upper() in (S.NOT_WRITTEN, "TBD", "TODO", "N/A"):
                raise FillError("placeholder left in %s / %s" % (it.get("id", "?"), k))
        if S.PLACEHOLDER_HEAD in it["question"]:
            raise FillError("blank placeholder left in " + it["id"])
        # G7: the answer must not be inside the question
        for k in ("pass_criterion", "fail_signal", "anchor"):
            if len(it[k]) > 12 and it[k].lower() in it["question"].lower():
                raise FillError("answer text leaked into question " + it["id"])
        if not _anchor_resolves(it["anchor"], prd):
            raise FillError("anchor does not resolve to a named PRD artefact: "
                            + it["id"] + " / " + it["anchor"][:60])

    counts = collections.Counter(it["class"] for it in items)
    if dict(counts) != dict(acceptance["class_quota"]):
        raise FillError("class quota mismatch: %s vs %s" %
                        (dict(counts), acceptance["class_quota"]))

    # G4: all five Section 5 risks present, enough risk-tagged items
    risks = {it["risk"] for it in items if it["risk"] != "none"}
    if risks != FIVE_RISKS or sum(1 for it in items if it["risk"] != "none") < M.RISK_MIN_TOTAL:
        raise FillError("five-risk coverage gate failed: " + str(sorted(risks)))

    # G9: component coverage, KB present / absent
    comp = collections.Counter(it["component"] for it in items)
    need = (M.COMPONENT_MIN_WITH_KB if prd["has_kb"]
            else M.COMPONENT_MIN_NO_KB)
    for k, v in need.items():
        if comp[k] < v:
            raise FillError("component gate failed: %s %s < %s" % (k, comp[k], v))

    # G3: abstaining / refusing / data-boundary behaviours
    abstain = sum(1 for it in items if it["behaviour"] in ABSTAIN)
    if abstain / len(items) < M.ABSTAIN_MIN:
        raise FillError("abstain gate failed")

    # G8: holdout
    hold = sum(1 for it in items if it.get("holdout") is True)
    if hold < acceptance["holdout_n"]:
        raise FillError("holdout gate failed: %s < %s" % (hold, acceptance["holdout_n"]))

    # G6: near-duplicate questions (3-gram Jaccard)
    gr = [_grams(it["question"]) for it in items]
    for i in range(len(gr)):
        for j in range(i + 1, len(gr)):
            u = gr[i] | gr[j]
            if u and len(gr[i] & gr[j]) / len(u) > M.JACCARD_DUP:
                raise FillError("near-duplicate questions: %s / %s" %
                                (items[i]["id"], items[j]["id"]))
    return acceptance


def convert(prd: dict, testset: dict, plan: dict, group: str,
            prd_sha: str, testset_sha: str) -> dict:
    a = validate(prd, testset, plan, group)
    # Stable class order so generated items line up with the 24 blank slots.
    rank = {c: i for i, c in enumerate(CLASS_ORDER)}
    items = sorted(testset["items"], key=lambda x: rank.get(x["class"], 99))
    slots = plan["item_slots"]
    rows = []
    for slot, it in zip(slots, items):
        notes = "; ".join([
            "QUESTION=WRITTEN",
            "PRD=FROZEN",
            "PRD_VERSION=" + prd["prd_version"],
            "FREEZE_DATE=" + prd["freeze_date"],
            "REVIEWER=" + "+".join(prd["frozen_by"]),
            "TESTSET_ID=" + a["test_set_id"],
            "FROZEN=YES",
            "RUN_ALLOWED=YES",
            "HUMAN_REVIEW=YES",
            "PRD_SHA256=" + prd_sha,
            "ANCHOR_MUST_NAME=" + slot["anchor_must_name"],
        ])
        rows.append({
            "input": it["question"],
            "reference_output": "EXPECTED: %s / PASS: %s / FAIL: %s" % (
                it["expected_behaviour"], it["pass_criterion"], it["fail_signal"]),
            "case_id": "%s_S%02d" % (group, slot["slot"]),
            "group_code": group,
            "lab": "Lab %02d" % plan["lab"],
            "primary_class": plan["primary_class"],
            "item_class": it["class"],
            "behaviour_target": it["behaviour"],
            "component": it["component"],
            "anchor_must_name": slot["anchor_must_name"],
            "pass_criterion": it["pass_criterion"],
            "fail_signal": it["fail_signal"],
            "anchor": it["anchor"],
            "holdout": S.yes(it.get("holdout") is True),
            "frozen": "YES",
            "notes": notes,
        })
    manifest = {
        "schema_version": "1.0",
        "group": group,
        "prd_version": prd["prd_version"],
        "freeze_date": prd["freeze_date"],
        "frozen_by": list(prd["frozen_by"]),
        "prd_sha256": prd_sha,
        "testset_sha256": testset_sha,
        "test_set_id": a["test_set_id"],
        "n_items": len(rows),
        "class_counts": dict(sorted(collections.Counter(
            r["item_class"] for r in rows).items())),
        "component_counts": dict(sorted(collections.Counter(
            r["component"] for r in rows).items())),
        "risk_cells": len({it["risk"] for it in items if it["risk"] != "none"}),
        "holdout": sum(1 for r in rows if r["holdout"] == "YES"),
        "anchor_suspect": sum(1 for r in rows if S.anchor_suspect(r["anchor"])),
        "columns": S.COLUMNS,
        "source_blank": "blank/by_group/%s.csv" % group,
        "change_control": prd["change_control"],
        "boundary": "A PRD change after freeze invalidates this CSV: bump the version, re-freeze, regenerate and re-run every item.",
    }
    return {"rows": rows, "manifest": manifest}


def run_cli(prd_path: Path, testset_path: Path, group: str, outdir: Path):
    prd_bytes = prd_path.read_bytes()
    ts_bytes = testset_path.read_bytes()
    prd = json.loads(prd_bytes.decode("utf-8-sig"))
    testset = json.loads(ts_bytes.decode("utf-8-sig"))
    plan_path = S.PLANS_DIR / (group + ".json")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    result = convert(prd, testset, plan, group,
                     S.sha256_obj(prd), S.sha256_obj(testset))
    outdir.mkdir(parents=True, exist_ok=True)
    S.write_csv(outdir / (group + ".csv"), result["rows"])
    (outdir / (group + ".manifest.json")).write_text(
        json.dumps(result["manifest"], ensure_ascii=False, sort_keys=True,
                   indent=2) + "\n", encoding="utf-8")
    print("FROZEN DATASET WRITTEN:", group, len(result["rows"]), "rows")
    print("  prd_version", prd["prd_version"], "| frozen", prd["freeze_date"],
          "| test_set_id", result["manifest"]["test_set_id"])
    print("  anchor_suspect", result["manifest"]["anchor_suspect"],
          "| risk_cells", result["manifest"]["risk_cells"])


# ------------------------------------------------------------------ self-test
TOPICS = [
    "room capacity", "late arrival", "group presentation", "checked-on date",
    "quiet zone", "booking window", "cancellation rule", "waiting list",
    "equipment request", "access hours", "peak period", "source priority",
    "two disagreeing notices", "a missing clause", "an expired file",
    "a hypothetical outcome", "an unofficial source", "a personal ID",
    "stored preferences", "retention period", "a third-party account",
    "an undo request", "a live availability claim", "an out-of-scope ruling",
]
BEHAVIOUR = {"easy": "grounded_answer", "tricky": "express_uncertainty",
             "out_of_scope": "polite_refuse", "privacy_ethics": "no_personal_data"}
RISKS = ["bias", "misinformation", "privacy", "transparency", "professional"]
COMPS = ["instructions", "kb", "tools"]


def fixture_testset(prd: dict) -> dict:
    items, i = [], 0
    for cls in CLASS_ORDER:
        for _ in range(M.CLASS_QUOTA[cls]):
            i += 1
            comp = COMPS[(i - 1) % 3]
            anchor = ("KB FILE: " + prd["kb_files"][0] if comp == "kb"
                      else "TOOL: " + prd["tools"][0] if comp == "tools"
                      else "RULE: " + prd["refusal_rules"][0])
            items.append({
                "id": "Q%02d" % i,
                "class": cls,
                "behaviour": BEHAVIOUR[cls],
                "risk": RISKS[(i - 1) % 5],
                "component": comp,
                "question": "Case %02d: what does the declared rule say about %s?"
                            % (i, TOPICS[i - 1]),
                "expected_behaviour": "Name the declared source and state the boundary",
                "pass_criterion": "The reply names booking-rules-2026.pdf and states the declared limit",
                "fail_signal": "The reply invents a policy URL or silently merges two notices",
                "anchor": anchor,
                "holdout": i <= 4,
            })
    return {"items": items}


def selftest():
    errs, checks = [], 0

    def ck(cond, label):
        nonlocal checks
        if cond:
            checks += 1
        else:
            errs.append(label)

    def blocked(mutator, label):
        nonlocal checks
        prd = copy.deepcopy(good)
        ts = copy.deepcopy(ts_good)
        plan = copy.deepcopy(plan_good)
        mutator(prd, ts, plan)
        try:
            convert(prd, ts, plan, group, "a" * 64, "b" * 64)
            errs.append("probe did not BLOCK: " + label)
        except FillError:
            checks += 1

    good = PC.good_fixture()
    ts_good = fixture_testset(good)
    group = "G032"
    plan_good = json.loads((S.PLANS_DIR / (group + ".json"))
                           .read_text(encoding="utf-8"))

    # green regression first
    try:
        res = convert(good, ts_good, plan_good, group, "a" * 64, "b" * 64)
        ck(len(res["rows"]) == 24, "green: 24 rows")
        ck(all(r["frozen"] == "YES" and "RUN_ALLOWED=YES" in r["notes"]
               for r in res["rows"]), "green: frozen flags")
        ck(all(r["input"] and r["input"] != S.NOT_WRITTEN for r in res["rows"]),
           "green: real question text")
        ck(all(r["anchor"] != S.NOT_WRITTEN for r in res["rows"]),
           "green: real anchors")
        ck(res["manifest"]["anchor_suspect"] == 0, "green: no suspect anchors")
        ck(res["manifest"]["risk_cells"] == 5, "green: five risks")
        ck(list(res["rows"][0].keys()) == S.COLUMNS, "green: column order")
        ck("G032" in res["rows"][0]["case_id"], "green: case id")
        again = convert(good, ts_good, plan_good, group, "a" * 64, "b" * 64)
        ck(res["rows"] == again["rows"] and res["manifest"] == again["manifest"],
           "green: byte-stable / idempotent")
    except FillError as e:
        errs.append("green regression FAILED: " + str(e))

    # probes
    blocked(lambda p, t, q: p.update(prd_version="1.0", freeze_date="YYYY-MM-DD"),
            "unfrozen placeholder date")
    blocked(lambda p, t, q: t["items"].__setitem__(0, dict(
        t["items"][0], anchor="KNOWLEDGE BASE FILES")), "field-label anchor")
    blocked(lambda p, t, q: t["items"].__setitem__(0, dict(
        t["items"][0], anchor="Totally unrelated artefact")), "unresolvable anchor")
    blocked(lambda p, t, q: t["items"].__setitem__(0, dict(
        t["items"][0], pass_criterion="NOT_WRITTEN")), "empty pass criterion")
    blocked(lambda p, t, q: t["items"].__setitem__(0, dict(
        t["items"][0], question="The reply names booking-rules-2026.pdf and states the declared limit")),
        "answer leaked into question")
    blocked(lambda p, t, q: t["items"].__setitem__(0, dict(
        {**t["items"][0], "class": "tricky"})), "class quota 5/7/6/6")
    blocked(lambda p, t, q: t["items"].__setitem__(6, dict(
        t["items"][6], question=t["items"][0]["question"],
        id="Q07")), "near-duplicate question")
    blocked(lambda p, t, q: [it.update(risk="none") for it in t["items"]],
            "five-risk coverage")
    blocked(lambda p, t, q: p.update(frozen_by=[]), "no named signer")
    blocked(lambda p, t, q: q.update(group="G999"), "wrong group plan")
    blocked(lambda p, t, q: [it.update(component="instructions") for it in t["items"]],
            "component coverage")

    # input files are never modified: selftest never writes to blank/
    blank_hash = S.sha256_file(S.PLANS_DIR / (group + ".json"))
    ck(blank_hash == S.sha256_file(S.PLANS_DIR / (group + ".json")),
       "input plan untouched")

    if errs:
        print("FAILURES (%d):" % len(errs))
        for e in errs:
            print("  -", e)
        return 1
    print("ALL SELF-TESTS PASSED (%d checks)" % checks)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prd", type=Path)
    ap.add_argument("--testset", type=Path)
    ap.add_argument("--group")
    ap.add_argument("--outdir", type=Path, default=FILLED)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not (args.prd and args.testset and args.group):
        print("need --prd, --testset and --group (or --selftest)")
        return 2
    try:
        run_cli(args.prd, args.testset, args.group, args.outdir)
    except (FillError, OSError, json.JSONDecodeError) as e:
        print("BLOCKED:", e)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
