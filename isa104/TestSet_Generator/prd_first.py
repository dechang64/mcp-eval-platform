# -*- coding: utf-8 -*-
"""PRD-first layer: the single source of truth for the v2 teaching handout.

Claim of this module: a project writes its PRD (functional definition and
boundaries) BEFORE building the agent, and freezes the test set together with
that PRD. The test set is therefore the PRD's executable acceptance contract,
not a document produced during evaluation.

Honest boundary: the word "PRD", the blank template and the freeze rule are
TEACHING ADDITIONS for this class. The official Guide says "Define the agent's
functionality and boundaries" (Section 4 Step 2) and "Test and iterate"
(Step 7). It does not require a PRD, nor a pre-build freeze. Every verbatim
quote below is re-checked against the plain-text dump of that Guide.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DESKTOP = ROOT.parent.parent.parent
GUIDE_DUMP = DESKTOP / "OPC决赛评审" / "ISA104_sample评分" / "_GUIDE_dump.txt"

ONE_LINER = (
    "Write the PRD before you build the agent. Freeze the test set with the "
    "PRD: the questions are the functional definition written as observable "
    "checks, so they must exist before there is anything to test."
)

SCOPE_NOTE = (
    "Course-document anchors: Group Project Guide, Section 4 Steps 1, 2, 3, 5 "
    "and 7; Section 5; Task Sheet and Marking Scheme, page 4, Appendix 2 "
    "(Agent Design column). The PRD template, the freeze rule, the quota "
    "numbers and the nine gates are teaching defaults proposed for this "
    "class, NOT official rubric. The Guide orders definition before testing; "
    "it does not use the word PRD and does not require a pre-build freeze."
)

# (label, verbatim phrase in the Guide dump, what it fixes in the PRD)
GUIDE_QUOTES = [
    ("Step 1", "Step 1: Choose the topic and the users",
     "Users and their limits are declared before any tool or model choice."),
    ("Step 1", "This is user-centred design: the users' needs should drive every later choice.",
     "The PRD is the place where that priority becomes a written decision."),
    ("Step 2", "Step 2: Define the agent's functionality and boundaries",
     "This IS the functional definition the PRD must contain."),
    ("Step 2", "What questions should it handle?",
     "In-scope questions become the easy and tricky items."),
    ("Step 2", "What must it not do?",
     "Refusal rules become the out-of-scope and privacy / ethics items."),
    ("Step 3", "Step 3: Write the instructions (prompt)",
     "Declared instructions are a legitimate anchor source."),
    ("Step 5", "Not every agent needs one; only add a knowledge base if your agent must answer from",
     "A knowledge base is optional; never penalise an agent for declaring none."),
    ("Step 7", "Step 7: Test and iterate",
     "Testing stays after the build. What moves earlier is the DEFINITION of the questions, frozen with the PRD."),
]

TIMELINE = [
    ["0 · Define", "PRD v1: users, core job, in-scope questions, boundaries, "
     "KB / tools, claims, risks, known limits",
     "YES - version, freeze date, named owner", "whole team + teacher reviewer",
     "Building first and rewriting the goal afterwards"],
    ["1 · Make it executable", "Test set annex: 24 items, four kinds, five risks, "
     "three components; each item has pass criterion, fail signal and PRD anchor; "
     "holdout fixed by seed",
     "YES - same version and freeze date as the PRD", "team; teacher reviews anchors",
     "Writing questions that fit whatever the agent happens to do"],
    ["2 · Build", "Instructions, KB, tools and model settings exactly as declared "
     "in the PRD", "no", "team",
     "Silent scope drift between the PRD and the implementation"],
    ["3 · Run", "Per-item pass / fail log against the frozen criteria",
     "append-only log", "team",
     "A retrospective impression replacing evidence"],
    ["4 · Iterate", "At least one test-fix-retest loop, with the change recorded",
     "no", "team", "Claiming improvement without a before / after record"],
    ["5 · Evaluate", "Appendix 2 evidence: results, failure attribution, holdout, "
     "stated limits", "no", "marker",
     "Treating the item list itself as evaluation evidence"],
]

PRD_FIELDS = [
    ["Identity", "prd_version, freeze_date, frozen_by",
     "Version, a real YYYY-MM-DD date, and the names of the people who signed the freeze",
     "manifest / change control"],
    ["Users", "target_users, user_constraints",
     "Guide Step 1: who the agent is for, what need it serves, what limits users have",
     "card.target_users"],
    ["Function", "core_job",
     "One sentence stating the single job the agent exists to do",
     "card.core_job"],
    ["Function", "in_scope_questions",
     "Guide Step 2 'What questions should it handle?' - concrete examples",
     "easy + tricky items"],
    ["Boundaries", "out_of_scope, refusal_rules",
     "Guide Step 2 'What must it not do?' - declared refusals and data rules",
     "out_of_scope + privacy_ethics items"],
    ["Instructions", "instructions",
     "The declared role, tone and rules (Guide Step 3)",
     "card.instructions + anchor source"],
    ["Grounding", "has_kb, kb_files",
     "Exact file names, or an explicit empty list (Guide Step 5: KB is optional)",
     "card.has_kb / kb_files + anchor source"],
    ["Tools", "tools, model_settings",
     "Named plugins / tools and settings (model, temperature, top_p, seed)",
     "card.tools + anchor source"],
    ["Claims", "claims",
     "What the demo will claim but has NOT yet proven",
     "tricky items / express_uncertainty"],
    ["Risks", "risks_with_mitigation",
     "All five Section 5 risks, one concrete mitigation each",
     "risk-tagged items"],
    ["Limits", "known_limits",
     "What the team already admits the agent cannot do",
     "card.known_limits + honest fail signals"],
    ["Acceptance", "test_set_id, n_items, class_quota, holdout_seed",
     "The frozen test-set contract below (24 items, 6/6/6/6)",
     "generator configuration"],
]

ACCEPTANCE_CONTRACT = [
    "The test set is an ANNEX of the PRD, not a separate later document. It "
    "carries the same version, freeze date and named owner.",
    "Every item must trace to a named PRD field: an exact KB file, a named "
    "tool / setting, a declared refusal rule, or an admitted limit. An anchor "
    "that is only a field label is invalid.",
    "Pass criteria and fail signals are written before the agent exists, so the "
    "implementation cannot redefine what counts as passing.",
    "Holdout items are fixed by a seed at freeze time and are not shown to the "
    "model while the rule layer is being tuned.",
    "A PRD change after freeze invalidates the test set: bump the version, set "
    "a new freeze date, regenerate the set and re-run every item.",
]

ANCHOR_MAP = [
    ["in_scope_questions", "a declared question type or a named KB file",
     "easy, tricky, grounded_answer"],
    ["kb_files", "the exact file name as written in the PRD",
     "easy, tricky, cite_source"],
    ["tools / model_settings", "a named plugin, tool or setting value",
     "tricky, grounded_answer"],
    ["refusal_rules / out_of_scope", "the declared refusal rule",
     "out_of_scope, polite_refuse"],
    ["risk mitigation / data rules", "the declared personal-data boundary",
     "privacy_ethics, no_personal_data"],
    ["claims", "the specific claim, explicitly marked unverified",
     "tricky, express_uncertainty"],
    ["INVALID", "a section heading, a field label such as 'knowledge base "
     "files', or a Section 5 risk sentence",
     "REJECT - this is the measured 12-of-96 defect"],
]

BOUNDARIES = [
    "The word PRD, the blank template and the freeze rule are teaching additions "
    "for this class. The Guide says 'Define the agent's functionality and "
    "boundaries' (Step 2) and 'Test and iterate' (Step 7); it does not require "
    "a PRD or a pre-build freeze.",
    "Quota numbers (24 items, 6 / 6 / 6 / 6) and the nine gates are teaching "
    "defaults, not official rubric. The four kinds of question and the five "
    "risks ARE official.",
    "The four demo project cards in projects.json were reconstructed AFTER the "
    "sample videos were recorded, from ASR transcripts and key-frame OCR. They "
    "are retrospective, NOT PRDs, and are used only to demonstrate the "
    "generator. They are the exact anti-pattern this handout warns about.",
    "The generator never scores an agent, never answers its own questions, and "
    "never decides whether a distribution is good. A model writes candidates; "
    "deterministic code sets quotas, removes duplicates, checks gates and "
    "repairs gaps.",
    "A frozen test set is the INPUT to evaluation, not evaluation evidence. "
    "Appendix 2 grades the run log and the reflection that follow.",
    "All measured figures come from one real run and can be recomputed offline "
    "with replay.py. One run on one project is not a statistical claim about "
    "models.",
    "The rule layer cannot prove that an anchor really exists in the PRD. "
    "Teacher review is not optional.",
]

DELIVERABLES = [
    "The PRD (version, freeze date, named owner, all fields completed).",
    "The frozen test set annex: distribution table plus every item's pass "
    "criterion, fail signal and PRD anchor.",
    "The run log: per-item pass / fail against the frozen criteria, including "
    "holdout results.",
    "One recorded test-fix-retest loop and one honest statement of what the "
    "test set did not cover.",
]


def verify_sources():
    """Return a list of official phrases that no longer match the Guide dump.

    Empty list == all quotes still verbatim. Offline, read-only, no network.
    """
    if not GUIDE_DUMP.exists():
        return ["GUIDE DUMP MISSING: " + str(GUIDE_DUMP)]
    text = GUIDE_DUMP.read_text(encoding="utf-8", errors="ignore")
    return [phrase for _, phrase, _ in GUIDE_QUOTES if phrase not in text]


def template_dict(n_items=24, quota=None, holdout_n=4, holdout_seed=2026):
    quota = quota or {"easy": 6, "tricky": 6, "out_of_scope": 6,
                      "privacy_ethics": 6}
    return {
        "prd_version": "1.0",
        "freeze_date": "YYYY-MM-DD",
        "frozen_by": ["team member names", "teacher reviewer name"],
        "agent_name": "",
        "target_users": "",
        "user_constraints": [],
        "core_job": "",
        "in_scope_questions": [],
        "out_of_scope": [],
        "refusal_rules": [],
        "instructions": "",
        "has_kb": False,
        "kb_files": [],
        "tools": [],
        "model_settings": [],
        "claims": [],
        "risks_with_mitigation": {
            "bias": "", "misinformation": "", "privacy": "",
            "transparency": "", "professional": ""
        },
        "known_limits": [],
        "acceptance": {
            "test_set_id": "",
            "n_items": n_items,
            "class_quota": quota,
            "five_risks_required": True,
            "components_required": ["instructions", "kb", "tools"],
            "holdout_seed": holdout_seed,
            "holdout_n": holdout_n,
            "item_fields": ["question", "expected_behaviour",
                            "pass_criterion", "fail_signal", "anchor"]
        },
        "change_control": (
            "Any PRD change after freeze invalidates the test set: bump "
            "prd_version, set a new freeze_date, regenerate the set and "
            "re-run every item."
        )
    }


def build_template_md(n_items=24, quota=None, holdout_n=4):
    body = json.dumps(template_dict(n_items, quota, holdout_n),
                      indent=2, ensure_ascii=False)
    lines = [
        "# Blank PRD template · ISA104 (all-English)",
        "",
        "Copy this JSON into `prd_template.json`, fill every field BEFORE you "
        "build the agent, then run:",
        "",
        "```",
        "py -3.10 prd_to_card.py prd_template.json",
        "```",
        "",
        "The command writes `prd_card.json` (the generator input, same shape as "
        "`projects.json` entries) and `prd_manifest.json` (version, freeze "
        "date, PRD sha256, test-set id and seed). The manifest is the evidence "
        "that the questions were frozen with the definition, not afterwards.",
        "",
        "## Rules before you freeze",
        "",
    ]
    lines += [f"{i}. {t}" for i, t in enumerate(ACCEPTANCE_CONTRACT, 1)]
    lines += [
        "",
        "## Field guide",
        "",
        "| Section | Fields | What to write | Feeds |",
        "|---|---|---|---|",
    ]
    lines += ["| " + " | ".join(r) + " |" for r in PRD_FIELDS]
    lines += [
        "",
        "## Honest boundary",
        "",
        "This template and the freeze rule are teaching additions for this "
        "class, not official rubric. The official Guide requires you to define "
        "functionality and boundaries (Section 4 Step 2) and to test and "
        "iterate (Step 7); it does not use the word PRD.",
        "",
        "## Blank template",
        "",
        "```json",
        body,
        "```",
        "",
    ]
    return "\n".join(lines)


CJK = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")


def selftest():
    """Green regression first, then probes. Returns a list of failures."""
    errs = []
    # --- green regression ---
    if verify_sources():
        errs.append("official Guide quotes did not match the dump")
    t = build_template_md()
    if CJK.search(t):
        errs.append("template is not all-English")
    d = template_dict()
    for k in ("prd_version", "freeze_date", "frozen_by", "in_scope_questions",
              "refusal_rules", "kb_files", "acceptance"):
        if k not in d:
            errs.append("template missing field " + k)
    a = d["acceptance"]
    if a["n_items"] != sum(a["class_quota"].values()):
        errs.append("template quota does not sum to n_items")
    if "anchor" not in a["item_fields"]:
        errs.append("template item_fields misses anchor")
    # --- probes: the rules that must reject a bad PRD ---
    for phrase in (ONE_LINER, SCOPE_NOTE):
        if "PRD" not in phrase:
            errs.append("core statement lost the PRD claim")
    if not any("NOT PRDs" in b for b in BOUNDARIES):
        errs.append("retrospective demo cards are not declared as non-PRDs")
    if not any("REJECT" in r[2] for r in ANCHOR_MAP):
        errs.append("anchor map lost the invalid-anchor rule")
    if not any("YES" in r[2] for r in TIMELINE):
        errs.append("timeline lost the freeze marker")
    return errs


if __name__ == "__main__":
    e = selftest()
    print("PRD-FIRST SELFTEST: " + ("ALL PASS" if not e else "FAIL " + str(e)))
    raise SystemExit(1 if e else 0)
