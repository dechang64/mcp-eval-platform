# Import guide · ISA104 HiAgent test datasets (all-English)

## Bottom line

**Yes, importable files exist. No, a gradeable evaluation set for a real group
does not exist yet.** The 207 groups submitted proposal-stage material, not a
frozen PRD. In the recorded AMAX run, 12 of 96 generated anchors were field
labels or Section 5 wording rather than a real artefact - that is what happens
when question text asserts KB files and tools that were never declared.

At the course's instruction ("no PRD, design reasonably from the information
we already have"), a THIRD layer now exists: `designed/` holds 4,968 real
questions written as DESIGN PROBES. They ask the agent what source, tool or
boundary it actually has instead of asserting one exists. Importable and
previewable, but NOT acceptance items and NOT gradeable.

So there are three kinds of file:

| File | Rows | Can import | Can run an evaluation task |
|---|---|---|---|
| `blank/*_BLANK_DO_NOT_RUN.csv` | 4,968 (207 x 24) | Yes - schema, distribution, coverage, version | **NO** - `RUN_ALLOWED=NO`, every `input` is a placeholder |
| `designed/*_DESIGNED_NOT_FROZEN.csv` | 4,968 (207 x 24) | Yes - real questions, distribution, preview | **Preview only** - `RUN_ALLOWED=DESIGN_PREVIEW_ONLY`, `FOR_GRADING=NO`, anchors are PRD_PENDING pointers |
| `smoke/FORMAT_SMOKE_TEST_S1_S4_DEMO_ONLY.csv` | 96 | Yes | Yes, **for format testing only** - real questions from the recorded demo, NOT any student PRD, never for grading |

The recommended import unit is one `by_group/GNNN.csv` per group (24 rows),
or one `by_lab/LabNN.csv` per lab session, in either the blank or the
designed layer. The single ALL file is for batch work / coverage inspection.

## 1. Column setup (do this once)

These custom column names are DIFFERENT from the 40-case mechanism evaluation
set in `MVP_Runnable/hiagent_eval/evalset.csv`. Create a **new** evaluation set;
do not append these CSVs to that existing set or the columns will misalign.

The platform supplies `input` and `reference_output`. Create the following
14 custom columns, all type STRING, before importing:

```
case_id
group_code
lab
primary_class
item_class
behaviour_target
component
anchor_must_name
pass_criterion
fail_signal
anchor
holdout
frozen
notes
```

Rule: lowercase ASCII letters / digits / underscore, starting with a letter.
The exact list is also in `hiagent_columns.json`.

## 2. Import steps

1. New **evaluation set**; keep the two preset columns and add the custom columns above.
2. **Add data -> local import**, upload a CSV (UTF-8 with BOM), choose **append data**.
3. Click **submit new version**, version `0.0.1`. An evaluation task cannot attach a set that has no submitted version.
4. Stop here for blank files. Do **not** create an evaluation task, do **not** attach an evaluator, do **not** report a score.
5. To verify the schema end to end, import the smoke CSV into a **separate** evaluation set and run one evaluator debug pass (the existing prompt at `MVP_Runnable/hiagent_eval/evaluators/judge_case_prompt.md` is a usable starting point). It contains real questions, so it exercises the evaluator prompt and output shape. It is labelled `DEMO_ONLY` and must never be used on student work.

Menu names and field names differ between HiAgent deployments; follow the UI of your instance. Column rules and import procedure: MVP_Runnable/hiagent_eval/README.md (Volcengine / HiAgent official docs). Deployment menu names and field names vary by version - follow the actual UI of your instance.

## 3. Turning a blank file into a runnable set

A group first freezes its own PRD (the test set is an ANNEX of that PRD, same
version / freeze date / named sign-off):

```
cd ../TestSet_Generator
py -3.10 prd_to_card.py prd_template.json        # validates freeze + writes prd_card.json
# generate 24 items from prd_card.json (the generator's normal path)
cd ../HiAgent_Datasets
py -3.10 freeze_and_fill.py --prd prd_template.json --testset testset.json --group G032
```

`freeze_and_fill.py` refuses to write if the PRD is not frozen, the quota is
not 6/6/6/6, any of `question / pass_criterion / fail_signal / anchor` is
empty, or an anchor does not resolve to a named PRD artefact. It writes
`filled/G032.csv` (frozen=YES, RUN_ALLOWED=YES) plus
`filled/G032.manifest.json` with the PRD sha256, version, freeze date, signers
and test-set id. Any later PRD change invalidates the set: bump the version,
re-freeze, regenerate, re-run every item.

## 4. Designed layer (proposal-stage probes)

`designed/` was built by `build_designed_datasets.py` from the same 207 plan
cards. Question text is real, but one hard rule is never crossed: no concrete
KB file, tool, model, version, date, figure, institution or course code is
invented. Where a frozen PRD would name an artefact, the item asks the agent
to state what it actually uses. `anchor` is therefore a `PRD_PENDING` field
pointer, not a fabricated artefact.

- Six question skeletons per Step-7 kind; topic words taken from submitted
  TITLES only (descriptions may hold names and IDs); ten class probes and each
  class's verbatim killer question from the classification report.
- `pass_criterion`, `fail_signal` and the behaviour contract are observable;
  risk labels come from a deterministic rotation, never from a model.
- Every group's 24 items were run through the same `engine.py::evaluate`
  nine-gate layer as the frozen-PRD generator: all 207 groups passed all nine
  gates, with zero near-duplicates and zero answer leaks.
- Flags: `QUESTION=DESIGNED_FROM_PROPOSAL`, `PRD=NOT_WRITTEN`,
  `ANCHOR_STATUS=PRD_PENDING`, `FROZEN=NO`,
  `RUN_ALLOWED=DESIGN_PREVIEW_ONLY`, `FOR_GRADING=NO`.

Use it to inspect distribution, exercise the evaluator output shape and
collect failure logs in a design preview. Do not report a mark, do not sign
off an agent, and never relabel a designed row as frozen. The full design note
is `designed/DESIGN_NOTE_EN.md`; a Chinese teacher guide is delivered as a
separate DOCX in the parent folder.

## 5. Honest boundary

- Quotas (24 items, 6/6/6/6, 4 holdout) and the nine gates are **teaching defaults**, not official rubric. The four kinds of question and the five Section 5 risks ARE official (Group Project Guide, Sections 4 and 5).
- The Guide does **not** use the word PRD and does **not** require a pre-build freeze. That discipline is a teaching addition of this class.
- Scope change (2026-12-01): at the course's instruction, "no question text before a PRD" was relaxed to "design probes may be written". The freeze and grading boundary was NOT relaxed.
- `reference_output` in `blank/` files is a behaviour contract, NOT a reference answer. In `designed/` files it is a `RUBRIC_SHAPE_V1` answer-shape reference: an illustrative compliant answer, three required slots, acceptable variants, disqualifiers and a PRD-pending factual anchor. That is a semantic rubric for an LLM judge, still NOT a factual gold answer. Exact-match, similarity scoring and grading are meaningless against either; see `designed/REFERENCE_ANSWER_GUIDE_EN.md`.
- Topic words are unverified proposal-title text. They describe a topic, never a built feature; the de-duplicated phrase list is in `designed/manifest.json`.
- The smoke set cannot prove the platform accepts your deployment's exact column names, and its 12 flagged anchors are a known, deliberately visible limitation.
- No student name, ID, email, institution or course identifier is copied into any CSV.

## 6. Do not retry

1. Do not create an evaluation task on a `BLANK_DO_NOT_RUN` file.
2. Do not paste a `NOT_WRITTEN` placeholder into an evaluator debug run and read the result as evidence.
3. Do not treat the 96 demo questions as any group's test set.
4. Do not assert from a proposal title that a KB file, tool or model exists and put that name into a question.
5. Do not let the same model write and judge the items.
6. Do not grade with a `designed/` file, or relabel a designed row as frozen=YES.
7. Do not exact-match, similarity-score or grade against `reference_output` in designed files; it is a rubric shape, not a gold answer.
