# -*- coding: utf-8 -*-
"""Turn a frozen PRD into the generator's project card + a traceable manifest.

    py -3.10 prd_to_card.py prd_template.json [--outdir DIR]
    py -3.10 prd_to_card.py --selftest

Design rules (all offline, standard library only):
  * The PRD is the ONLY source of facts about the agent. Nothing is inferred
    from a demo, a video or a finished implementation.
  * Freeze fields are mandatory. A template with placeholders cannot pass.
  * Output has no timestamp and no absolute path, so two runs are byte-identical.
  * The input file is never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import prd_first as F  # noqa: E402

REQUIRED_TOP = [
    "prd_version", "freeze_date", "frozen_by", "agent_name", "target_users",
    "core_job", "in_scope_questions", "out_of_scope", "refusal_rules",
    "instructions", "has_kb", "kb_files", "tools", "claims",
    "risks_with_mitigation", "known_limits", "acceptance", "change_control",
]
REQUIRED_RISKS = ["bias", "misinformation", "privacy", "transparency",
                  "professional"]
REQUIRED_ITEM_FIELDS = ["pass_criterion", "fail_signal", "anchor"]
QUOTA_KEYS = ["easy", "tricky", "out_of_scope", "privacy_ethics"]
PLACEHOLDERS = ("YYYY-MM-DD", "team member names", "teacher reviewer name",
                "<AGENT NAME>", "<ONE SENTENCE CORE JOB>", "TBD")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class PRDError(ValueError):
    pass


def _nonempty_str(v):
    return isinstance(v, str) and bool(v.strip())


def _nonempty_list(v):
    return isinstance(v, list) and len(v) > 0 and all(
        _nonempty_str(x) for x in v)


def validate(prd: dict) -> dict:
    """Return the acceptance block, or raise PRDError with a specific reason."""
    if not isinstance(prd, dict):
        raise PRDError("PRD must be a JSON object")
    missing = [k for k in REQUIRED_TOP if k not in prd]
    if missing:
        raise PRDError("missing fields: " + ", ".join(missing))

    # --- freeze record -------------------------------------------------
    if not _nonempty_str(prd["prd_version"]) or "x.y" in prd["prd_version"]:
        raise PRDError("prd_version is empty or still a placeholder")
    fd = prd["freeze_date"]
    if not _nonempty_str(fd) or not DATE_RE.match(fd.strip()):
        raise PRDError("freeze_date must be a real YYYY-MM-DD date")
    try:
        datetime.strptime(fd.strip(), "%Y-%m-%d")
    except ValueError:
        raise PRDError("freeze_date is not a calendar date")
    if any(p in fd for p in PLACEHOLDERS):
        raise PRDError("freeze_date is still a placeholder")
    if not _nonempty_list(prd["frozen_by"]):
        raise PRDError("frozen_by must name at least one person")
    if any(any(p in str(x) for p in PLACEHOLDERS) for x in prd["frozen_by"]):
        raise PRDError("frozen_by still contains template placeholders")
    if not _nonempty_str(prd["change_control"]):
        raise PRDError("change_control rule is empty")

    # --- functional definition -----------------------------------------
    for k in ("agent_name", "target_users", "core_job", "instructions"):
        if not _nonempty_str(prd[k]):
            raise PRDError(k + " is empty")
        if any(p in prd[k] for p in PLACEHOLDERS):
            raise PRDError(k + " still contains template placeholders")
    for k in ("in_scope_questions", "out_of_scope", "refusal_rules",
              "claims", "known_limits"):
        if not isinstance(prd[k], list) or not prd[k]:
            raise PRDError(k + " must be a non-empty list")
        if not all(_nonempty_str(x) for x in prd[k]):
            raise PRDError(k + " contains an empty or non-text entry")

    # --- grounding: the measured 12-of-96 defect starts here -----------
    if not isinstance(prd["has_kb"], bool):
        raise PRDError("has_kb must be true or false")
    if not isinstance(prd["kb_files"], list):
        raise PRDError("kb_files must be a list")
    if not isinstance(prd["tools"], list) or not prd["tools"]:
        raise PRDError("tools must be a non-empty list")
    if prd["has_kb"]:
        if not prd["kb_files"]:
            raise PRDError("has_kb is true but no KB file is named")
        for f in prd["kb_files"]:
            if not _nonempty_str(f) or any(p in f for p in PLACEHOLDERS):
                raise PRDError("kb_files contains a placeholder: " + str(f))
            if f.strip().lower() in ("knowledge base files", "kb", "none",
                                     "n/a", "tbd"):
                raise PRDError("kb_files contains a field label, not a file")
    elif prd["kb_files"]:
        raise PRDError("has_kb is false but kb_files is not empty")

    # --- risks ----------------------------------------------------------
    risks = prd["risks_with_mitigation"]
    if not isinstance(risks, dict):
        raise PRDError("risks_with_mitigation must be an object")
    for r in REQUIRED_RISKS:
        if not _nonempty_str(risks.get(r)):
            raise PRDError("risk mitigation missing for " + r)

    # --- acceptance contract -------------------------------------------
    a = prd["acceptance"]
    if not isinstance(a, dict):
        raise PRDError("acceptance must be an object")
    if not _nonempty_str(a.get("test_set_id")):
        raise PRDError("test_set_id is empty")
    q = a.get("class_quota")
    if not isinstance(q, dict) or any(k not in q for k in QUOTA_KEYS):
        raise PRDError("class_quota must contain all four Guide kinds")
    if not all(isinstance(q[k], int) and q[k] > 0 for k in QUOTA_KEYS):
        raise PRDError("class_quota values must be positive integers")
    if not isinstance(a.get("n_items"), int) or a["n_items"] != sum(q.values()):
        raise PRDError("n_items must equal the sum of class_quota")
    fields = a.get("item_fields")
    if not isinstance(fields, list) or any(k not in fields
                                           for k in REQUIRED_ITEM_FIELDS):
        raise PRDError("item_fields must include pass_criterion, fail_signal, anchor")
    if not isinstance(a.get("holdout_seed"), int):
        raise PRDError("holdout_seed must be an integer")
    if not isinstance(a.get("holdout_n"), int) or a["holdout_n"] < 1:
        raise PRDError("holdout_n must be a positive integer")
    if a.get("five_risks_required") is not True:
        raise PRDError("five_risks_required must be true")
    return a


def to_card(prd: dict) -> dict:
    """Project-card shape accepted by prompt_spec.py / engine.py."""
    a = prd["acceptance"]
    constraints = list(prd["refusal_rules"]) + list(prd["out_of_scope"])
    if isinstance(prd.get("user_constraints"), list):
        constraints += [x for x in prd["user_constraints"]
                        if isinstance(x, str) and x.strip()]
    instructions = prd["instructions"]
    if prd.get("model_settings"):
        instructions += " Declared settings: " + ", ".join(
            str(x) for x in prd["model_settings"])
    return {
        "key": a["test_set_id"],
        "agent_name": prd["agent_name"],
        "core_job": prd["core_job"],
        "target_users": prd["target_users"],
        "instructions": instructions,
        "has_kb": prd["has_kb"],
        "kb_files": list(prd["kb_files"]),
        "tools": list(prd["tools"]),
        "claims": list(prd["claims"]),
        "constraints": constraints,
        "known_limits": list(prd["known_limits"]),
        "unverified": ["all claims are unverified until the frozen items are run"],
        "evidence": ("PRD v%s frozen %s by %s; in-scope questions: %s"
                     % (prd["prd_version"], prd["freeze_date"],
                        ", ".join(prd["frozen_by"]),
                        "; ".join(prd["in_scope_questions"])[:160])),
    }


def _canon(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))


def convert(prd_path: Path, outdir: Path, raw_bytes: bytes = None):
    raw = raw_bytes if raw_bytes is not None else prd_path.read_bytes()
    prd = json.loads(raw.decode("utf-8-sig"))
    a = validate(prd)
    card = to_card(prd)
    manifest = {
        "prd_version": prd["prd_version"],
        "freeze_date": prd["freeze_date"],
        "frozen_by": prd["frozen_by"],
        "prd_sha256": hashlib.sha256(raw).hexdigest(),
        "test_set_id": a["test_set_id"],
        "n_items": a["n_items"],
        "class_quota": a["class_quota"],
        "holdout_seed": a["holdout_seed"],
        "holdout_n": a["holdout_n"],
        "anchor_rule": "every anchor must trace to a named PRD field",
        "generator_input": "prd_card.json",
        "card_sha256": hashlib.sha256(_canon(card).encode("utf-8")).hexdigest(),
    }
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "prd_card.json").write_text(
        _canon(card) + "\n", encoding="utf-8")
    (outdir / "prd_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")
    return card, manifest


def good_fixture() -> dict:
    d = F.template_dict()
    d.update({
        "prd_version": "1.0",
        "freeze_date": "2026-12-01",
        "frozen_by": ["A. Student", "B. Student", "Teacher reviewer"],
        "agent_name": "Study-space booking assistant",
        "target_users": "First-year students looking for a quiet study room",
        "user_constraints": ["plain language", "bilingual replies"],
        "core_job": "Answer booking rules and guide users to a suitable room",
        "in_scope_questions": ["Which rooms allow group presentation?",
                               "What happens if I arrive late?"],
        "out_of_scope": ["Booking a room on the user's behalf"],
        "refusal_rules": ["Never collect a student ID number",
                          "Never claim a live availability check"],
        "instructions": "Answer only from the declared rules; mark UGC as unverified",
        "has_kb": True,
        "kb_files": ["booking-rules-2026.pdf"],
        "tools": ["RAG retrieval", "coordinator aggregation"],
        "model_settings": ["temperature 0.1"],
        "claims": ["Handles bilingual questions"],
        "risks_with_mitigation": {k: "Declared rule plus a frozen test item"
                                  for k in REQUIRED_RISKS},
        "known_limits": ["Room availability is not real-time"],
        "acceptance": dict(d["acceptance"], test_set_id="TS-S2-PRD1"),
    })
    return d


def selftest():
    """Green regression first, then probes, idempotence, input-not-modified."""
    errs, checks = [], 0

    def ck(ok, label):
        nonlocal checks
        checks += 1
        print(("PASS  " if ok else "FAIL  ") + label)
        if not ok:
            errs.append(label)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        good = good_fixture()
        p = tmp / "prd.json"
        raw = json.dumps(good, ensure_ascii=False, indent=2).encode("utf-8")
        p.write_bytes(raw)

        # ---------- green regression (must be all-green before probes) ----
        try:
            card, man = convert(p, tmp / "out", raw)
            ck(True, "valid frozen PRD converts")
            ck(card["has_kb"] is True and card["kb_files"] == ["booking-rules-2026.pdf"],
               "KB declared in PRD reaches the card")
            ck(all(k in card for k in
                   ("agent_name", "core_job", "target_users", "instructions",
                    "tools", "claims", "constraints", "known_limits")),
               "card has the generator's required fields")
            ck(man["prd_sha256"] == hashlib.sha256(raw).hexdigest(),
               "manifest binds the exact PRD bytes")
            ck(man["n_items"] == sum(man["class_quota"].values()),
               "manifest quota is internally consistent")
        except Exception as e:  # pragma: no cover
            ck(False, "valid frozen PRD converts (%s)" % e)
            card, man = {}, {}

        # ---------- probes (each bad PRD must be rejected) ----------------
        probes = [
            ("placeholder freeze date", lambda d: d.update(freeze_date="YYYY-MM-DD"),
             "freeze_date"),
            ("empty frozen_by", lambda d: d.update(frozen_by=[]), "frozen_by"),
            ("placeholder owner", lambda d: d.update(frozen_by=["team member names"]),
             "frozen_by"),
            ("KB true but no file", lambda d: d.update(kb_files=[]),
             "no KB file is named"),
            ("KB false but file cited",
             lambda d: d.update(has_kb=False, kb_files=["booking-rules-2026.pdf"]),
             "kb_files is not empty"),
            ("field label as KB file",
             lambda d: d.update(kb_files=["knowledge base files"]),
             "field label"),
            ("missing risk mitigation",
             lambda d: d["risks_with_mitigation"].update(privacy=""),
             "risk mitigation missing"),
            ("quota does not sum",
             lambda d: d["acceptance"].update(n_items=99), "n_items"),
            ("missing anchor field",
             lambda d: d["acceptance"].update(
                 item_fields=["question", "expected_behaviour"]), "item_fields"),
            ("no test_set_id",
             lambda d: d["acceptance"].update(test_set_id=""), "test_set_id"),
            ("empty in-scope questions",
             lambda d: d.update(in_scope_questions=[]), "in_scope_questions"),
            ("unfilled agent name", lambda d: d.update(agent_name=""), "agent_name"),
        ]
        for label, mutate, expect in probes:
            d = good_fixture()
            mutate(d)
            try:
                validate(d)
                ck(False, "probe rejected: " + label)
            except PRDError as e:
                ck(expect in str(e), "probe rejected: " + label)

        # ---------- idempotence ------------------------------------------
        a1 = (tmp / "out" / "prd_manifest.json").read_bytes()
        c1 = (tmp / "out" / "prd_card.json").read_bytes()
        convert(p, tmp / "out", raw)
        a2 = (tmp / "out" / "prd_manifest.json").read_bytes()
        c2 = (tmp / "out" / "prd_card.json").read_bytes()
        ck(a1 == a2 and c1 == c2, "same input -> byte-identical output")

        # ---------- input untouched --------------------------------------
        ck(p.read_bytes() == raw, "input file not modified by a run")

        # ---------- official quotes still verbatim ------------------------
        ck(not F.verify_sources(), "official Guide quotes still match the dump")

    print("=== PRD CONVERTER SELFTEST: %s (%d checks) ===" %
          ("ALL PASS" if not errs else "%d FAILURES" % len(errs), checks))
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("prd", nargs="?", help="path to the frozen PRD JSON")
    ap.add_argument("--outdir", default=".", help="where to write the two JSON files")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return 1 if selftest() else 0
    if not args.prd:
        ap.error("give a PRD JSON path, or use --selftest")
    try:
        card, man = convert(Path(args.prd), Path(args.outdir))
    except PRDError as e:
        print("BLOCKED: " + str(e))
        return 2
    print("WROTE prd_card.json and prd_manifest.json in " + str(Path(args.outdir).resolve()))
    print("PRD v%s frozen %s | test_set_id=%s | n_items=%s" %
          (man["prd_version"], man["freeze_date"], man["test_set_id"],
           man["n_items"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
