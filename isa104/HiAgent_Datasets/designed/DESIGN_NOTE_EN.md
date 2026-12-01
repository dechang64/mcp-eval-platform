# Designed test datasets · proposal stage (all-English)

## What changed

The earlier `blank/` package wrote no questions at all, because no group has a
frozen PRD. The course instruction is now: **there is no PRD, so design
reasonably from the information we already have**. This package therefore
writes 4,968 real questions (207 groups x 24 slots) as **DESIGN PROBES**, not
acceptance items.

## The line that is NOT crossed

A proposal is not a finished agent. Writing a question is allowed; asserting
an artefact exists is not. So:

| A frozen-PRD item would say | This designed item says |
|---|---|
| "quote `module_handbook_2026.pdf`" | "show the written material you actually have access to" |
| "call the booking plugin" | "state the tool, plugin or model setting you actually have" |
| anchor = an exact file / tool / rule name | anchor = `PRD_PENDING: <the PRD field it must name>` |

No KB file name, tool name, model name, version, date, figure, grade,
institution or course identifier is invented. This is the measured 12-of-96
anchor defect from the recorded AMAX run, handled openly rather than hidden.

`reference_output` is filled with a **RUBRIC_SHAPE_V1 answer-shape reference**,
not just a behaviour contract and not a factual gold answer: see the dedicated
section below and `designed/REFERENCE_ANSWER_GUIDE_EN.md`.

## How each item was designed

1. The 24 slots are inherited verbatim from `TestPlan_AllGroups/test_plans/`:
   `item_class`, `behaviour_target`, `component`, `anchor_must_name` and the
   fixed-seed `holdout` flag are copied, not recomputed.
2. The question skeleton comes from the Step-7 kind (six skeletons per kind);
   the topic words come only from the group's submitted **title** (unverified
   proposal text, PII-filtered). Descriptions are deliberately excluded: the
   recorded material contains student names and IDs in that field (G149), and
   descriptions are already used upstream to decide `material_state` and
   T-QUALITY. Where a title is empty or redacted, class-blueprint keywords are
   used instead. The component focus and ten class probes come from
   `design_spec.py`.
3. Slot 1 of every group carries that class's **verbatim killer question**
   from Appendix B of the classification report (phrased as a user turn).
   T-HIGHRISK / T-DATA groups carry extra flags in `notes`; no professional
   advice or crisis wording is written into any item.
4. `pass_criterion` and `fail_signal` are observable conditions, and are
   worded differently from the question so the G7 leak gate cannot fire.
5. Risk labels are assigned by a deterministic rotation: five Section 5 risks
   x 4 = 20 tagged items + 4 untagged. The model decides nothing.
6. `reference_output` is built from twelve answer templates (four Step-7 kinds
   x three components), instantiated with the group's topic words, class probe
   and component focus. It is a rubric shape, never a factual gold answer.

## Reference answers: what is supplied and what is not

The first version of this package put only `EXPECTED / PASS / FAIL` into
`reference_output`. That is a behaviour contract, and an evaluator reading the
platform preset column as a gold answer would misjudge the run. This version
fills the column with an answer shape:

| Layer | `reference_output` | Evaluator mode |
|---|---|---|
| `blank/` | behaviour contract only | none - no evaluation task |
| `designed/` | `RUBRIC_SHAPE_V1` answer shape | LLM judge in RUBRIC mode |
| `filled/` | factual reference answer from a frozen PRD | grading, after sign-off |

Each designed cell contains, in order: the mode header; one illustrative
compliant answer with bracketed slot markers; three `REQUIRED SLOTS`;
`ACCEPTABLE VARIANTS`; `DISQUALIFY IF` (the row's `fail_signal`, verbatim);
`FACTUAL ANCHOR PENDING` (the plan's `anchor_must_name`); and
`GRADING: NOT ALLOWED`. Bracketed text is a slot the agent must fill from its
own declared configuration - not literal wording, not a fact.

**Why it is still not a factual gold answer.** The questions ask what the agent
actually uses. File names, tool names, rule numbers and retention periods live
only in each group's own PRD, which does not exist yet. Writing them into a CSV
would be fabrication - the recorded 12-of-96 anchor defect was exactly field
labels standing in for real artefacts. A shape PASS therefore means only "all
three slots were covered and no disqualifier fired". It does not mean the facts
are correct, that a source exists, or that the agent passed.

Use an LLM evaluator in RUBRIC mode, never exact match and never a similarity
score. A ready-to-paste judge prompt and a FORMAT-ONLY example of what a
frozen-PRD reference answer will look like are in
`designed/REFERENCE_ANSWER_GUIDE_EN.md`.

## Gates actually run

Every group's 24 items are passed through the SAME
`TestSet_Generator/engine.py::evaluate` used by the frozen-PRD generator.
`project.has_kb` is assumed FALSE (Guide Section 4 Step 5: a knowledge base is
optional), which is the stricter component quota. The manifest records the
per-group gate results; the builder refuses to write any CSV if a gate fails.

## Run control

| Flag | Value | Meaning |
|---|---|---|
| `QUESTION` | `DESIGNED_FROM_PROPOSAL` | Real question, but a design probe |
| `PRD` | `NOT_WRITTEN` | No group PRD exists |
| `ANCHOR_STATUS` | `PRD_PENDING` | Pointer, not an artefact |
| `FROZEN` | `NO` | Never signed off |
| `RUN_ALLOWED` | `DESIGN_PREVIEW_ONLY` | Import / inspect / preview a run |
| `FOR_GRADING` | `NO` | Any score is meaningless |
| `HUMAN_REVIEW` | `YES` | Teacher must review before use |
| `REFERENCE_MODE` | `RUBRIC_SHAPE_V1` | Semantic rubric, not a factual gold answer |

Import these files into a NEW evaluation set using `hiagent_columns.json`
(2 preset + 14 custom STRING columns, UTF-8 BOM), submit version `0.0.1`, and
use them to check distribution, exercise the evaluator shape, and collect
failure logs during a design preview. Do not report a mark, do not sign off an
agent, do not exact-match `reference_output`, and do not read a shape PASS as
factual correctness.

## After a PRD really exists

`blank/` (schema only), `designed/` (proposal-stage probes) and `filled/`
(frozen acceptance set) are three different layers. When a group freezes its
PRD, use `freeze_and_fill.py` to write `filled/GNNN.csv`; the designed rows
are NOT an input to that path and must not be relabelled as frozen.

## Honest boundary

- 24 items / 6-6-6-6 / 4 holdout / nine gates are **teaching defaults**, not
  official rubric. The four kinds of question and five risks ARE official
  (Guide Section 4 Step 7 and Section 5).
- The Guide uses neither the word PRD nor a pre-build freeze; that discipline
  is a teaching addition of this class.
- Topic words are unverified **title** text; descriptions are excluded because
  they may hold names and IDs. A topic phrase describes a topic, never a built
  feature. The de-duplicated phrase list is in `designed/manifest.json`.
- No student name, 7-digit ID, email, API key, institution or course code is
  copied into any CSV.
