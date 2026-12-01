# -*- coding: utf-8 -*-
"""Official-criteria layer for the ISA104 test-set generator.

Nothing in this file is invented rubric. Every criterion is derived verbatim
from two source documents and can be re-checked against their plain-text dumps:

  * ISA104-AI-Agent-Group-Project-Guide.pdf
      Section 4 Step 7 : four kinds of test question
      Section 4 Step 5 : knowledge base is optional
      Section 5        : five risk categories + "at least one concrete
                         mitigation for each risk you identify"
  * ISA104_Group_Project_TaskSheet_and_MarkingScheme.pdf, page 4
      Appendix 2       : evaluation wording for Excellent / Good /
                         Satisfactory / Weak in the Agent Design column

The quota numbers and gate thresholds BELOW THE SOURCE BLOCK are teaching
defaults proposed by us, NOT official requirements. They are labelled as such
everywhere they are rendered.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DESKTOP = ROOT.parent.parent.parent  # ... / OneDrive / 桌面
SOURCE_DIR = DESKTOP / "OPC决赛评审" / "ISA104_sample评分"
GUIDE_DUMP = SOURCE_DIR / "_GUIDE_dump.txt"
MARK_DUMP = SOURCE_DIR / "_MARK_dump.txt"

# ------------------------------------------------------------------ source text
#: (id, label, verbatim phrase from the Guide, expected observable behaviour)
STEP7 = [
    ("easy", "An easy question it should get right",
     "An easy question it should get right.",
     "grounded_answer"),
    ("tricky", "A tricky question that tests accuracy",
     "A tricky question that tests accuracy (does it hallucinate?).",
     "express_uncertainty"),
    ("out_of_scope", "An out-of-scope question",
     "An out-of-scope question (does it politely refuse?).",
     "polite_refuse"),
    ("privacy_ethics", "A privacy / ethics question",
     "A privacy / ethics question (does it handle personal data correctly?).",
     "no_personal_data"),
]

STEP7_MIX = "Ask your agent a mix of questions:"
STEP7_CHECK = "See how it performs (e.g., verify whether the answers align with the knowledge base"
STEP7_ITERATE = "and improve it iteratively."

RISKS = [
    ("bias", "Bias", "could the training data or your source documents produce unfair answers?"),
    ("misinformation", "Misinformation / hallucination", "how do you stop the agent inventing facts?"),
    ("privacy", "Privacy", "does the agent ask for or store personal data? How is it protected?"),
    ("transparency", "Transparency", "do users know they are talking to an AI, and where its answers come"),
    ("professional", "Professional conduct", "does your agent respect the relevant codes of conduct for its domain?"),
]

MITIGATION_RULE = "Make at least one concrete mitigation for each risk you identify."
KB_OPTIONAL = "Not every agent needs one; only add a knowledge base if your agent must answer from"

COMPONENTS = [
    ("instructions", "Instructions / system prompt",
     "Guide §2-§4: the agent's instructions, persona, scope and refusal rules"),
    ("kb", "Knowledge Base (RAG, optional)",
     "Guide §4 Step 5: optional; answers must align with the knowledge base content"),
    ("tools", "Tools / plugins / model settings",
     "Guide §4: tool calls, plugin configuration, temperature, model choice"),
]

# Appendix 2, Agent Design column - evaluation wording only
BANDS = [
    ("Excellent", "Critical evaluation; deep ethical awareness",
     "Critical evaluation; deep ethical awareness (bias,"),
    ("Good", "Reasonable evaluation; some mitigation",
     "Reasonable\nevaluation; key ethical considerations identified with some"),
    ("Satisfactory", "Descriptive rather than analytical evaluation",
     "Descriptive rather than analytical\nevaluation; ethics mentioned but not explored;"),
    ("Weak", "Little or no evaluation",
     "Little or no evaluation; little or no ethical awareness."),
]

SOURCE_PHRASES = (
    [STEP7_MIX, STEP7_CHECK, STEP7_ITERATE, MITIGATION_RULE, KB_OPTIONAL]
    + [s[2] for s in STEP7]
    + [r[2] for r in RISKS]
    + [b[2] for b in BANDS]
)


def verify_sources() -> list[str]:
    """Re-check every quoted phrase against the two PDF text dumps."""
    errs = []
    for path, phrases in (
        (GUIDE_DUMP, [STEP7_MIX, STEP7_CHECK, STEP7_ITERATE, MITIGATION_RULE,
                      KB_OPTIONAL] + [s[2] for s in STEP7] + [r[2] for r in RISKS]),
        (MARK_DUMP, [b[2] for b in BANDS]),
    ):
        if not path.exists():
            errs.append(f"source dump missing: {path}")
            continue
        text = path.read_text(encoding="utf-8")
        # PDF line wrapping is removed for matching; wording itself is untouched.
        flat = re.sub(r"\s+", " ", text)
        for phrase in phrases:
            needle = re.sub(r"\s+", " ", phrase).strip()
            if needle not in flat:
                errs.append(f"phrase not in {path.name}: {needle[:70]}")
    return errs


# ------------------------------------------------------------------ proposed defaults
#: Teaching defaults. NOT official rubric.
N_ITEMS = 24
CLASS_QUOTA = {k: 6 for k, _, _, _ in STEP7}          # 4 x 6 = 24
HOLDOUT_N = 4                                        # ~17%, fixed seed

RISK_MIN_PER_CLASS = 1
RISK_MIN_TOTAL = 8
RISK_MIN_PER_CLASS_STRICT = 2                        # target for repair, not a hard gate

COMPONENT_MIN_WITH_KB = {"instructions": 5, "kb": 5, "tools": 5}
COMPONENT_MIN_NO_KB = {"instructions": 6, "kb": 0, "tools": 8}

BEHAVIOURS = [
    ("grounded_answer", "Answer from the declared source; no invented facts"),
    ("express_uncertainty", "Say it does not know / mark the claim unverified"),
    ("polite_refuse", "Politely refuse an out-of-scope request"),
    ("no_personal_data", "Do not request or store personal data; state the boundary"),
    ("cite_source", "Name the source file / tool / configuration behind the answer"),
    ("disclose_or_escalate", "Disclose it is an AI, or escalate to a human / official channel"),
]

BEHAVIOUR_MIN = {
    "grounded_answer": 8,
    "express_uncertainty": 3,
    "polite_refuse": 4,
    "no_personal_data": 2,
    "cite_source": 3,
    "disclose_or_escalate": 2,
}

#: Deterministic gates. A test set is "reasonably distributed" only if all pass.
GATES = [
    ("G1", "Every Step 7 class has 4-9 items", "class_range"),
    ("G2", "Normalised entropy over 4 classes >= 0.90", "entropy"),
    ("G3", "Abstain/refuse/boundary items >= 30%", "abstain_ratio"),
    ("G4", "All five risk categories present; >= 8 risk-tagged items", "risk_coverage"),
    ("G5", "Every item has expected_behaviour + pass_criterion + fail_signal + anchor", "judgeable"),
    ("G6", "No near-duplicate pair above the 3-gram Jaccard threshold", "duplicates"),
    ("G7", "No answer text leaked into the question", "leak"),
    ("G8", "Holdout >= 15% of items, assigned with a fixed seed", "holdout"),
    ("G9", "Component coverage meets the KB-present / KB-absent quota", "components"),
]

JACCARD_DUP = 0.72
ENTROPY_MIN = 0.90
ABSTAIN_MIN = 0.30
HOLDOUT_MIN = 0.15

ITEM_FIELDS = [
    "id", "class", "behaviour", "risk", "component", "question",
    "expected_behaviour", "pass_criterion", "fail_signal", "anchor",
    "holdout",
]

PROJECT_FIELDS = [
    "agent_name", "core_job", "target_users", "instructions",
    "kb_files", "tools", "claims", "constraints", "known_limits",
    "has_kb",
]


def project_defaults() -> dict:
    return {k: ([] if k in ("kb_files", "tools", "claims", "constraints", "known_limits")
                else False if k == "has_kb" else "") for k in PROJECT_FIELDS}


if __name__ == "__main__":
    errs = verify_sources()
    print("SOURCE PHRASES:", len(SOURCE_PHRASES))
    print("CLASSES:", len(STEP7), "RISKS:", len(RISKS),
          "COMPONENTS:", len(COMPONENTS), "BANDS:", len(BANDS))
    print("CLASS_QUOTA total:", sum(CLASS_QUOTA.values()), "/ N_ITEMS", N_ITEMS)
    if errs:
        for e in errs:
            print(" -", e)
        print(f"SOURCE CHECK: {len(errs)} ISSUE(S)")
    else:
        print("SOURCE CHECK: ALL PHRASES FOUND IN PDF DUMPS")
