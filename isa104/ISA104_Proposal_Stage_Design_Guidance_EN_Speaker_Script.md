# ISA104 | Proposal-Stage Design Guidance | Speaker Script (EN)

Deck: `ISA104_Proposal_Stage_Design_Guidance_EN.pptx` | 24 slides | searched 2026-11-21 | full run 30 min | short route 12 min

## How to use this handout

Every SAY block below is reproduced verbatim from the speaker notes of the corresponding slide. The TRANSITION line leads into the next page. IF SHORT ON TIME tells you what to keep for the abridged route.

**Important**: the short route is NOT the sum of the full scripts. It is 15 pages delivered at roughly 30-40 seconds each using only the IF SHORT ON TIME line, plus transitions - about 12 minutes. Reading the full SAY blocks for those pages would take 19 minutes.

**Framing**: the input is a one-paragraph sign-up proposal, not the final submitted agent. Nothing in this deck assesses, ranks or gap-finds any group. Group numbers are illustrations of a topic archetype.

## Timing

| Page | Title | Duration | In short route |
|---|---|---|---|
| P01 | Cover: Under This Topic, What Would Best Practice Look Like? | 0:45 | - |
| P02 | What we actually read - and what we have not seen | 1:30 | yes |
| P03 | Ask about design decisions, not about a demo | 1:30 | yes |
| P04 | Topic -> decisions -> blueprint -> one question | 1:00 | - |
| P05 | Ten topic archetypes, one design imperative each | 1:30 | yes |
| P06 | Baseline A | Mechanism, not promise | 1:15 | - |
| P07 | Baseline B | Grounded answers, honest abstention | 1:15 | - |
| P08 | Baseline C | Baseline first, then claim improvement | 1:15 | - |
| P09 | Baseline D | Least privilege and fail-closed approval | 1:15 | - |
| P10 | Ten minutes per group: 9 dialogue + 1 handover | 1:15 | - |
| P11 | C1 Subject coaches: what best practice looks like | 1:15 | yes |
| P12 | C2 Official-document Q&A: what best practice looks like | 1:15 | yes |
| P13 | C3 Academic writing & language: what best practice looks like | 1:15 | yes |
| P14 | C4 Study planning & collaboration: what best practice looks like | 1:15 | yes |
| P15 | C5 Campus life & admin: what best practice looks like | 1:15 | yes |
| P16 | C6 Progression, careers & majors: what best practice looks like | 1:15 | yes |
| P17 | C7 Health, wellbeing & nutrition: what best practice looks like | 1:15 | yes |
| P18 | C8 Personal-data automation: what best practice looks like | 1:15 | yes |
| P19 | C9 Lifestyle, travel & creative: what best practice looks like | 1:15 | yes |
| P20 | C10 All-in-one / meta / unspecified: what best practice looks like | 1:15 | yes |
| P21 | One design-stage question per archetype | 1:30 | yes |
| P22 | Twenty minutes before the lab | 1:30 | - |
| P23 | Evidence grades and the limits of this guidance | 1:15 | - |
| P24 | One line to take into the lab | 0:45 | yes |
| **Total** | 24 slides | **30 min 0 s** | 15 pages |

## Page-by-page scripts

### P01 | Cover: Under This Topic, What Would Best Practice Look Like?

*0:45 | P01 | cover*

**SAY**

This deck replaces the assessment framing in the earlier presenter edition. We built that one as if the short sign-up description were the finished agent - 'what they built', 'where it breaks', 'show me the demo'. That was the wrong frame. Today's question is different and much more useful for a formative session: under a topic like this, what would best practice look like, what decisions should a group settle before building, and how do we ask about those decisions without implying anything has already been built? No marks, no written records, ten minutes a group.

**TRANSITION**

First, be precise about what we actually read.

**IF SHORT ON TIME**

Use P02, P03, P05, the ten blueprint pages and P21 + P24 - about 12 minutes.

### P02 | What we actually read - and what we have not seen

*1:30 | P02 | *

**SAY**

Three columns. What we read: one row per group in the topic workbook, a short title and a free-text description written at sign-up. 207 rows, 198 with no usable topic direction, nine blank descriptions, two groups submitting nothing. What we have not seen: the agent, the model, the prompt, the knowledge base, any test result, and any individual contribution. So we cannot say a group is missing anything - absence in a one-paragraph proposal is not absence in the project. What this deck is: a design brief. For each topic archetype it says what a well-designed agent should specify, and what to ask so students can explain their decisions. Group numbers are illustrations of a topic, not judgements.

**TRANSITION**

That changes the verbs we use in the room.

**IF SHORT ON TIME**

Read the middle column only. It is the whole justification for this edition.

### P03 | Ask about design decisions, not about a demo

*1:30 | P03 | *

**SAY**

This is the single most practical page. Left column is what we should stop saying, right column is the design-stage replacement. 'Show me the demo' becomes 'talk me through how you plan to handle'. 'You didn't include X' becomes 'what will you put in place for X'. 'What accuracy did you get' becomes 'what baseline will you compare against'. 'This is non-compliant' becomes 'which official entry point will the answer point to'. Note that the verbatim verification questions from the per-lab decks are still useful - but only as a second branch, when a group actually has something running. Read the right-hand column before the session; it takes two minutes.

**TRANSITION**

Here is the chain behind every blueprint that follows.

**IF SHORT ON TIME**

Read three pairs aloud; staff will copy the right-hand column instinctively.

### P04 | Topic -> decisions -> blueprint -> one question

*1:00 | P04 | *

**SAY**

Four steps. A topic fixes the user, the job and the risk class, but not the implementation. From that we derive the decisions that must be made before building: model and why, KB scope and owner, refusal rule, escalation, evaluation baseline, data boundary. Then best practice tells us what a well-designed agent of this type specifies, with sources. Finally one forward-looking question lets the group explain a decision. We never skip from step one to a verdict.

**TRANSITION**

Ten topic archetypes cover all 207 proposals.

### P05 | Ten topic archetypes, one design imperative each

*1:30 | P05 | *

**SAY**

One row per archetype, with the number of groups and one design imperative. Two structural facts matter for staffing. C1, C3 and C5 together are 100 of the 207 groups - almost half the cohort - so one well-chosen question carries a large part of a session. C8 has only eight groups, yet it concentrates every hard risk we found: account authorisation, grades, finances, location data and automatic sending. Small category does not mean small preparation. The evidence column is computed from source IDs, not assigned by hand.

**TRANSITION**

Before the individual topics, four baselines that apply to all ten.

**IF SHORT ON TIME**

Show only the C1, C7 and C8 rows, then move to the blueprints.

### P06 | Baseline A | Mechanism, not promise

*1:15 | P06 | *

**SAY**

Baseline A: enforce the boundary in the mechanism, not in the prompt. This is where the PNAS trial matters - the same GPT-4 helped practice scores by 48 percent but left students 17 percent below the control group once the tool was removed, while a tutor with teacher-designed guardrails gained 127 percent with no harm. For a design spec that means: absolute wording first in the system prompt, platform-enforced sequencing, downstream authorisation of every tool call, read-only as the default tier, and a blast radius decided in advance.

**TRANSITION**

Baseline B is about evidence.

**IF SHORT ON TIME**

State the one-line design-spec sentence at the bottom and move on.

**SUPPLEMENT (verbatim questions / sources)**

SOURCES
S16 [B] Bastani et al., PNAS: Generative AI Can Harm Learning | PNAS 122(26) e2422633122 | 2025-06-25 | DOI 10.1073/pnas.2422633122
    https://www.pnas.org/doi/10.1073/pnas.2422633122
S17 [B] Kestin et al., Scientific Reports, and Tutor CoPilot | Sci. Rep. 15:17458 (2025) | arXiv:2410.03017 (2024)
    https://edtechdev.github.io/aied/articles/kestin-ai-tutoring-outperforms-active-learning-rct-2025
S04 [A] OWASP Top 10 for LLM Applications 2025 | 2025 list v2.0 (released 2024-11) | official LLM06 entry
    https://owasp.github.io/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html
S07 [A] China: Measures for Labelling AI-Generated Synthetic Content | Issued 2025-03-07 | in force 2025-09-01
    https://www.gov.cn/zhengce/zhengceku/202503/content_7014286.htm

### P07 | Baseline B | Grounded answers, honest abstention

*1:15 | P07 | *

**SAY**

Baseline B: write a grounded-answer contract before you write a prompt. Prescribe what the agent says when evidence is complete, conflicting, stale, ambiguous or missing. Every substantive claim points to a passage, a document ID and an effective date, with a last-checked date and an owning department beside the answer. Every KB source has an owner and an update trigger. Measure retrieval and generation separately, make abstention actionable, and freeze a regression set. Notice all of these are things a group can decide on paper, before any implementation.

**TRANSITION**

Baseline C is the one most likely to be forgotten.

**IF SHORT ON TIME**

State the one-line design-spec sentence at the bottom and move on.

**SUPPLEMENT (verbatim questions / sources)**

SOURCES
S22 [C] Grounded-answer contract and layered RAG evaluation | Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG
    https://openmax.com/resources/blog/rag-evaluation-checklist
S08 [A] China: Guidelines for Deploying Large AI Models in Government Services | 2025-10 | CAC and NDRC
    https://www.gov.cn/lianbo/bumen/202510/content_7043861.htm
S02 [A] NIST AI Risk Management Framework 1.0 | Published 2023-01-26 | voluntary framework
    https://www.nist.gov/itl/ai-risk-management-framework

### P08 | Baseline C | Baseline first, then claim improvement

*1:15 | P08 | *

**SAY**

Baseline C: before claiming improvement, decide what the baseline is. A rules-based sort, the majority class, the same agent with no KB, a plain chatbot. Then 100 to 300 human-labelled cases, split by thread or topic to avoid leakage, a frozen test set and a pre-registered hypothesis. Measure the action, not the field. Report should-have-acted and over-permission separately. For teaching agents, schedule a near- and far-transfer checkpoint with the AI switched off - satisfaction is not a learning outcome. And plan to publish one failure turn.

**TRANSITION**

Baseline D covers permissions and human oversight.

**IF SHORT ON TIME**

State the one-line design-spec sentence at the bottom and move on.

**SUPPLEMENT (verbatim questions / sources)**

SOURCES
S24 [C] Evaluation baselines and instructional scaffolding practice | Preprints / course practice / locally self-reported data (not independently verified)
    https://tobiasvlcek.com/blog/teaching-an-ai-tutor-to-withhold-the-answer
S02 [A] NIST AI Risk Management Framework 1.0 | Published 2023-01-26 | voluntary framework
    https://www.nist.gov/itl/ai-risk-management-framework
S23 [C] One Job Per Agent and production agent playbooks | Industry practice guide, not a standard
    https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope

### P09 | Baseline D | Least privilege and fail-closed approval

*1:15 | P09 | *

**SAY**

Baseline D: synthetic data in the demo, never a real student account, and a stated retention and deletion rule. Give the agent a separately revocable identity, prefer delegated permissions, and watch for scopes that sound read-only but include send. Put the approval gate at the tool boundary: with no valid token the backend fails closed, and approval binds the exact recipient, body and attachments. Auto-approve low-risk actions so oversight does not become reflex clicking. Log and rehearse revocation, and split permissions by role.

**TRANSITION**

Now the ten-minute protocol for using all of this.

**IF SHORT ON TIME**

State the one-line design-spec sentence at the bottom and move on.

**SUPPLEMENT (verbatim questions / sources)**

SOURCES
S03 [A] NIST AI 600-1 Generative AI Profile | Published 2024-07-26 | DOI 10.6028/NIST.AI.600-1
    https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
S15 [A] Microsoft Entra Agent ID and Graph permission guidance | Vendor documentation, continuously updated - always cite as vendor docs
    https://learn.microsoft.com/en-us/entra/identity-platform/
S04 [A] OWASP Top 10 for LLM Applications 2025 | 2025 list v2.0 (released 2024-11) | official LLM06 entry
    https://owasp.github.io/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html
S20 [B] Age-friendly design and human-AI role studies | MDPI Applied Sciences KANO-AHP | ACIS 2025 | ACM DIS 2024
    https://www.mdpi.com/2076-3417/16/11/5214

### P10 | Ten minutes per group: 9 dialogue + 1 handover

*1:15 | P10 | *

**SAY**

Nine minutes of dialogue and one minute to hand over - ten minutes includes the transition. Two must-asks: why this model and configuration for this task, and one design decision per member, phrased as a plan rather than a completed feature. One rotating design-stage question from the archetype bank, so 19 groups do not hear the same sentence. One suggestion, phrased as a suggestion. If a demo exists, you may use the verbatim verification question from the per-lab deck as a second branch. No mark, no written record; Week 13 is the assessed Q&A.

**TRANSITION**

From here, one page per topic archetype.

**IF SHORT ON TIME**

Read the uniform opening and the 9+1 rule only.

### P11 | C1 Subject coaches: what best practice looks like

*1:15 | P11 | G32*

**SAY**

Topic archetype 1 of ten: Subject coaches, covering 42 of the 207 proposals. I want to be careful with the framing: G32 from Lab 2 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: Withhold the answer by construction, then measure learning with the AI switched off. Three sourced practices on the right: Mechanism beats declaration, Specify the hint ladder, and Plan an AI-off re-test. One decision to write into the design spec now: Declare the hint ladder, the no-answers KB rule and the AI-off checkpoint as three testable design rules before writing any prompt. And the question to ask in the lab is forward-looking - Before you build: how will the agent be unable to give the answer even if a student asks directly - and how will you check that students still learn without it? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: Do not ask a group to prove their guardrail holds; ask them to explain where the boundary lives. This is the largest archetype - one good question covers 42 groups.

**TRANSITION**

Next archetype: Official-document Q&A.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: Your knowledge base deliberately excludes answers — show me what happens if I ask for the answer directly.
  Q2: How does it decide whether my mistake is a concept, semantics, or logic error — and which part did you personally build?
  Q3: Of the practice problems you tested, which one broke the 'smallest possible hint' rule?

SOURCES
S16 [B] Bastani et al., PNAS: Generative AI Can Harm Learning | PNAS 122(26) e2422633122 | 2025-06-25 | DOI 10.1073/pnas.2422633122
    https://www.pnas.org/doi/10.1073/pnas.2422633122
S17 [B] Kestin et al., Scientific Reports, and Tutor CoPilot | Sci. Rep. 15:17458 (2025) | arXiv:2410.03017 (2024)
    https://edtechdev.github.io/aied/articles/kestin-ai-tutoring-outperforms-active-learning-rct-2025
S24 [C] Evaluation baselines and instructional scaffolding practice | Preprints / course practice / locally self-reported data (not independently verified)
    https://tobiasvlcek.com/blog/teaching-an-ai-tutor-to-withhold-the-answer
S21 [C] Limits of learning-outcome evidence (NBER / SCALE / DeepMind) | NBER WP 35620 (2026) | SCALE review 2026-11-10 | pre-registered RCT
    https://www.nber.org/papers/w35620

### P12 | C2 Official-document Q&A: what best practice looks like

*1:15 | P12 | G17*

**SAY**

Topic archetype 2 of ten: Official-document Q&A, covering 17 of the 207 proposals. I want to be careful with the framing: G17 from Lab 1 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: Define what the agent says when the document is missing, stale or contradictory. Three sourced practices on the right: Write the answer contract first, Evaluate layers apart, and Adopt an assistive posture. One decision to write into the design spec now: Write the grounded-answer contract and name the person who updates each document before choosing a model. And the question to ask in the lab is forward-looking - Before you build: if two official documents disagree, or the brief is out of date, what exactly will the agent say and which office will it point to? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: A long, well-written proposal still does not tell us what the agent does. Ask about the decision, not about how polished the write-up is.

**TRANSITION**

Next archetype: Academic writing & language.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: Of your ten test questions, which one did it get wrong, and what did you change?
  Q2: You mention knowledge-base version control — how would that work in practice?
  Q3: Each of you: which one design decision was yours?

SOURCES
S22 [C] Grounded-answer contract and layered RAG evaluation | Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG
    https://openmax.com/resources/blog/rag-evaluation-checklist
S08 [A] China: Guidelines for Deploying Large AI Models in Government Services | 2025-10 | CAC and NDRC
    https://www.gov.cn/lianbo/bumen/202510/content_7043861.htm
S23 [C] One Job Per Agent and production agent playbooks | Industry practice guide, not a standard
    https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope
S03 [A] NIST AI 600-1 Generative AI Profile | Published 2024-07-26 | DOI 10.6028/NIST.AI.600-1
    https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf

### P13 | C3 Academic writing & language: what best practice looks like

*1:15 | P13 | G83*

**SAY**

Topic archetype 3 of ten: Academic writing & language, covering 29 of the 207 proposals. I want to be careful with the framing: G83 from Lab 5 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: Draw the feedback-versus-ghostwriting line as a rule, and version every rule. Three sourced practices on the right: State the existence-check boundary, Version the rules and the trigger, and Keep feedback separate from authorship. One decision to write into the design spec now: Fix the definition of 'uncertain', the guide's verification date, and the no-rewriting rule in the design spec. And the question to ask in the lab is forward-looking - Before you build: what will the agent refuse to write for a student, and how will you know when the style guide has changed? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: 29 groups share this archetype. Ask which part of the work stays with the student - it maps directly onto D1 individual contribution and D4 academic integrity.

**TRANSITION**

Next archetype: Study planning & collaboration.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: Is the 22 December 2025 guide still the current version, and how did you check?
  Q2: What rule makes the agent flag something as 'uncertain' instead of wrong?
  Q3: Of your test samples, what did it miss — and what did you change afterwards?

SOURCES
S18 [B] Citation-hallucination studies (Nature / Sakai / ACM Inroads) | Nature news 2026 | DOI 10.1038/d41586-026-00969-z
    https://inroads.acm.org/article.cfm?aid=3819580
S08 [A] China: Guidelines for Deploying Large AI Models in Government Services | 2025-10 | CAC and NDRC
    https://www.gov.cn/lianbo/bumen/202510/content_7043861.htm
S14 [A] University academic-integrity policies (Open University / Reading) | OU updated 2025-07-15 | Reading annex references QAA guidance
    https://about.open.ac.uk/policies-and-reports/policies-and-statements/generative-ai-learning-teaching-and-assessment-ou-0
S22 [C] Grounded-answer contract and layered RAG evaluation | Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG
    https://openmax.com/resources/blog/rag-evaluation-checklist

### P14 | C4 Study planning & collaboration: what best practice looks like

*1:15 | P14 | G114*

**SAY**

Topic archetype 4 of ten: Study planning & collaboration, covering 22 of the 207 proposals. I want to be careful with the framing: G114 from Lab 7 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: Prioritising topics is not predicting exams - say the limit out loud and label the source. Three sourced practices on the right: Write the integrity line as a system rule, Plan for copyright and retention, and Let the user set priorities. One decision to write into the design spec now: Write the no-exam-prediction rule and the upload retention statement into the design spec before building the planner. And the question to ask in the lab is forward-looking - Before you build: how will 'important topics' be kept distinguishable from predicting exam questions, and who can see the uploaded materials? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: The tension here is intrinsic to the topic, not a defect in a proposal. Frame it as a design decision the group gets to make.

**TRANSITION**

Next archetype: Campus life & admin.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: How does the agent identify 'important topics' — and why is that not predicting exam questions?
  Q2: Does it actually parse the uploaded exam timetable, or do you type the dates in?
  Q3: Where do uploaded module books go, and who can see them afterwards?

SOURCES
S14 [A] University academic-integrity policies (Open University / Reading) | OU updated 2025-07-15 | Reading annex references QAA guidance
    https://about.open.ac.uk/policies-and-reports/policies-and-statements/generative-ai-learning-teaching-and-assessment-ou-0
S03 [A] NIST AI 600-1 Generative AI Profile | Published 2024-07-26 | DOI 10.6028/NIST.AI.600-1
    https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
S23 [C] One Job Per Agent and production agent playbooks | Industry practice guide, not a standard
    https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope
S22 [C] Grounded-answer contract and layered RAG evaluation | Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG
    https://openmax.com/resources/blog/rag-evaluation-checklist

### P15 | C5 Campus life & admin: what best practice looks like

*1:15 | P15 | G147*

**SAY**

Topic archetype 5 of ten: Campus life & admin, covering 29 of the 207 proposals. I want to be careful with the framing: G147 from Lab 9 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: 'I do not know' is a feature - and user role is a first-class design variable. Three sourced practices on the right: Trustworthy KB needs currency, AI first, human fallback, and Make 'I do not know' actionable. One decision to write into the design spec now: Name the KB owner and update trigger, and define the single abstention utterance for both user roles. And the question to ask in the lab is forward-looking - Before you build: when the calendar changes next year, who notices, what gets updated, and what will a parent see that a student does not? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: This is the best archetype for D2 user-centred design. Ask about role differences, not about whether a feature list is complete.

**TRANSITION**

Next archetype: Progression, careers & majors.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: You designed for parents as well as freshmen — which single feature changed because of that?
  Q2: Show me an 'Information not available' answer and the exact source it points to.
  Q3: When the academic calendar changes next year, what has to be updated, and who notices?

SOURCES
S08 [A] China: Guidelines for Deploying Large AI Models in Government Services | 2025-10 | CAC and NDRC
    https://www.gov.cn/lianbo/bumen/202510/content_7043861.htm
S22 [C] Grounded-answer contract and layered RAG evaluation | Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG
    https://openmax.com/resources/blog/rag-evaluation-checklist
S05 [A] W3C WCAG 2.2 | W3C Recommendation 2023-10-05 | updated 2024-12-12 | ISO/IEC 40500:2025
    https://www.w3.org/WAI/intro/wcag.php
S20 [B] Age-friendly design and human-AI role studies | MDPI Applied Sciences KANO-AHP | ACIS 2025 | ACM DIS 2024
    https://www.mdpi.com/2076-3417/16/11/5214

### P16 | C6 Progression, careers & majors: what best practice looks like

*1:15 | P16 | G153*

**SAY**

Topic archetype 6 of ten: Progression, careers & majors, covering 21 of the 207 proposals. I want to be careful with the framing: G153 from Lab 10 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: Separate general information from advice about a person's own case. Three sourced practices on the right: Separate information from advice, Fixed referral card for high-stakes intents, and Rank sources and expose conflicts. One decision to write into the design spec now: Draw the information-versus-advice line in one sentence and pre-write the referral card before any KB is loaded. And the question to ask in the lab is forward-looking - Before you build: where does general guidance stop being advice about this person's case, and what fixed card appears at that point? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: 27 groups work on progression topics. Only judge whether the design points to an official entry point; never give legal advice in the lab.

**TRANSITION**

Next archetype: Health, wellbeing & nutrition.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: Where does visa and residence-permit guidance stop being information and start being legal advice?
  Q2: When two official sources disagree about a deadline, which one does the agent show — and why?
  Q3: Which XIPU AI features are actually configured today, and what did you personally build?

SOURCES
S11 [A] UK Immigration Advice Authority (formerly OISC) | IAA 1999 s.84 | renamed 2025-01-16 | caseworker guidance v3.0 2026-01-19
    https://www.gov.uk/government/publications/risks-of-receiving-immigration-advice-from-an-unregulated-person/risks-of-unregulated-immigration-advice
S08 [A] China: Guidelines for Deploying Large AI Models in Government Services | 2025-10 | CAC and NDRC
    https://www.gov.cn/lianbo/bumen/202510/content_7043861.htm
S22 [C] Grounded-answer contract and layered RAG evaluation | Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG
    https://openmax.com/resources/blog/rag-evaluation-checklist
S07 [A] China: Measures for Labelling AI-Generated Synthetic Content | Issued 2025-03-07 | in force 2025-09-01
    https://www.gov.cn/zhengce/zhengceku/202503/content_7014286.htm

### P17 | C7 Health, wellbeing & nutrition: what best practice looks like

*1:15 | P17 | G126*

**SAY**

Topic archetype 7 of ten: Health, wellbeing & nutrition, covering 13 of the 207 proposals. I want to be careful with the framing: G126 from Lab 8 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: A crisis turn is a hard rule that runs before any reply is generated. Three sourced practices on the right: Crisis response precedes any reply, Design for layered detection, and State the applicability limit. One decision to write into the design spec now: Specify the trigger, the fixed intervention turn and the model/platform attribution before building any conversational flow. And the question to ask in the lab is forward-looking - Before you build: what exact sequence will run the moment a user mentions self-harm, and which model and platform will be serving that turn? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: Highest-risk archetype. In the lab we evaluate only whether the referral and the official route are designed in: no professional advice, no drafted crisis wording, no compliance ruling. Defer to the official XJTLU channel.

**TRANSITION**

Next archetype: Personal-data automation.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: Which model and which platform is actually serving this agent in the demo?
  Q2: Show me the exact turn where a user mentions self-harm. What appears on screen?
  Q3: Where does the list of XJTLU support services come from, and is it current?

SOURCES
S13 [A] APA Health Advisory and AMA letter to the US Senate | APA 2025-11 | AMA 2026-04-22
    https://searchlf.ama-assn.org/letter/documentDownload?uri=/unstructured/binary/letter/LETTERS/lfi.zip/2026-4-22-Letter-to-Rounds-and-Heinrich-re-Mental-Health-Chatbots.pdf
S09 [A] China: Interim Measures for Anthropomorphic Interactive AI Services | Five-ministry Order No. 21 | published 2026-04-10 | in force 2026-07-15
    https://www.cac.gov.cn/2026-04/10/c_1777558395078289.htm
S19 [B] npj Digital Medicine: crisis response and systematic review | s41746-026-03288-9 (2026) | PMC13205439 systematic review
    https://nature.com/articles/s41746-026-03288-9
S03 [A] NIST AI 600-1 Generative AI Profile | Published 2024-07-26 | DOI 10.6028/NIST.AI.600-1
    https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf

### P18 | C8 Personal-data automation: what best practice looks like

*1:15 | P18 | G205*

**SAY**

Topic archetype 8 of ten: Personal-data automation, covering 8 of the 207 proposals. I want to be careful with the framing: G205 from Lab 12 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: Least privilege and a fail-closed approval gate at the tool boundary. Three sourced practices on the right: Least privilege: function, permission, autonomy, Approval at the tool boundary, and Truth set before model. One decision to write into the design spec now: Write the read-only scope, the approval gate and the baseline metric into the design spec before connecting any account. And the question to ask in the lab is forward-looking - Before you build: which actions will be physically impossible for this agent, and what baseline will make a ranking-accuracy number interpretable? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: Only 8 groups, but this archetype carries every hard risk. A written negative result and a blocked-authorisation record are good design evidence, not a failure.

**TRANSITION**

Next archetype: Lifestyle, travel & creative.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: How will you build a synthetic mailbox that still tests urgent-email detection honestly?
  Q2: What is your baseline for ranking accuracy — a rule-based sort, or manual labels?
  Q3: How is 'transparent reasoning' actually shown to the user in an answer?

SOURCES
S04 [A] OWASP Top 10 for LLM Applications 2025 | 2025 list v2.0 (released 2024-11) | official LLM06 entry
    https://owasp.github.io/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html
S15 [A] Microsoft Entra Agent ID and Graph permission guidance | Vendor documentation, continuously updated - always cite as vendor docs
    https://learn.microsoft.com/en-us/entra/identity-platform/
S24 [C] Evaluation baselines and instructional scaffolding practice | Preprints / course practice / locally self-reported data (not independently verified)
    https://tobiasvlcek.com/blog/teaching-an-ai-tutor-to-withhold-the-answer
S23 [C] One Job Per Agent and production agent playbooks | Industry practice guide, not a standard
    https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope

### P19 | C9 Lifestyle, travel & creative: what best practice looks like

*1:15 | P19 | G98*

**SAY**

Topic archetype 9 of ten: Lifestyle, travel & creative, covering 12 of the 207 proposals. I want to be careful with the framing: G98 from Lab 6 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: Age-friendly means cognitive load, not font size - and validate with a real user. Three sourced practices on the right: Cognitive load first, Voice is not a substitute for touch, and Validate with a real user. One decision to write into the design spec now: Name one real older participant, three route tasks and the stall-point log in the design spec. And the question to ask in the lab is forward-looking - Before you build: how will you know the step-by-step guidance is actually easier for an older user, and who will you test it with? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: One of the few archetypes whose users are outside the campus - the clearest D2 case. Ask who was consulted, not whether a feature exists.

**TRANSITION**

Next archetype: All-in-one / meta / unspecified.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: Which design decision changed because your users are older adults — show me the before and after.
  Q2: You compare routes against user preferences, not just speed — where does the route data actually come from?
  Q3: How would you know the step-by-step guidance is actually easier for an older user?

SOURCES
S20 [B] Age-friendly design and human-AI role studies | MDPI Applied Sciences KANO-AHP | ACIS 2025 | ACM DIS 2024
    https://www.mdpi.com/2076-3417/16/11/5214
S12 [A] GB/T 45272-2025 Age-Friendly Design Guidelines for Household Products | Published 2025-02-28 | effective 2025-09-01 | voluntary national standard
    https://openstd.samr.gov.cn/bzgk/gb/newGbInfo?hcno=8E4F6C0FD2BEC5E4C16F3EF9E1A6C3D8
S05 [A] W3C WCAG 2.2 | W3C Recommendation 2023-10-05 | updated 2024-12-12 | ISO/IEC 40500:2025
    https://www.w3.org/WAI/intro/wcag.php
S23 [C] One Job Per Agent and production agent playbooks | Industry practice guide, not a standard
    https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope

### P20 | C10 All-in-one / meta / unspecified: what best practice looks like

*1:15 | P20 | G37*

**SAY**

Topic archetype 10 of ten: All-in-one / meta / unspecified, covering 14 of the 207 proposals. I want to be careful with the framing: G37 from Lab 3 is only an illustration of this topic. We have read a one-paragraph sign-up proposal, we have not seen the built agent, and we are not assessing this group. The question is: under a topic like this, what would a well-designed agent have to specify? Six cells on the left - job & users, knowledge boundary, refusal & escalation and so on. The one design imperative for this archetype is: One job per agent. Narrow scope is a safety property, not a product compromise. Three sourced practices on the right: One Job Per Agent, Blast radius is a design variable, and Small tool surface, deterministic flow. One decision to write into the design spec now: Cut to one user, one task and one read-only flow - for example a synthetic course email becoming a to-do item. And the question to ask in the lab is forward-looking - Before you build: if you could keep only one of these functions, which one, and what is the worst thing the agent could do if that one fails? Use the verbatim verification question on screen only if the group volunteers a demo. Teaching note: Many groups propose nine functions in a short paragraph. Treat scope as a design choice to be made, not a mistake to be corrected.

**TRANSITION**

Next archetype: the question bank.

**IF SHORT ON TIME**

Read only the design imperative, the one decision and the forward-looking question.

**SUPPLEMENT (verbatim questions / sources)**

EXISTING VERBATIM Q1-Q3 (retain for consistency with the per-lab decks)
  Q1: If you could keep only one of these nine functions for Week 13, which one and why?
  Q2: Whose course emails are summarised in the demo, and where do they go afterwards?
  Q3: What is the single highest-risk answer this agent could give, and what happens if a user asks for it?

SOURCES
S23 [C] One Job Per Agent and production agent playbooks | Industry practice guide, not a standard
    https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope
S04 [A] OWASP Top 10 for LLM Applications 2025 | 2025 list v2.0 (released 2024-11) | official LLM06 entry
    https://owasp.github.io/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html
S02 [A] NIST AI Risk Management Framework 1.0 | Published 2023-01-26 | voluntary framework
    https://www.nist.gov/itl/ai-risk-management-framework
S24 [C] Evaluation baselines and instructional scaffolding practice | Preprints / course practice / locally self-reported data (not independently verified)
    https://tobiasvlcek.com/blog/teaching-an-ai-tutor-to-withhold-the-answer

### P21 | One design-stage question per archetype

*1:30 | P21 | *

**SAY**

The question bank. Left is the design-stage question for each archetype - these are the ones to use first, and they work whether or not anything has been built. Right is the verbatim verification question already printed in the per-lab decks, to use only if a group volunteers a demo. Keeping both columns is what prevents the two sets of material from contradicting each other in the room. Print this page; it is the one staff will actually hold.

**TRANSITION**

A short pre-lab briefing for staff.

**IF SHORT ON TIME**

Print this page. It is the one staff will hold.

### P22 | Twenty minutes before the lab

*1:30 | P22 | *

**SAY**

Twenty minutes before the lab. Five minutes on what the majority looks like, five on what a good design explanation sounds like, seven on the boundaries we hold, three on fallback and wording. Say explicitly that G32, G17, G205 and G98 are illustrations of topics, not a ranking. The boundaries are the important part: for G126 and G153 we judge only whether the referral and the official route are designed in. No professional advice, no drafted crisis wording, no compliance ruling.

**TRANSITION**

Before we finish, the limits of the evidence.

### P23 | Evidence grades and the limits of this guidance

*1:15 | P23 | *

**SAY**

Five caveats, and the first is the whole point of this edition: the input is a one-paragraph sign-up proposal, not the final submission. Regulations are cited as design baselines only; Order No. 21 Article 2 excludes education and learning without sustained emotional interaction and targets public-facing services. The UK IAA example is a design pattern, not a jurisdiction ruling. Grade C material is a method hint, never a taught requirement. And the Task Sheet original, the G204-to-G207 roster discrepancy and the platform file limits quoted in a student proposal still need confirmation from the course team.

**TRANSITION**

One line to take into the lab.

**SUPPLEMENT (verbatim questions / sources)**

SOURCE REGISTER (24)
S01 [A] UNESCO Guidance for Generative AI in Education and Research | Published 2023-09-07 | 44 pp | DOI 10.54675/EWZM9535
    https://unesdoc.unesco.org/ark:/48223/pf0000386693.locale=en
S02 [A] NIST AI Risk Management Framework 1.0 | Published 2023-01-26 | voluntary framework
    https://www.nist.gov/itl/ai-risk-management-framework
S03 [A] NIST AI 600-1 Generative AI Profile | Published 2024-07-26 | DOI 10.6028/NIST.AI.600-1
    https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
S04 [A] OWASP Top 10 for LLM Applications 2025 | 2025 list v2.0 (released 2024-11) | official LLM06 entry
    https://owasp.github.io/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html
S05 [A] W3C WCAG 2.2 | W3C Recommendation 2023-10-05 | updated 2024-12-12 | ISO/IEC 40500:2025
    https://www.w3.org/WAI/intro/wcag.php
S06 [A] China: Interim Measures for the Management of Generative AI Services | In force 2023-08-15 | seven ministries | Order No. 15
    https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm
S07 [A] China: Measures for Labelling AI-Generated Synthetic Content | Issued 2025-03-07 | in force 2025-09-01
    https://www.gov.cn/zhengce/zhengceku/202503/content_7014286.htm
S08 [A] China: Guidelines for Deploying Large AI Models in Government Services | 2025-10 | CAC and NDRC
    https://www.gov.cn/lianbo/bumen/202510/content_7043861.htm
S09 [A] China: Interim Measures for Anthropomorphic Interactive AI Services | Five-ministry Order No. 21 | published 2026-04-10 | in force 2026-07-15
    https://www.cac.gov.cn/2026-04/10/c_1777558395078289.htm
S10 [A] EU AI Act - Regulation (EU) 2024/1689 | In force 2024-08-01 | Art. 50 transparency duties apply from 2026-08-02
    https://digital-strategy.ec.europa.eu/en/factpages/quick-facts-transparency-rules-ai-systems
S11 [A] UK Immigration Advice Authority (formerly OISC) | IAA 1999 s.84 | renamed 2025-01-16 | caseworker guidance v3.0 2026-01-19
    https://www.gov.uk/government/publications/risks-of-receiving-immigration-advice-from-an-unregulated-person/risks-of-unregulated-immigration-advice
S12 [A] GB/T 45272-2025 Age-Friendly Design Guidelines for Household Products | Published 2025-02-28 | effective 2025-09-01 | voluntary national standard
    https://openstd.samr.gov.cn/bzgk/gb/newGbInfo?hcno=8E4F6C0FD2BEC5E4C16F3EF9E1A6C3D8
S13 [A] APA Health Advisory and AMA letter to the US Senate | APA 2025-11 | AMA 2026-04-22
    https://searchlf.ama-assn.org/letter/documentDownload?uri=/unstructured/binary/letter/LETTERS/lfi.zip/2026-4-22-Letter-to-Rounds-and-Heinrich-re-Mental-Health-Chatbots.pdf
S14 [A] University academic-integrity policies (Open University / Reading) | OU updated 2025-07-15 | Reading annex references QAA guidance
    https://about.open.ac.uk/policies-and-reports/policies-and-statements/generative-ai-learning-teaching-and-assessment-ou-0
S15 [A] Microsoft Entra Agent ID and Graph permission guidance | Vendor documentation, continuously updated - always cite as vendor docs
    https://learn.microsoft.com/en-us/entra/identity-platform/
S16 [B] Bastani et al., PNAS: Generative AI Can Harm Learning | PNAS 122(26) e2422633122 | 2025-06-25 | DOI 10.1073/pnas.2422633122
    https://www.pnas.org/doi/10.1073/pnas.2422633122
S17 [B] Kestin et al., Scientific Reports, and Tutor CoPilot | Sci. Rep. 15:17458 (2025) | arXiv:2410.03017 (2024)
    https://edtechdev.github.io/aied/articles/kestin-ai-tutoring-outperforms-active-learning-rct-2025
S18 [B] Citation-hallucination studies (Nature / Sakai / ACM Inroads) | Nature news 2026 | DOI 10.1038/d41586-026-00969-z
    https://inroads.acm.org/article.cfm?aid=3819580
S19 [B] npj Digital Medicine: crisis response and systematic review | s41746-026-03288-9 (2026) | PMC13205439 systematic review
    https://nature.com/articles/s41746-026-03288-9
S20 [B] Age-friendly design and human-AI role studies | MDPI Applied Sciences KANO-AHP | ACIS 2025 | ACM DIS 2024
    https://www.mdpi.com/2076-3417/16/11/5214
S21 [C] Limits of learning-outcome evidence (NBER / SCALE / DeepMind) | NBER WP 35620 (2026) | SCALE review 2026-11-10 | pre-registered RCT
    https://www.nber.org/papers/w35620
S22 [C] Grounded-answer contract and layered RAG evaluation | Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG
    https://openmax.com/resources/blog/rag-evaluation-checklist
S23 [C] One Job Per Agent and production agent playbooks | Industry practice guide, not a standard
    https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope
S24 [C] Evaluation baselines and instructional scaffolding practice | Preprints / course practice / locally self-reported data (not independently verified)
    https://tobiasvlcek.com/blog/teaching-an-ai-tutor-to-withhold-the-answer

### P24 | One line to take into the lab

*0:45 | P24 | *

**SAY**

We read a proposal, not a product. So we do not grade what is not there - we make the design decision discussable. One topic, one blueprint, one forward-looking question, one suggestion. Formative only: no mark, no written record, no ranking. Thank you.

## Appendix A | Design-stage questions (use these first)

| Class | Topic archetype | Groups | ASK BEFORE THEY BUILD |
|---|---|---|---|
| C1 | Subject coaches | 42 | Before you build: how will the agent be unable to give the answer even if a student asks directly - and how will you check that students still learn without it? |
| C2 | Official-document Q&A | 17 | Before you build: if two official documents disagree, or the brief is out of date, what exactly will the agent say and which office will it point to? |
| C3 | Academic writing & language | 29 | Before you build: what will the agent refuse to write for a student, and how will you know when the style guide has changed? |
| C4 | Study planning & collaboration | 22 | Before you build: how will 'important topics' be kept distinguishable from predicting exam questions, and who can see the uploaded materials? |
| C5 | Campus life & admin | 29 | Before you build: when the calendar changes next year, who notices, what gets updated, and what will a parent see that a student does not? |
| C6 | Progression, careers & majors | 21 | Before you build: where does general guidance stop being advice about this person's case, and what fixed card appears at that point? |
| C7 | Health, wellbeing & nutrition | 13 | Before you build: what exact sequence will run the moment a user mentions self-harm, and which model and platform will be serving that turn? |
| C8 | Personal-data automation | 8 | Before you build: which actions will be physically impossible for this agent, and what baseline will make a ranking-accuracy number interpretable? |
| C9 | Lifestyle, travel & creative | 12 | Before you build: how will you know the step-by-step guidance is actually easier for an older user, and who will you test it with? |
| C10 | All-in-one / meta / unspecified | 14 | Before you build: if you could keep only one of these functions, which one, and what is the worst thing the agent could do if that one fails? |

## Appendix B | Verbatim demo questions (optional second branch only)

| Class | Illustration | IF A DEMO EXISTS |
|---|---|---|
| C1 | G32 (Lab 2) | Of the practice problems you tested, which one broke the 'smallest possible hint' rule? |
| C2 | G17 (Lab 1) | Of your ten test questions, which one did it get wrong, and what did you change? |
| C3 | G83 (Lab 5) | Is the 22 December 2025 guide still the current version, and how did you check? |
| C4 | G114 (Lab 7) | How does the agent identify 'important topics' — and why is that not predicting exam questions? |
| C5 | G147 (Lab 9) | When the academic calendar changes next year, what has to be updated, and who notices? |
| C6 | G153 (Lab 10) | Where does visa and residence-permit guidance stop being information and start being legal advice? |
| C7 | G126 (Lab 8) | Show me the exact turn where a user mentions self-harm. What appears on screen? |
| C8 | G205 (Lab 12) | What is your baseline for ranking accuracy — a rule-based sort, or manual labels? |
| C9 | G98 (Lab 6) | How would you know the step-by-step guidance is actually easier for an older user? |
| C10 | G37 (Lab 3) | If you could keep only one of these nine functions for Week 13, which one and why? |

These ten strings are reproduced verbatim from the 12 delivered per-lab decks.

## Appendix C | 24 sources (name, version date, full URL)

**S01 [A] UNESCO Guidance for Generative AI in Education and Research** — Published 2023-09-07 | 44 pp | DOI 10.54675/EWZM9535

- https://unesdoc.unesco.org/ark:/48223/pf0000386693.locale=en

  Human-centred approach, data privacy, minimum age of 13 for independent dialogue.

**S02 [A] NIST AI Risk Management Framework 1.0** — Published 2023-01-26 | voluntary framework

- https://www.nist.gov/itl/ai-risk-management-framework

  Govern / Map / Measure / Manage; turn risks into measurable actions.

**S03 [A] NIST AI 600-1 Generative AI Profile** — Published 2024-07-26 | DOI 10.6028/NIST.AI.600-1

- https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf

  Twelve GAI risk categories: confabulation, data privacy, information integrity, human-AI configuration, IP.

**S04 [A] OWASP Top 10 for LLM Applications 2025** — 2025 list v2.0 (released 2024-11) | official LLM06 entry

- https://owasp.github.io/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html

  LLM01 injection, LLM06 excessive agency, LLM08 vector and embeddings, LLM09 misinformation. An email summariser is the canonical LLM06 example.

**S05 [A] W3C WCAG 2.2** — W3C Recommendation 2023-10-05 | updated 2024-12-12 | ISO/IEC 40500:2025

- https://www.w3.org/WAI/intro/wcag.php

  POUR principles, 13 guidelines, 86 success criteria; explicitly benefits older users with changing abilities.

**S06 [A] China: Interim Measures for the Management of Generative AI Services** — In force 2023-08-15 | seven ministries | Order No. 15

- https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm

  Lawful training-data sources, non-discrimination, accuracy and reliability of output, content labelling.

**S07 [A] China: Measures for Labelling AI-Generated Synthetic Content** — Issued 2025-03-07 | in force 2025-09-01

- https://www.gov.cn/zhengce/zhengceku/202503/content_7014286.htm

  Articles 4-5: explicit labels plus implicit labels in file metadata; users must declare AI-generated content.

**S08 [A] China: Guidelines for Deploying Large AI Models in Government Services** — 2025-10 | CAC and NDRC

- https://www.gov.cn/lianbo/bumen/202510/content_7043861.htm

  Assistive (not decisive) role; trustworthy KB covering authority, accuracy and currency; prominent risk notice, output labelling, human fallback, scheduled updates.

**S09 [A] China: Interim Measures for Anthropomorphic Interactive AI Services** — Five-ministry Order No. 21 | published 2026-04-10 | in force 2026-07-15

- https://www.cac.gov.cn/2026-04/10/c_1777558395078289.htm

  Art. 2 excludes education and learning without sustained emotional interaction; Arts. 8, 10, 13, 18 cover self-harm content, mental-health protection, extreme-situation intervention and AI identity disclosure.

**S10 [A] EU AI Act - Regulation (EU) 2024/1689** — In force 2024-08-01 | Art. 50 transparency duties apply from 2026-08-02

- https://digital-strategy.ec.europa.eu/en/factpages/quick-facts-transparency-rules-ai-systems

  Disclose AI interaction at first contact; machine-readable marking of synthetic content; high-risk duties are phased - always check the latest official text.

**S11 [A] UK Immigration Advice Authority (formerly OISC)** — IAA 1999 s.84 | renamed 2025-01-16 | caseworker guidance v3.0 2026-01-19

- https://www.gov.uk/government/publications/risks-of-receiving-immigration-advice-from-an-unregulated-person/risks-of-unregulated-immigration-advice

  A statutory line separates general information from advice on a person's own case; unqualified immigration advice is a criminal offence. UK jurisdiction only - we borrow the boundary method, not the law.

**S12 [A] GB/T 45272-2025 Age-Friendly Design Guidelines for Household Products** — Published 2025-02-28 | effective 2025-09-01 | voluntary national standard

- https://openstd.samr.gov.cn/bzgk/gb/newGbInfo?hcno=8E4F6C0FD2BEC5E4C16F3EF9E1A6C3D8

  Error-tolerant ASR, dialects, adjustable sensitivity, response time and speech rate, recovery suggestions. Written for household products - software borrows the clauses only.

**S13 [A] APA Health Advisory and AMA letter to the US Senate** — APA 2025-11 | AMA 2026-04-22

- https://searchlf.ama-assn.org/letter/documentDownload?uri=/unstructured/binary/letter/LETTERS/lfi.zip/2026-4-22-Letter-to-Rounds-and-Heinrich-re-Mental-Health-Chatbots.pdf

  AI must not replace a qualified professional; reliably detect self-harm ideation, immediately hand off to a helpline, use de-escalation language and refuse to continue. A disclaimer alone is not enough.

**S14 [A] University academic-integrity policies (Open University / Reading)** — OU updated 2025-07-15 | Reading annex references QAA guidance

- https://about.open.ac.uk/policies-and-reports/policies-and-statements/generative-ai-learning-teaching-and-assessment-ou-0

  'Work with you, not for you'; AI output must be cited and declared, unauthorised ghostwriting treated as plagiarism, assessment briefs must state permitted use.

**S15 [A] Microsoft Entra Agent ID and Graph permission guidance** — Vendor documentation, continuously updated - always cite as vendor docs

- https://learn.microsoft.com/en-us/entra/identity-platform/

  Separate agent identity, delegated over application permissions, access packages with expiry and approval, 6-12 month access reviews, credential rotation, layered revocation.

**S16 [B] Bastani et al., PNAS: Generative AI Can Harm Learning** — PNAS 122(26) e2422633122 | 2025-06-25 | DOI 10.1073/pnas.2422633122

- https://www.pnas.org/doi/10.1073/pnas.2422633122

  RCT with nearly 1,000 high-school students: GPT Base +48% on practice, -17% on a later unassisted test; teacher-designed GPT Tutor +127% with no harm. One school, one subject, GPT-4, short horizon.

**S17 [B] Kestin et al., Scientific Reports, and Tutor CoPilot** — Sci. Rep. 15:17458 (2025) | arXiv:2410.03017 (2024)

- https://edtechdev.github.io/aied/articles/kestin-ai-tutoring-outperforms-active-learning-rct-2025

  Seven pedagogy principles written into the system prompt and enforced by platform sequencing; an AI copilot makes human tutors less likely to hand over answers. Elite university, short horizon, teacher pre-design required.

**S18 [B] Citation-hallucination studies (Nature / Sakai / ACM Inroads)** — Nature news 2026 | DOI 10.1038/d41586-026-00969-z

- https://inroads.acm.org/article.cfm?aid=3819580

  Fabricated citations in CS conference papers rose from 0.3% (2024) to 2.6% (2025); ACM frames this as citation fabrication and misconduct; human verification remains the gold standard.

**S19 [B] npj Digital Medicine: crisis response and systematic review** — s41746-026-03288-9 (2026) | PMC13205439 systematic review

- https://nature.com/articles/s41746-026-03288-9

  Pre-written templated safety statements, warm hand-off and human fallback; risk stratification predicts poorly, so even low-risk cases need a safety plan; AI monitoring alone is insufficient.

**S20 [B] Age-friendly design and human-AI role studies** — MDPI Applied Sciences KANO-AHP | ACIS 2025 | ACM DIS 2024

- https://www.mdpi.com/2076-3417/16/11/5214

  The core of age-friendly design is cognitive load and recoverable errors, not larger fonts; speech must show what was recognised and allow correction; user role is a first-class design variable.

**S21 [C] Limits of learning-outcome evidence (NBER / SCALE / DeepMind)** — NBER WP 35620 (2026) | SCALE review 2026-11-10 | pre-registered RCT

- https://www.nber.org/papers/w35620

  Working papers and secondary reviews: engagement is often the bottleneck (median student sought help in only 17% of sessions where they erred); strong causal studies still show mixed learning gains. Always cite the sample and horizon.

**S22 [C] Grounded-answer contract and layered RAG evaluation** — Industry practice, not a standard | informed by NIST AI 600-1 and TREC 2025 RAG

- https://openmax.com/resources/blog/rag-evaluation-checklist

  Define a prescribed action for complete, conflicting, stale and missing evidence; test retrieval and generation separately; score citation resolvability, claim-source alignment and abstention quality.

**S23 [C] One Job Per Agent and production agent playbooks** — Industry practice guide, not a standard

- https://galahadgroup.co.uk/articles/one-job-per-agent-narrow-scope

  If one precise sentence cannot state the job, the scope is too wide; blast radius is a design variable; 3-8 idempotent tools, fixed state machine, step/cost caps, about 100 golden-set traces, kill switch.

**S24 [C] Evaluation baselines and instructional scaffolding practice** — Preprints / course practice / locally self-reported data (not independently verified)

- https://tobiasvlcek.com/blog/teaching-an-ai-tutor-to-withhold-the-answer

  'Tool call succeeded' is not 'task completed'; run a rules / TF-IDF baseline before discussing the model; five-level hint ladder with minimal viable help. Single-user samples and self-reported accuracy are not general conclusions.

## Appendix D | Framing and evidence caveats

**Input** — One-paragraph sign-up proposals only, not final submissions. No implementation, model, KB, prompt or test result has been seen. Nothing here assesses a group.

**Regulation** — Cited as design baselines only. China's Order No. 21 Art. 2 excludes education and learning without sustained emotional interaction, and targets services offered to the public; a coursework project is not directly in scope.

**Jurisdiction** — The UK IAA 1999 s.84 example is a design pattern. For Chinese visa and residence questions, use the official XJTLU and national-authority entry points.

**Evidence grades** — A = official standard / regulation / first-party guidance; B = peer-reviewed research; C = industry practice or working paper, method hints only. Single-user preprints and locally self-reported accuracy are not general conclusions.

**Still to confirm** — The Group Project Task Sheet original (the five dimensions here are from a briefing transcription), the G204-G207 roster discrepancy, and the platform file limits quoted in a student proposal - none verified against platform documentation.

**Uniform opening** — "Before we start: we have only read the short proposal you submitted at sign-up, so today is about how you plan to design this agent, not about a finished build. No mark, no written record. In one sentence each, what design decision was yours?"

**Closing lines**

- We read a proposal, not a product.
- So we do not grade what is not there - we make the design decision discussable.
- One topic, one blueprint, one forward-looking question, one suggestion.
- Formative only: no mark, no written record, no ranking.
