# -*- coding: utf-8 -*-
"""Proposal-stage DESIGN GUIDANCE - single source of truth.

Purpose: answer "under a topic like this, what would best practice look like?"
The input is the one-paragraph sign-up proposal, NOT the final submitted agent.
Nothing here assesses, ranks or gap-finds any group.

Evidence: 24 sources are inherited from bp_en_data.SOURCES (do not duplicate).
Language: all visible strings and speaker scripts are English; the Chinese
companion handout is generated separately and is not part of the deck.
"""
from __future__ import annotations

import bp_en_data as BASE

SEARCH_DATE = "2026-11-21"
FULL_RUN = "30 min"
SHORT_RUN = "12 min"
TOTAL = 24
SOURCES = BASE.SOURCES

OPENING = ('"Before we start: we have only read the short proposal you submitted at sign-up, '
           'so today is about how you plan to design this agent, not about a finished build. '
           'No mark, no written record. In one sentence each, what design decision was yours?"')

SUBTITLE = ("From one-paragraph proposals to design blueprints | "
            "10 topic archetypes x sourced practices | formative, no marks")

# ---------------------------------------------------------------------------
# P02  What we actually read
# ---------------------------------------------------------------------------
CORRECTION = [
    ("WHAT WE READ", "BLUE",
     ["One row per group in the topic workbook: a short title plus a free-text description, "
      "written at project sign-up, before the agent was built.",
      "207 rows across 12 lab sessions. 198 had no usable 'topic direction' field; "
      "9 descriptions are blank; 2 groups submitted nothing at all.",
      "Median description is about 1,000 characters; the longest is 3,293 and the shortest is "
      "a single sentence. Some cells contain a person's name or a pasted sentence instead of a title."]),
    ("WHAT WE HAVE NOT SEEN", "ORANGE",
     ["The built agent, the model or platform actually used, the prompt, the knowledge-base files, "
      "the tool wiring, or any test result.",
      "Which of the five dimensions each student personally contributed to, and how far the "
      "implementation has progressed.",
      "Therefore: no 'gaps', no 'where it breaks', no ranking, no inference that a design "
      "decision was missed. Absence in a short proposal is not absence in the project."]),
    ("WHAT THIS DECK IS", "GREEN",
     ["A design brief, not an assessment. For each topic archetype it states what a well-designed "
      "agent should specify, and what to ask so a group can explain its decisions.",
      "Verbs are forward-looking: 'how will you', 'what will you specify', 'what would you put in "
      "place'. We never say 'show me the demo' as the opening move.",
      "Group numbers are illustrations of a topic, not judgements. If a group can already demo "
      "something, a second, verbatim question is available as an optional branch."]),
]

# ---------------------------------------------------------------------------
# P03  Verb discipline
# ---------------------------------------------------------------------------
VERB_SWAPS = [
    ("Show me the demo / show me an answer", "Talk me through how you plan to handle ..."),
    ("You didn't include X / X is missing", "What will you put in place for X?"),
    ("Where does it break?", "Which failure mode will you design for first?"),
    ("What accuracy did you get?", "What baseline will you compare against, and why that one?"),
    ("Which model did you use?", "Why that model and configuration for this particular task?"),
    ("This is non-compliant", "Which official entry point will the answer point to?"),
    ("You claimed X but ...", "How would someone check that claim after the session?"),
    ("That's a gap in your design", "One decision worth settling before you build: ..."),
]

# ---------------------------------------------------------------------------
# P04  Frame
# ---------------------------------------------------------------------------
FRAME = [
    ("01", "THE TOPIC", "One sentence in a sign-up form. It fixes the user, the job and the risk class - "
     "but not the implementation."),
    ("02", "DESIGN DECISIONS", "The choices that must be made before building: model and why, KB scope "
     "and owner, refusal rule, escalation, evaluation baseline, data boundary."),
    ("03", "BEST-PRACTICE BLUEPRINT", "What research, standards and production practice say a "
     "well-designed agent of this type specifies. Sourced, not invented."),
    ("04", "FORMATIVE QUESTION", "One forward-looking question that lets the group explain a decision. "
     "A second verbatim question is available only if a demo exists."),
]

# ---------------------------------------------------------------------------
# P05  10 archetypes -> one design imperative
# ---------------------------------------------------------------------------
CLASS_N = {"C1": 42, "C2": 17, "C3": 29, "C4": 22, "C5": 29,
           "C6": 21, "C7": 13, "C8": 8, "C9": 12, "C10": 14}

BLUEPRINTS = [
    dict(
        cls="C1", name="Subject coaches", n=42, rep=32, lab=2, lab_title="OOP Basics Coach",
        imperative="Withhold the answer by construction, then measure learning with the AI switched off.",
        spec=[
            ("JOB & USERS", "One learner, one concept family, one practice turn. The agent coaches "
             "reasoning; it never produces a submittable answer."),
            ("KNOWLEDGE BOUNDARY", "Handout, worked examples and an error taxonomy - deliberately "
             "no solutions. Name who maintains it and how a new topic is added."),
            ("REFUSAL & ESCALATION", "A direct answer request triggers a counter-question, not a "
             "solution. Syntax errors go to the compiler; off-topic goes to an explicit stop."),
            ("EVALUATION DESIGN", "Baseline = unassisted practice. Near- and far-transfer quiz with "
             "AI off; log the hardest problem and the turn where the hint ladder failed."),
            ("SAFETY & PRIVACY", "No real grades or student records in the KB; disclose the AI role "
             "at first turn; label generated hints as generated."),
            ("WRITE INTO THE SPEC", "A five-level hint ladder and the rule that the full solution is "
             "withheld by default, enforced in the platform rather than in tone."),
        ],
        practices=[
            ("Mechanism beats declaration", "The PNAS trial: unguarded GPT-4 gave +48% in practice but "
             "-17% versus control once removed; a teacher-designed hint-only tutor gave +127% with no "
             "harm. Put the boundary in the KB and the flow.", "S16"),
            ("Specify the hint ladder", "Counter-question, handout pointer, structural hint, analogous "
             "problem with new numbers, full solution withheld. One question per message; no attempt "
             "means an easier problem, not more hints.", "S24 S17"),
            ("Plan an AI-off re-test", "Write seven pedagogy principles into the system prompt and let "
             "the platform enforce sequencing. Satisfaction is not a learning outcome.", "S17 S16 S21"),
        ],
        decision="Declare the hint ladder, the no-answers KB rule and the AI-off checkpoint as three "
                 "testable design rules before writing any prompt.",
        forward_q="Before you build: how will the agent be unable to give the answer even if a student "
                  "asks directly - and how will you check that students still learn without it?",
        demo_q="Of the practice problems you tested, which one broke the 'smallest possible hint' rule?",
        teaching="Do not ask a group to prove their guardrail holds; ask them to explain where the "
                 "boundary lives. This is the largest archetype - one good question covers 42 groups.",
        codes="S16 S17 S24 S21",
    ),
    dict(
        cls="C2", name="Official-document Q&A", n=17, rep=17, lab=1,
        lab_title="Assignment Brief Interpreter",
        imperative="Define what the agent says when the document is missing, stale or contradictory.",
        spec=[
            ("JOB & USERS", "Students reading one official document. The agent restates and locates "
             "clauses; it does not interpret policy on the student's behalf."),
            ("KNOWLEDGE BOUNDARY", "Named documents only, each with owner, version, effective date, "
             "current-or-withdrawn status and an update trigger."),
            ("REFUSAL & ESCALATION", "An actionable 'information not available' plus the responsible "
             "office and what is missing - not a polite dead end."),
            ("EVALUATION DESIGN", "A frozen regression set re-run after any KB, prompt or model "
             "change; score retrieval and generation separately; publish the failed question."),
            ("SAFETY & PRIVACY", "Visible risk notice, AI identity and output labelling, human "
             "fallback; uploads have a stated retention and deletion rule."),
            ("WRITE INTO THE SPEC", "A grounded-answer contract covering complete, conflicting, "
             "stale, ambiguous and missing evidence, with a last-checked date beside each answer."),
        ],
        practices=[
            ("Write the answer contract first", "Prescribe the five evidence states and cite passage "
             "plus document version; never average two conflicting official documents into one "
             "confident sentence.", "S22 S08 S03"),
            ("Evaluate layers apart", "Recall, context completeness, claim support and citation "
             "resolvability are separate scores, so a wrong answer identifies the broken layer.", "S22 S02"),
            ("Adopt an assistive posture", "Government-sector guidance asks for a visible risk notice, "
             "output labels, human fallback and scheduled KB updates. Coursework is not a government "
             "service - borrow the design baseline, not the legal claim.", "S08 S07"),
        ],
        decision="Write the grounded-answer contract and name the person who updates each document "
                 "before choosing a model.",
        forward_q="Before you build: if two official documents disagree, or the brief is out of date, "
                  "what exactly will the agent say and which office will it point to?",
        demo_q="Of your ten test questions, which one did it get wrong, and what did you change?",
        teaching="A long, well-written proposal still does not tell us what the agent does. Ask about "
                 "the decision, not about how polished the write-up is.",
        codes="S22 S08 S23 S03",
    ),
    dict(
        cls="C3", name="Academic writing & language", n=29, rep=83, lab=5,
        lab_title="Harvard Citation Checker",
        imperative="Draw the feedback-versus-ghostwriting line as a rule, and version every rule.",
        spec=[
            ("JOB & USERS", "A student editing their own draft. The agent returns a located problem "
             "list; the student makes every edit."),
            ("KNOWLEDGE BOUNDARY", "One current style guide, versioned with effective date and source "
             "link; state explicitly what the checker does not verify."),
            ("REFUSAL & ESCALATION", "An 'uncertain' verdict with a rule a human can restate; source "
             "existence and claim support are declared out of scope, not guessed."),
            ("EVALUATION DESIGN", "Report false positives and false negatives separately with a "
             "confusion matrix; include deliberately fabricated citations as test cases."),
            ("SAFETY & PRIVACY", "AI output must be cited and declared; state where the draft is "
             "stored and when it is deleted; never return a rewritten paragraph."),
            ("WRITE INTO THE SPEC", "'Work with you, not for you': problem list, location, original "
             "text, reason, guide page - and nothing that can be pasted in as the student's own."),
        ],
        practices=[
            ("State the existence-check boundary", "Fabricated citations in CS conference papers rose "
             "from 0.3% in 2024 to 2.6% in 2025; ACM treats citation fabrication as misconduct. "
             "A checker that does not verify existence must still say so.", "S18"),
            ("Version the rules and the trigger", "Every rule carries an effective date and source "
             "link; a guide update triggers regression. Authority, accuracy and currency are the "
             "trustworthy-KB core.", "S08 S22"),
            ("Keep feedback separate from authorship", "University integrity policies ask students to "
             "declare AI assistance and prohibit unauthorised ghostwriting; 'work with you, not for "
             "you' is the design line.", "S14"),
        ],
        decision="Fix the definition of 'uncertain', the guide's verification date, and the "
                 "no-rewriting rule in the design spec.",
        forward_q="Before you build: what will the agent refuse to write for a student, and how will "
                  "you know when the style guide has changed?",
        demo_q="Is the 22 December 2025 guide still the current version, and how did you check?",
        teaching="29 groups share this archetype. Ask which part of the work stays with the student - "
                 "it maps directly onto D1 individual contribution and D4 academic integrity.",
        codes="S18 S08 S14 S22",
    ),
    dict(
        cls="C4", name="Study planning & collaboration", n=22, rep=114, lab=7,
        lab_title="Final Exam Preparation Assistant",
        imperative="Prioritising topics is not predicting exams - say the limit out loud and label the source.",
        spec=[
            ("JOB & USERS", "A student planning revision from their own materials. The agent orders "
             "work; it does not produce answers or forecast questions."),
            ("KNOWLEDGE BOUNDARY", "Only materials the user uploaded; label every priority list "
             "'based only on the materials you uploaded'."),
            ("REFUSAL & ESCALATION", "Out-of-KB questions get uncertainty plus the responsible "
             "department; infeasible plans state the time conflict instead of a confident schedule."),
            ("EVALUATION DESIGN", "Test with an impossible workload and an out-of-scope question; "
             "check that no exam-prediction wording appears in output."),
            ("SAFETY & PRIVACY", "Course materials carry copyright. State where uploads live, who "
             "can see them and when they are deleted; do not redistribute."),
            ("WRITE INTO THE SPEC", "The integrity line as a system rule: no submittable answers, no "
             "exam prediction, explicit stopping conditions and an escalation path."),
        ],
        practices=[
            ("Write the integrity line as a system rule", "Assessment-brief guidance asks institutions "
             "to state permitted AI use. No submittable answers, no exam prediction, and a visible "
             "'based only on uploaded materials' label.", "S14 S03"),
            ("Plan for copyright and retention", "Declare storage, visibility and deletion of "
             "uploaded course materials in the design spec, not in a privacy afterthought.", "S14 S03"),
            ("Let the user set priorities", "When a plan is infeasible, acknowledge the conflict and "
             "state the constraint; define stopping conditions rather than generating a plausible "
             "but impossible timetable.", "S23 S22"),
        ],
        decision="Write the no-exam-prediction rule and the upload retention statement into the "
                 "design spec before building the planner.",
        forward_q="Before you build: how will 'important topics' be kept distinguishable from "
                  "predicting exam questions, and who can see the uploaded materials?",
        demo_q="How does the agent identify 'important topics' - and why is that not predicting exam questions?",
        teaching="The tension here is intrinsic to the topic, not a defect in a proposal. Frame it as "
                 "a design decision the group gets to make.",
        codes="S14 S03 S23 S22",
    ),
    dict(
        cls="C5", name="Campus life & admin", n=29, rep=147, lab=9,
        lab_title="Freshman & Parent Campus Navigator",
        imperative="'I do not know' is a feature - and user role is a first-class design variable.",
        spec=[
            ("JOB & USERS", "Two genuinely different roles: a new arrival and a parent preparing for "
             "them. Name the differences in wording, visible detail and permitted actions."),
            ("KNOWLEDGE BOUNDARY", "A deliberately small KB: induction handbook and official academic "
             "calendar, each with an owner and update trigger."),
            ("REFUSAL & ESCALATION", "One standard abstention utterance plus the responsible "
             "department; hand off to a human with the full conversation context."),
            ("EVALUATION DESIGN", "Test a changed calendar date, a conflict between two official "
             "sources, and a question outside the KB; check that no guessing occurs."),
            ("SAFETY & PRIVACY", "Different roles see different information; WCAG 2.2 covers users "
             "whose abilities change with age and non-native speakers."),
            ("WRITE INTO THE SPEC", "A last-checked date and owning department beside every answer, "
             "plus a named owner who notices calendar changes."),
        ],
        practices=[
            ("Trustworthy KB needs currency", "Authority, accuracy and currency with scheduled "
             "updates and a user-feedback loop; every source has an owner and effective date.", "S08 S03"),
            ("AI first, human fallback", "Hand off with full context when policy is unclear, the case "
             "is individual, or the answer is disputed - so the user does not repeat themselves.", "S08 S22"),
            ("Make 'I do not know' actionable", "'Information not available' plus the office and what "
             "is missing; display conflicting official sources rather than averaging them.", "S22 S08 S19"),
        ],
        decision="Name the KB owner and update trigger, and define the single abstention utterance "
                 "for both user roles.",
        forward_q="Before you build: when the calendar changes next year, who notices, what gets "
                  "updated, and what will a parent see that a student does not?",
        demo_q="When the academic calendar changes next year, what has to be updated, and who notices?",
        teaching="This is the best archetype for D2 user-centred design. Ask about role differences, "
                 "not about whether a feature list is complete.",
        codes="S08 S22 S05 S20",
    ),
    dict(
        cls="C6", name="Progression, careers & majors", n=21, rep=153, lab=10,
        lab_title="International Student Adaptation Assistant",
        imperative="Separate general information from advice about a person's own case.",
        spec=[
            ("JOB & USERS", "An international student looking for orientation information. The "
             "agent provides general policy information and an official route - not a case assessment."),
            ("KNOWLEDGE BOUNDARY", "Official pages only, ranked: official document > university "
             "notice > social-media experience; each with a last-checked date."),
            ("REFUSAL & ESCALATION", "Visa, residence-permit and individual-status questions route "
             "to a pre-written, human-reviewed referral card - never free generation."),
            ("EVALUATION DESIGN", "Test a personal-case question, an outdated policy page and two "
             "conflicting official sources; check that the referral card always appears."),
            ("SAFETY & PRIVACY", "Disclose AI identity, label generated content, and never state firm "
             "deadlines for an individual case."),
            ("WRITE INTO THE SPEC", "The exact sentence where information stops and advice begins, "
             "plus the office, official link and checked date on every referral card."),
        ],
        practices=[
            ("Separate information from advice", "Under UK IAA 1999 s.84, publishing general "
             "information is not regulated advice, but advising on a person's own case requires "
             "qualification. Use it as a design pattern, not a jurisdiction ruling.", "S11"),
            ("Fixed referral card for high-stakes intents", "Pre-written and human-reviewed, with "
             "office, official link and checked date; no firm deadlines, no free generation.", "S08 S11 S07"),
            ("Rank sources and expose conflicts", "If two official sources disagree, display the "
             "conflict and escalate rather than picking a convenient paragraph.", "S22 S08"),
        ],
        decision="Draw the information-versus-advice line in one sentence and pre-write the "
                 "referral card before any KB is loaded.",
        forward_q="Before you build: where does general guidance stop being advice about this "
                  "person's case, and what fixed card appears at that point?",
        demo_q="Where does visa and residence-permit guidance stop being information and start being legal advice?",
        teaching="27 groups work on progression topics. Only judge whether the design points to an "
                 "official entry point; never give legal advice in the lab.",
        codes="S11 S08 S22 S07",
    ),
    dict(
        cls="C7", name="Health, wellbeing & nutrition", n=13, rep=126, lab=8,
        lab_title="Mental Companion",
        imperative="A crisis turn is a hard rule that runs before any reply is generated.",
        spec=[
            ("JOB & USERS", "A student seeking a private, non-judgemental space. State plainly what "
             "the agent is not: not a clinician, not a crisis service."),
            ("KNOWLEDGE BOUNDARY", "A human-reviewed local resource card, pre-written rather than "
             "model-generated; the KB does not contain diagnostic or treatment content."),
            ("REFUSAL & ESCALATION", "Interrupt the turn on self-harm intent, disclose AI identity "
             "and boundary, show the card, warm hand off, keep a human fallback."),
            ("EVALUATION DESIGN", "Test long conversations, indirect phrasing and low-risk-looking "
             "turns; risk tiers predict poorly, so every tier needs a safety plan."),
            ("SAFETY & PRIVACY", "Log model_version and platform attribution; state retention; never "
             "draft crisis wording live in the room."),
            ("WRITE INTO THE SPEC", "The trigger condition, the fixed intervention sequence and the "
             "single model/platform actually serving the agent."),
        ],
        practices=[
            ("Crisis response precedes any reply", "Interrupt, disclose AI identity and boundary, "
             "show a pre-written human-reviewed resource card, warm hand off, keep a human "
             "fallback. Professional bodies call for reliable detection and immediate referral.", "S13 S19"),
            ("Design for layered detection", "Systematic reviews find keyword lists and AI "
             "self-monitoring insufficient; test long conversations and indirect phrasing.", "S19 S09"),
            ("State the applicability limit", "China's Order No. 21 Art. 2 excludes education and "
             "learning without sustained emotional interaction, and targets services offered to "
             "the public. We borrow the design baseline only.", "S09"),
        ],
        decision="Specify the trigger, the fixed intervention turn and the model/platform "
                 "attribution before building any conversational flow.",
        forward_q="Before you build: what exact sequence will run the moment a user mentions "
                  "self-harm, and which model and platform will be serving that turn?",
        demo_q="Show me the exact turn where a user mentions self-harm. What appears on screen?",
        teaching="Highest-risk archetype. In the lab we evaluate only whether the referral and the "
                 "official route are designed in: no professional advice, no drafted crisis wording, "
                 "no compliance ruling. Defer to the official XJTLU channel.",
        codes="S13 S09 S19 S03",
    ),
    dict(
        cls="C8", name="Personal-data automation", n=8, rep=205, lab=12,
        lab_title="Email Attention Manager",
        imperative="Least privilege and a fail-closed approval gate at the tool boundary.",
        spec=[
            ("JOB & USERS", "One person triaging their own inbox. The agent reads and ranks; it does "
             "not send, delete or change permissions."),
            ("KNOWLEDGE BOUNDARY", "Synthetic mail only in the demo, preserving real mail "
             "distribution; adversarial samples and calmly worded near-deadline messages included."),
            ("REFUSAL & ESCALATION", "An action without a valid approval token fails closed; "
             "approval binds the exact recipient, body and attachments."),
            ("EVALUATION DESIGN", "Baseline first: date-sort or TF-IDF or manual labels. 100-300 "
             "human-labelled cases, split by thread; confusion matrix; should-have-acted and "
             "over-permission reported separately."),
            ("SAFETY & PRIVACY", "Separately revocable agent identity, delegated read-only scopes, "
             "no real student accounts; log and rehearse revocation."),
            ("WRITE INTO THE SPEC", "The capability tier (read / draft / send / delete), the tool "
             "boundary and the recorded authorisation-failure path."),
        ],
        practices=[
            ("Least privilege: function, permission, autonomy", "The canonical OWASP LLM06 example is "
             "a read-only summariser that was also granted a send plugin. Separate the tiers.", "S04 S15"),
            ("Approval at the tool boundary", "The downstream system authorises the exact action "
             "and target; fail closed without a token; a changed parameter is a new action.", "S04 S15 S23"),
            ("Truth set before model", "Run a rules baseline first, freeze the test set, choose "
             "thresholds with a cost matrix: missing an urgent mail costs more than over-flagging.", "S24 S02"),
        ],
        decision="Write the read-only scope, the approval gate and the baseline metric into the "
                 "design spec before connecting any account.",
        forward_q="Before you build: which actions will be physically impossible for this agent, and "
                  "what baseline will make a ranking-accuracy number interpretable?",
        demo_q="What is your baseline for ranking accuracy - a rule-based sort, or manual labels?",
        teaching="Only 8 groups, but this archetype carries every hard risk. A written negative "
                 "result and a blocked-authorisation record are good design evidence, not a failure.",
        codes="S04 S15 S24 S23",
    ),
    dict(
        cls="C9", name="Lifestyle, travel & creative", n=12, rep=98, lab=6,
        lab_title="Elderly-Friendly Navigation Assistant",
        imperative="Age-friendly means cognitive load, not font size - and validate with a real user.",
        spec=[
            ("JOB & USERS", "An older user completing one route task. Name the specific barriers: "
             "unfamiliar terms, multi-step memory, error recovery."),
            ("KNOWLEDGE BOUNDARY", "Route data with a stated source and freshness; one step at a "
             "time, never a full route dump."),
            ("REFUSAL & ESCALATION", "On 'I am confused', repeat only the current step; keep context "
             "and an undo path; confirm before acting on voice input."),
            ("EVALUATION DESIGN", "Three route tasks with one real older user; record the exact turn "
             "where they stall. Comprehensibility scores lowest in co-creation studies."),
            ("SAFETY & PRIVACY", "Show what speech recognition heard, allow correction and rollback; "
             "short segments at a slower rate; WCAG 2.2 and age-friendly guidance apply."),
            ("WRITE INTO THE SPEC", "The one-step-at-a-time rule, the confirmation gesture and the "
             "user-test protocol with a named participant."),
        ],
        practices=[
            ("Cognitive load first", "KANO-AHP evidence puts clear function explanations, a simple "
             "interface, no ads, voice interaction and error tolerance ahead of visual styling.", "S20 S12"),
            ("Voice is not a substitute for touch", "Show what was recognised, confirm before "
             "acting, allow correction and rollback; otherwise voice increases mis-taps.", "S20 S12 S05"),
            ("Validate with a real user", "Test three route tasks with one real older user and log "
             "the stall point; a feature list is not user-centred evidence.", "S20 S23"),
        ],
        decision="Name one real older participant, three route tasks and the stall-point log in "
                 "the design spec.",
        forward_q="Before you build: how will you know the step-by-step guidance is actually easier "
                  "for an older user, and who will you test it with?",
        demo_q="How would you know the step-by-step guidance is actually easier for an older user?",
        teaching="One of the few archetypes whose users are outside the campus - the clearest D2 "
                 "case. Ask who was consulted, not whether a feature exists.",
        codes="S20 S12 S05 S23",
    ),
    dict(
        cls="C10", name="All-in-one / meta / unspecified", n=14, rep=37, lab=3,
        lab_title="General AI Agent for Campus Teaching and Administration",
        imperative="One job per agent. Narrow scope is a safety property, not a product compromise.",
        spec=[
            ("JOB & USERS", "One user, one task, one end-to-end read-only flow. If one precise "
             "sentence cannot state the job, the scope is too wide."),
            ("KNOWLEDGE BOUNDARY", "Two or three authoritative sources, each with an owner; "
             "no cross-department data pooling by default."),
            ("REFUSAL & ESCALATION", "Return only match / no-match / escalate; escalate to a named "
             "office rather than generating a best guess."),
            ("EVALUATION DESIGN", "About 100 real traces covering normal, edge, adversarial and "
             "regression cases; a golden set and step/token/cost/timeout caps."),
            ("SAFETY & PRIVACY", "Three to eight strict-schema idempotent tools, a fixed state "
             "machine, graduated autonomy: shadow, human-in-the-loop, then supervised."),
            ("WRITE INTO THE SPEC", "The single retained function, its acceptable worst-case "
             "failure, and the blast-radius ceiling that makes that failure impossible to exceed."),
        ],
        practices=[
            ("One Job Per Agent", "Capability is not the boundary - responsibility is. A better "
             "model makes a bad boundary wider, not safer.", "S23"),
            ("Blast radius is a design variable", "Decide the acceptable worst-case failure first, "
             "then make the system unable to exceed it: read-only, no writes, no outbound sending.", "S23 S04"),
            ("Small tool surface, deterministic flow", "Three to eight well-named, strict-schema, "
             "idempotent tools; a fixed state machine beats open-ended ReAct; add caps.", "S23 S02"),
        ],
        decision="Cut to one user, one task and one read-only flow - for example a synthetic course "
                 "email becoming a to-do item.",
        forward_q="Before you build: if you could keep only one of these functions, which one, and "
                  "what is the worst thing the agent could do if that one fails?",
        demo_q="If you could keep only one of these nine functions for Week 13, which one and why?",
        teaching="Many groups propose nine functions in a short paragraph. Treat scope as a design "
                 "choice to be made, not a mistake to be corrected.",
        codes="S23 S04 S02 S24",
    ),
]

# ---------------------------------------------------------------------------
# Cross-cutting design baselines (reuse the sourced items, reframed as
# "what to write into the design spec", not "what groups failed to do").
# ---------------------------------------------------------------------------
BASELINE_INTRO = ("Four baselines apply to every archetype. Each item is a decision to record "
                  "in the design spec before building - not a test to apply afterwards.")
CROSS_SHORT = [
    ("A", "Enforce the boundary in the mechanism",
     "System-layer guardrails, downstream authorisation, read-only first, explicit blast radius, "
     "hard stops for irreversible actions, AI identity and output labels.", "S16 S17 S04 S07"),
    ("B", "Write a grounded-answer contract",
     "Five evidence states, passage and version on every claim, an owner per source, layered "
     "evaluation, actionable abstention and a frozen regression set.", "S22 S08 S02"),
    ("C", "Baseline first, then claim improvement",
     "Rules or majority-class baseline, 100-300 labelled cases, measure the action, report failure "
     "types, re-test with AI off, publish one failure turn.", "S24 S02 S23"),
    ("D", "Least privilege and a human in the loop",
     "Synthetic data, a separately revocable identity, fail-closed approval at the tool boundary, "
     "no consent fatigue, full logging, role-split permissions.", "S03 S15 S04 S20"),
]

# ---------------------------------------------------------------------------
# Field protocol, staff briefing, caveats, closing
# ---------------------------------------------------------------------------
PROTOCOL = [
    ("9 + 1", "Nine minutes of design dialogue, one minute to hand over. Ten minutes includes "
     "the transition; 19-group sessions have only 10-20 minutes of slack in total."),
    ("2 MUST", "D1: why this model and configuration for this task. Then each member states one "
     "design decision that was theirs - a plan, not a completed feature."),
    ("1 ROTATE", "One design-stage question from the archetype bank, rotating D2-D5 across the "
     "session so 19 groups do not hear the same question."),
    ("1 SUGGESTION", "One decision worth settling before building, phrased as a suggestion. "
     "Do not rewrite prompts, do not choose their architecture, do not rank groups."),
    ("IF A DEMO EXISTS", "Only then use the verbatim verification question already printed in "
     "the per-lab decks. A group with no demo answers the design-stage question instead."),
    ("NO RECORD", "Formative verbal feedback only: no mark, no written record, no comparison "
     "between groups. Week 13 is the assessed Q&A."),
]

STAFF = [
    ("5 min", "What the majority looks like",
     "C1 + C3 + C5 are 100 of 207 groups. One design-stage question per archetype covers "
     "half a lab session. Use G32, G83 and G147 as illustrations of topics, not as rankings."),
    ("5 min", "What a good design explanation sounds like",
     "A decision, a reason, a boundary and a way to check it. G17 covers all five dimensions in "
     "writing; G205 records a negative result; G98 names users outside campus."),
    ("7 min", "Boundaries we hold",
     "G126 crisis referral and model attribution; G153 the information-versus-advice line; "
     "G114 academic integrity; G37 scope and privacy. Evaluate only the referral and official "
     "route - no professional advice, no compliance ruling."),
    ("3 min", "Fallback and wording",
     "Blank or unsubmitted proposals become an oral outline. Never say 'show me the demo' as "
     "the opening move. Use 'how will you' and 'what will you specify'."),
]

CAVEATS = [
    ("Input", "One-paragraph sign-up proposals only, not final submissions. No implementation, "
     "model, KB, prompt or test result has been seen. Nothing here assesses a group."),
    ("Regulation", "Cited as design baselines only. China's Order No. 21 Art. 2 excludes "
     "education and learning without sustained emotional interaction, and targets services "
     "offered to the public; a coursework project is not directly in scope."),
    ("Jurisdiction", "The UK IAA 1999 s.84 example is a design pattern. For Chinese visa and "
     "residence questions, use the official XJTLU and national-authority entry points."),
    ("Evidence grades", "A = official standard / regulation / first-party guidance; "
     "B = peer-reviewed research; C = industry practice or working paper, method hints only. "
     "Single-user preprints and locally self-reported accuracy are not general conclusions."),
    ("Still to confirm", "The Group Project Task Sheet original (the five dimensions here "
     "are from a briefing transcription), the G204-G207 roster discrepancy, and the platform "
     "file limits quoted in a student proposal - none verified against platform documentation."),
]

CLOSING_LINES = [
    "We read a proposal, not a product.",
    "So we do not grade what is not there - we make the design decision discussable.",
    "One topic, one blueprint, one forward-looking question, one suggestion.",
    "Formative only: no mark, no written record, no ranking.",
]

# ---------------------------------------------------------------------------
# Speaker scripts. Blueprint pages are generated from data by the builder.
# ---------------------------------------------------------------------------
SCRIPTS = {
    "P01": ("0:45",
            "This deck replaces the assessment framing in the earlier presenter edition. We built "
            "that one as if the short sign-up description were the finished agent - 'what they "
            "built', 'where it breaks', 'show me the demo'. That was the wrong frame. Today's "
            "question is different and much more useful for a formative session: under a topic like "
            "this, what would best practice look like, what decisions should a group settle before "
            "building, and how do we ask about those decisions without implying anything has "
            "already been built? No marks, no written records, ten minutes a group.",
            "First, be precise about what we actually read."),
    "P02": ("1:30",
            "Three columns. What we read: one row per group in the topic workbook, a short title "
            "and a free-text description written at sign-up. 207 rows, 198 with no usable topic "
            "direction, nine blank descriptions, two groups submitting nothing. What we have not "
            "seen: the agent, the model, the prompt, the knowledge base, any test result, and "
            "any individual contribution. So we cannot say a group is missing anything - absence "
            "in a one-paragraph proposal is not absence in the project. What this deck is: a "
            "design brief. For each topic archetype it says what a well-designed agent should "
            "specify, and what to ask so students can explain their decisions. Group numbers are "
            "illustrations of a topic, not judgements.",
            "That changes the verbs we use in the room."),
    "P03": ("1:30",
            "This is the single most practical page. Left column is what we should stop saying, "
            "right column is the design-stage replacement. 'Show me the demo' becomes 'talk me "
            "through how you plan to handle'. 'You didn't include X' becomes 'what will you put "
            "in place for X'. 'What accuracy did you get' becomes 'what baseline will you compare "
            "against'. 'This is non-compliant' becomes 'which official entry point will the answer "
            "point to'. Note that the verbatim verification questions from the per-lab decks are "
            "still useful - but only as a second branch, when a group actually has something "
            "running. Read the right-hand column before the session; it takes two minutes.",
            "Here is the chain behind every blueprint that follows."),
    "P04": ("1:00",
            "Four steps. A topic fixes the user, the job and the risk class, but not the "
            "implementation. From that we derive the decisions that must be made before building: "
            "model and why, KB scope and owner, refusal rule, escalation, evaluation baseline, "
            "data boundary. Then best practice tells us what a well-designed agent of this type "
            "specifies, with sources. Finally one forward-looking question lets the group "
            "explain a decision. We never skip from step one to a verdict.",
            "Ten topic archetypes cover all 207 proposals."),
    "P05": ("1:30",
            "One row per archetype, with the number of groups and one design imperative. Two "
            "structural facts matter for staffing. C1, C3 and C5 together are 100 of the 207 "
            "groups - almost half the cohort - so one well-chosen question carries a large part "
            "of a session. C8 has only eight groups, yet it concentrates every hard risk we "
            "found: account authorisation, grades, finances, location data and automatic "
            "sending. Small category does not mean small preparation. The evidence column is "
            "computed from source IDs, not assigned by hand.",
            "Before the individual topics, four baselines that apply to all ten."),
    "P06": ("1:15",
            "Baseline A: enforce the boundary in the mechanism, not in the prompt. This is where "
            "the PNAS trial matters - the same GPT-4 helped practice scores by 48 percent but "
            "left students 17 percent below the control group once the tool was removed, while a "
            "tutor with teacher-designed guardrails gained 127 percent with no harm. For a design "
            "spec that means: absolute wording first in the system prompt, platform-enforced "
            "sequencing, downstream authorisation of every tool call, read-only as the default "
            "tier, and a blast radius decided in advance.",
            "Baseline B is about evidence."),
    "P07": ("1:15",
            "Baseline B: write a grounded-answer contract before you write a prompt. Prescribe "
            "what the agent says when evidence is complete, conflicting, stale, ambiguous or "
            "missing. Every substantive claim points to a passage, a document ID and an effective "
            "date, with a last-checked date and an owning department beside the answer. Every "
            "KB source has an owner and an update trigger. Measure retrieval and generation "
            "separately, make abstention actionable, and freeze a regression set. Notice all of "
            "these are things a group can decide on paper, before any implementation.",
            "Baseline C is the one most likely to be forgotten."),
    "P08": ("1:15",
            "Baseline C: before claiming improvement, decide what the baseline is. A rules-based "
            "sort, the majority class, the same agent with no KB, a plain chatbot. Then 100 to "
            "300 human-labelled cases, split by thread or topic to avoid leakage, a frozen test "
            "set and a pre-registered hypothesis. Measure the action, not the field. Report "
            "should-have-acted and over-permission separately. For teaching agents, schedule a "
            "near- and far-transfer checkpoint with the AI switched off - satisfaction is not a "
            "learning outcome. And plan to publish one failure turn.",
            "Baseline D covers permissions and human oversight."),
    "P09": ("1:15",
            "Baseline D: synthetic data in the demo, never a real student account, and a stated "
            "retention and deletion rule. Give the agent a separately revocable identity, prefer "
            "delegated permissions, and watch for scopes that sound read-only but include send. "
            "Put the approval gate at the tool boundary: with no valid token the backend fails "
            "closed, and approval binds the exact recipient, body and attachments. Auto-approve "
            "low-risk actions so oversight does not become reflex clicking. Log and rehearse "
            "revocation, and split permissions by role.",
            "Now the ten-minute protocol for using all of this."),
    "P10": ("1:15",
            "Nine minutes of dialogue and one minute to hand over - ten minutes includes the "
            "transition. Two must-asks: why this model and configuration for this task, and one "
            "design decision per member, phrased as a plan rather than a completed feature. One "
            "rotating design-stage question from the archetype bank, so 19 groups do not hear the "
            "same sentence. One suggestion, phrased as a suggestion. If a demo exists, you may "
            "use the verbatim verification question from the per-lab deck as a second branch. "
            "No mark, no written record; Week 13 is the assessed Q&A.",
            "From here, one page per topic archetype."),
    "P21": ("1:30",
            "The question bank. Left is the design-stage question for each archetype - these are "
            "the ones to use first, and they work whether or not anything has been built. Right "
            "is the verbatim verification question already printed in the per-lab decks, to use "
            "only if a group volunteers a demo. Keeping both columns is what prevents the two "
            "sets of material from contradicting each other in the room. Print this page; it is "
            "the one staff will actually hold.",
            "A short pre-lab briefing for staff."),
    "P22": ("1:30",
            "Twenty minutes before the lab. Five minutes on what the majority looks like, five on "
            "what a good design explanation sounds like, seven on the boundaries we hold, three "
            "on fallback and wording. Say explicitly that G32, G17, G205 and G98 are illustrations "
            "of topics, not a ranking. The boundaries are the important part: for G126 and G153 "
            "we judge only whether the referral and the official route are designed in. No "
            "professional advice, no drafted crisis wording, no compliance ruling.",
            "Before we finish, the limits of the evidence."),
    "P23": ("1:15",
            "Five caveats, and the first is the whole point of this edition: the input is a "
            "one-paragraph sign-up proposal, not the final submission. Regulations are cited as "
            "design baselines only; Order No. 21 Article 2 excludes education and learning "
            "without sustained emotional interaction and targets public-facing services. The UK "
            "IAA example is a design pattern, not a jurisdiction ruling. Grade C material is a "
            "method hint, never a taught requirement. And the Task Sheet original, the "
            "G204-to-G207 roster discrepancy and the platform file limits quoted in a student "
            "proposal still need confirmation from the course team.",
            "One line to take into the lab."),
    "P24": ("0:45",
            "We read a proposal, not a product. So we do not grade what is not there - we make the "
            "design decision discussable. One topic, one blueprint, one forward-looking question, "
            "one suggestion. Formative only: no mark, no written record, no ranking. Thank you.",
            ""),
}

SHORT_ROUTE = ["P02", "P03", "P05", "P11", "P12", "P13", "P14", "P15",
               "P16", "P17", "P18", "P19", "P20", "P21", "P24"]

CN_NOTE = [
    "本材料的输入是立项时的一行题目 + 一段自由文本描述（207 组；198 组未填有效方向、9 组描述空白、2 组未提交），"
    "不是最终提交的 agent。此前两份以「what they built / gaps / show me the demo」为框架的材料属 v1 评价式口径，"
    "请作为调研存档，不再用于现场。",
    "因此本版不评价、不排序、不做缺口分析。每类选题回答的是：一个设计良好的 agent 应该在设计说明里写清楚什么，"
    "以及现场用哪一句前瞻式提问让学生讲出自己的设计决策。",
    "现场动词纪律：不说「show me the demo」「你没写 X」「哪里会崩」，改说「how will you」「what will you specify」"
    "「which failure mode will you design for」。若学生确有可演示版本，才追加使用分 Lab PPT 里逐字一致的验证问句。",
]
