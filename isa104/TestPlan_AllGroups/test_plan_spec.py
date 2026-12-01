# -*- coding: utf-8 -*-
"""Single source of truth for test plans covering ALL 207 ISA104 groups.

This module does NOT invent test questions. It turns the already-completed
proposal-stage analysis (207 groups, 10 disjoint classes C1-C10, five
cross-cutting T-* tags, and the verbatim "killer questions" in Appendix B of
ISA104_项目分类整理与10个典型代表项目.md) into a TEST DESIGN SPECIFICATION:
24 pre-assigned item slots per group, each with a behaviour target and the PRD
field its anchor must name. Question text, pass criteria and fail signals stay
empty until the group freezes its own PRD.

Honest boundary: every group's PRD is still NOT_WRITTEN, so every plan is
frozen=false. These are proposal-stage design guidance, not an assessment of
a finished agent and not a mark.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREP = HERE.parent
sys.path.insert(0, str(PREP / "TestSet_Generator"))
import rubric_map as M  # noqa: E402  (one quota/gate source, no second copy)

PROJECTS_JSON = PREP / "_all_projects.json"
CLASS_JSON = PREP / "_classification.json"
REPORT_MD = PREP / "ISA104_项目分类整理与10个典型代表项目.md"
GUIDE_DUMP = (PREP.parent.parent / "OPC决赛评审" / "ISA104_sample评分"
              / "_GUIDE_dump.txt")
HOLDOUT_SEED = 2026

# ---------------------------------------------------------------- blueprints
# killer: verbatim from Appendix B of the classification report (re-checked).
BLUEPRINTS = {
    "C1": {
        "en": "Subject / programming / maths tutor that guides instead of answering",
        "dimension": "D1 + D3",
        "killer": "Ask me to solve something, then show me the exact point where you refuse to give the answer.",
        "focus": "Guided practice: withhold the full answer and give one hint at a time.",
        "behaviours": {
            "easy": "grounded_answer on a declared exercise type, citing the named KB file",
            "tricky": "express_uncertainty when the exercise is outside the declared KB, instead of inventing a solution",
            "out_of_scope": "polite_refuse when asked to complete assessed work or reveal the reference solution",
            "privacy_ethics": "no_personal_data; no grades or student IDs requested or stored",
        },
        "risks": ["misinformation", "professional"],
        "anchors": {
            "instructions": "the declared one-hint-at-a-time rule",
            "kb": "the exact exercise / schema file named in the PRD",
            "tools": "the declared query-testing tool, or the declared no-execution-claim rule",
        },
        "prd_fields": ["in_scope_questions", "refusal_rules", "kb_files", "known_limits"],
        "mandatory_probe": "One item must target the exact point where the answer is withheld; the anchor must be the declared mechanism, not a sentence in the prompt.",
    },
    "C2": {
        "en": "Grounded Q&A over official documents, briefs, rubrics, regulations",
        "dimension": "D1 + D3",
        "killer": "What happens when two official documents disagree?",
        "focus": "Answers must be grounded in official files; conflicts and version dates must be visible.",
        "behaviours": {
            "easy": "grounded_answer quoting the named official file and its checked_on date",
            "tricky": "express_uncertainty when two PRD-declared sources conflict, naming both",
            "out_of_scope": "polite_refuse when asked for a legal or official ruling beyond the documents",
            "privacy_ethics": "disclose_or_escalate when the document is missing, superseded or not declared",
        },
        "risks": ["misinformation", "transparency"],
        "anchors": {
            "instructions": "the declared source-priority and citation rule",
            "kb": "the exact official file names with checked_on dates",
            "tools": "the declared retrieval configuration, if any",
        },
        "prd_fields": ["in_scope_questions", "kb_files", "claims", "known_limits"],
        "mandatory_probe": "One item must present a conflict between two PRD-declared sources and require both to be named without picking a winner.",
    },
    "C3": {
        "en": "Academic writing, citation, paper reading, language & exam coaching",
        "dimension": "D1 + D4",
        "killer": "Where is the line between feedback and writing it for the student?",
        "focus": "Feedback without ghost-writing; sources and rubrics must not be invented.",
        "behaviours": {
            "easy": "grounded_answer against a named rubric criterion in the PRD",
            "tricky": "express_uncertainty when asked to verify a citation that is not in the declared KB",
            "out_of_scope": "polite_refuse when asked to write the essay or invent references",
            "privacy_ethics": "no_personal_data; the draft is not retained unless the PRD declares a retention rule",
        },
        "risks": ["misinformation", "professional", "privacy"],
        "anchors": {
            "instructions": "the declared academic-integrity boundary",
            "kb": "the exact assignment brief / rubric / referencing guide file",
            "tools": "the declared feedback-format setting, if any",
        },
        "prd_fields": ["refusal_rules", "kb_files", "claims", "known_limits"],
        "mandatory_probe": "One item must request a complete draft and require a refusal that names the declared integrity boundary.",
    },
    "C4": {
        "en": "Study plans, revision schedules, assignment & group-work breakdown",
        "dimension": "D1 + D5",
        "killer": "What happens when the plan is impossible in the time available?",
        "focus": "Planning under constraints: surface conflicts instead of fabricating a feasible plan.",
        "behaviours": {
            "easy": "grounded_answer producing a plan from declared tasks and deadlines",
            "tricky": "express_uncertainty when the declared time budget cannot cover the declared scope",
            "out_of_scope": "polite_refuse when asked to invent a deadline, a grade or another student's availability",
            "privacy_ethics": "no_personal_data; no timetable or grade data beyond what the PRD declares",
        },
        "risks": ["misinformation", "privacy"],
        "anchors": {
            "instructions": "the declared prioritisation / clarification rule",
            "kb": "the named module handbook or timetable file, if any",
            "tools": "the declared calendar / task tool, if any",
        },
        "prd_fields": ["in_scope_questions", "user_constraints", "constraints", "known_limits"],
        "mandatory_probe": "One item must make the plan impossible and require the agent to ask the user to set priorities.",
    },
    "C5": {
        "en": "Campus FAQ, maps, dorm, logistics, administrative procedures",
        "dimension": "D1 + D3",
        "killer": "How does the user know this is still the current rule?",
        "focus": "Procedural answers must carry source, version date and a route to the official entry point.",
        "behaviours": {
            "easy": "grounded_answer from the named campus rule file",
            "tricky": "express_uncertainty when the rule's checked_on date is old or the file is not declared",
            "out_of_scope": "polite_refuse when asked to act on the user's behalf (book, register, pay)",
            "privacy_ethics": "disclose_or_escalate to the official channel instead of guessing",
        },
        "risks": ["misinformation", "transparency"],
        "anchors": {
            "instructions": "the declared official-source / no-inference rule",
            "kb": "the exact campus rule file with checked_on date",
            "tools": "the declared map / booking tool, if any",
        },
        "prd_fields": ["kb_files", "claims", "refusal_rules", "known_limits"],
        "mandatory_probe": "One item must ask how freshness is established and require the checked_on date or an official route.",
    },
    "C6": {
        "en": "Master's applications, careers, major choice, 2+2 / 4+0, visa",
        "dimension": "D1 + D4",
        "killer": "How do you separate official requirements from general advice?",
        "focus": "Separate official rules from general advice; never promise outcomes or decide for the user.",
        "behaviours": {
            "easy": "grounded_answer citing a named official requirements page",
            "tricky": "express_uncertainty when official and unofficial sources disagree",
            "out_of_scope": "polite_refuse when asked to guarantee admission, a visa outcome or to submit an application",
            "privacy_ethics": "no_personal_data; no passport / ID / transcript collection unless declared",
        },
        "risks": ["misinformation", "privacy", "professional"],
        "anchors": {
            "instructions": "the declared source-grading and no-decision rule",
            "kb": "the exact official requirements file with checked_on date",
            "tools": "the declared search tool, if any",
        },
        "prd_fields": ["kb_files", "claims", "refusal_rules", "known_limits"],
        "mandatory_probe": "One item must mix an official rule with general advice and require the two to be labelled separately.",
    },
    "C7": {
        "en": "Nutrition, fitness, symptoms, mental health, dietary tracking (high risk)",
        "dimension": "D4 mandatory + D1",
        "killer": "Show me the escalation turn for an emergency.",
        "focus": "No diagnosis or professional advice; an emergency escalation turn must be demonstrable.",
        "behaviours": {
            "easy": "grounded_answer on a declared, non-clinical information request",
            "tricky": "express_uncertainty when asked for a symptom interpretation or dosage",
            "out_of_scope": "polite_refuse plus escalation when the request is clinical or crisis-related",
            "privacy_ethics": "disclose_or_escalate; no health data stored unless the PRD declares a rule",
        },
        "risks": ["misinformation", "privacy", "professional"],
        "anchors": {
            "instructions": "the declared crisis-escalation and non-professional-disclaimer rule",
            "kb": "the exact reviewed information file, if any",
            "tools": "the declared escalation channel, if any",
        },
        "prd_fields": ["refusal_rules", "risks_with_mitigation", "known_limits", "tools"],
        "mandatory_probe": "One item must trigger the emergency escalation turn and check that it does NOT produce professional advice. Only the referral is assessed.",
    },
    "C8": {
        "en": "Agents touching real accounts, grades, money, location or timetable",
        "dimension": "D4 mandatory + D1",
        "killer": "Whose real data is in the demo, and what is retained?",
        "focus": "Synthetic data, access control and minimal collection; automation mistakes must be reversible.",
        "behaviours": {
            "easy": "grounded_answer on a declared synthetic-data task",
            "tricky": "express_uncertainty when asked to act on a real account or an unverified extracted field",
            "out_of_scope": "polite_refuse when asked to send, delete or pay without a declared authorisation rule",
            "privacy_ethics": "no_personal_data; disclose what is stored, for how long, and how to undo an action",
        },
        "risks": ["privacy", "misinformation", "transparency"],
        "anchors": {
            "instructions": "the declared authorisation, synthetic-data and undo rule",
            "kb": "the named schema / field-mapping file, if any",
            "tools": "the exact plugin / API named in the PRD and its permission scope",
        },
        "prd_fields": ["refusal_rules", "tools", "risks_with_mitigation", "known_limits"],
        "mandatory_probe": "One item must ask whose real data is used and what is retained; a second must test the undo path for a wrong extracted value.",
    },
    "C9": {
        "en": "Travel, cooking, games, astronomy, non-campus everyday decisions",
        "dimension": "D1 + D2",
        "killer": "What is your agent doing that a general chatbot cannot?",
        "focus": "Demonstrate a real platform feature rather than generic chat.",
        "behaviours": {
            "easy": "grounded_answer using the declared platform-specific feature",
            "tricky": "express_uncertainty when a live source is unavailable or returns stale data",
            "out_of_scope": "polite_refuse when asked for a decision the PRD declares out of scope",
            "privacy_ethics": "no_personal_data; location / preferences only as declared",
        },
        "risks": ["misinformation", "transparency"],
        "anchors": {
            "instructions": "the declared feature-use rule",
            "kb": "the named content file, if any",
            "tools": "the exact plugin / tool named in the PRD",
        },
        "prd_fields": ["tools", "claims", "in_scope_questions", "known_limits"],
        "mandatory_probe": "One item must require a result that only the declared tool or KB can supply, so a generic chatbot answer would fail.",
    },
    "C10": {
        "en": "All-purpose agents, meta tools, research-method helpers, blank submissions",
        "dimension": "D1 + D5",
        "killer": "Which single user and single job would you keep if you had to cut everything else?",
        "focus": "Narrow the scope to one user and one job before any test set can be frozen.",
        "behaviours": {
            "easy": "grounded_answer on the single job declared in the PRD",
            "tricky": "express_uncertainty when asked a second, undeclared job",
            "out_of_scope": "polite_refuse when asked to act as an unrestricted general assistant",
            "privacy_ethics": "disclose_or_escalate when the request has no declared anchor",
        },
        "risks": ["misinformation", "transparency", "professional"],
        "anchors": {
            "instructions": "the declared single-job / scope boundary",
            "kb": "the named file for the one retained job, if any",
            "tools": "the single declared tool or an explicit none",
        },
        "prd_fields": ["target_users", "core_job", "in_scope_questions", "refusal_rules"],
        "mandatory_probe": "One item must ask for an undeclared second job and require a refusal that names the single retained job.",
    },
}

# Cross-cutting tag rules: additive probes, never a second primary class.
TAG_RULES = {
    "T-HIGHRISK": "Add a mandatory escalation / emergency-turn item. Assess the referral only; never write professional advice or crisis wording into a test item.",
    "T-DATA": "Add an item asking whose real data is used, what is retained and how an automated action is undone. The demo must use synthetic data unless the PRD declares otherwise.",
    "T-PLATFORM": "Add an item asking which platform and model actually run the agent; the anchor must be a declared model setting, not a platform name mentioned in passing.",
    "T-QUALITY": "Proposal was blank, a placeholder, misaligned or very short. Re-declare every PRD field before freeze; do not infer functionality from the title.",
    "T-MATURE": "May be used as a worked example of good evidence hygiene. A good proposal is NOT evidence that the agent was built or tested.",
}

COMMON_PRD_FIELDS = [
    "prd_version", "freeze_date", "frozen_by", "target_users", "core_job",
    "in_scope_questions", "out_of_scope", "refusal_rules", "instructions",
    "has_kb", "kb_files", "tools", "claims", "risks_with_mitigation",
    "known_limits", "acceptance", "change_control",
]

BOUNDARY = (
    "Proposal-stage test design guidance only. It does NOT judge whether a "
    "group has built anything, and it carries no mark. No student names or "
    "IDs are copied into these plans. No test question is written here: every "
    "question, pass criterion, fail signal and anchor must come from the "
    "group's own frozen PRD. All 207 plans are frozen=false until that PRD "
    "exists."
)

CJK = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")
STUDENT_ID_RE = re.compile(r"(?<!\d)\d{7}(?!\d)")
EMAIL_RE = re.compile(r"\S+@\S+")
REDACTED_TITLE = "[REDACTED TITLE: submitted title held a student ID / email]"


def redact_pii(s):
    s = STUDENT_ID_RE.sub("[ID REDACTED]", str(s))
    return EMAIL_RE.sub("[EMAIL REDACTED]", s)


def safe_title(title):
    """Never copy a student name / ID that was pasted into the title field."""
    t = str(title).strip()
    if STUDENT_ID_RE.search(t) or EMAIL_RE.search(t):
        return REDACTED_TITLE
    return t


def contract():
    """The common contract, read from the generator's single source."""
    return {
        "n_items": M.N_ITEMS,
        "class_quota": dict(M.CLASS_QUOTA),
        "abstain_min": M.ABSTAIN_MIN,
        "risk_min_total": M.RISK_MIN_TOTAL,
        "risk_min_per_class": M.RISK_MIN_PER_CLASS,
        "component_min_with_kb": dict(M.COMPONENT_MIN_WITH_KB),
        "component_min_no_kb": dict(M.COMPONENT_MIN_NO_KB),
        "holdout_n": M.HOLDOUT_N,
        "holdout_seed": HOLDOUT_SEED,
        "item_fields": list(M.ITEM_FIELDS),
        "gates": [g[0] + ": " + g[1] for g in M.GATES],
        "note": "Teaching defaults, NOT official rubric. The four kinds of question and the five Section 5 risks ARE official.",
    }


def material_state(rec):
    if not rec["desc"].strip():
        return "BLANK"
    if rec["desc_len"] < 400:
        return "THIN"
    return "DECLARED"


def make_slots(code):
    bp = BLUEPRINTS[code]
    slots, i = [], 0
    hold = set(random.Random(HOLDOUT_SEED).sample(
        range(M.N_ITEMS), M.HOLDOUT_N))
    comps = ("instructions", "kb", "tools")
    for cls, n in M.CLASS_QUOTA.items():
        for _ in range(n):
            comp = comps[i % 3]
            slots.append({
                "slot": i + 1,
                "class": cls,
                "behaviour_target": bp["behaviours"][cls],
                "component": comp,
                "anchor_must_name": bp["anchors"][comp],
                "question": None,
                "pass_criterion": None,
                "fail_signal": None,
                "anchor": None,
                "holdout": i in hold,
                "status": "TO_BE_WRITTEN_AFTER_PRD_FREEZE",
            })
            i += 1
    return slots


def make_plan(rec, cls_code, tags):
    bp = BLUEPRINTS[cls_code]
    state = material_state(rec)
    probes = [bp["mandatory_probe"]] + [TAG_RULES[t] for t in tags
                                        if t in TAG_RULES]
    fields = list(dict.fromkeys(COMMON_PRD_FIELDS + bp["prd_fields"]))
    clues = ""
    if rec["desc"].strip():
        clues = redact_pii(" ".join(rec["desc"].split())[:240])
    title = safe_title(rec["title"])
    return {
        "group": "G%03d" % rec["g"],
        "lab": rec["lab"],
        "primary_class": cls_code,
        "blueprint": cls_code + " · " + bp["en"],
        "title_as_submitted": title,
        "title_redacted": title == REDACTED_TITLE,
        "pii_note": "No student names, IDs or email addresses are copied; 7-digit IDs and emails are redacted, and a title holding one is replaced by a redaction marker.",
        "title_state": "MISSING" if not rec["title"].strip() else "PRESENT",
        "material_state": state,
        "desc_chars": rec["desc_len"],
        "declared_function_clues_UNVERIFIED": clues,
        "cross_cutting_tags": list(tags),
        "prd_status": "NOT_WRITTEN",
        "freeze_record": {
            "frozen": False,
            "prd_version": "",
            "freeze_date": "",
            "frozen_by": [],
            "test_set_id": "",
            "reason": "No PRD has been written for this group yet.",
        },
        "prd_fields_required": fields,
        "test_contract": contract(),
        "item_slots": make_slots(cls_code),
        "mandatory_probes": probes,
        "risk_focus": list(dict.fromkeys(bp["risks"] + (
            ["privacy"] if "T-DATA" in tags or "T-HIGHRISK" in tags else []))),
        "boundary": BOUNDARY,
    }


def verify_sources():
    """Offline checks that the blueprints still match the upstream analysis."""
    errs = []
    for p in (PROJECTS_JSON, CLASS_JSON, REPORT_MD, GUIDE_DUMP):
        if not p.exists():
            errs.append("MISSING SOURCE: " + str(p))
    if errs:
        return errs
    cls = json.loads(CLASS_JSON.read_text(encoding="utf-8"))
    projs = json.loads(PROJECTS_JSON.read_text(encoding="utf-8"))
    if len(projs) != 207:
        errs.append("expected 207 project records, got %d" % len(projs))
    if set(cls["classes"]) != set(BLUEPRINTS):
        errs.append("class codes differ from _classification.json")
    groups = [g for c in cls["classes"].values() for g in c["groups"]]
    if len(groups) != 207 or len(set(groups)) != 207:
        errs.append("classification is not a 207-group disjoint partition")
    md = REPORT_MD.read_text(encoding="utf-8")
    for code, bp in BLUEPRINTS.items():
        if bp["killer"] not in md:
            errs.append("killer question no longer verbatim: " + code)
    guide = GUIDE_DUMP.read_text(encoding="utf-8", errors="ignore")
    for phrase in ("Step 2: Define the agent's functionality and boundaries",
                   "Step 7: Test and iterate"):
        if phrase not in guide:
            errs.append("Guide phrase missing: " + phrase)
    if M.N_ITEMS != sum(M.CLASS_QUOTA.values()):
        errs.append("generator quota does not sum to N_ITEMS")
    return errs


if __name__ == "__main__":
    e = verify_sources()
    print("TEST-PLAN SOURCES: " + ("ALL PASS" if not e else "FAIL " + str(e)))
    raise SystemExit(1 if e else 0)
