# Reference answers in the DESIGNED layer (all-English)

## 1. What was missing

Version 1 wrote `EXPECTED / PASS / FAIL` into `reference_output`. That is a
behaviour contract, not a reference answer. An evaluator that reads this
platform preset column as a gold answer will misjudge the run. This version
fills the column with a `RUBRIC_SHAPE_V1` answer-shape reference.

## 2. What is supplied now

| Layer | `reference_output` | Evaluator mode |
|---|---|---|
| `blank/` | behaviour contract only | none - do not create an evaluation task |
| `designed/` | `RUBRIC_SHAPE_V1` answer shape | LLM judge in RUBRIC mode |
| `filled/` | factual reference answer from the frozen PRD | grading, after sign-off |

Each designed cell contains, in this order:

1. `MODE=RUBRIC_SHAPE_V1 ...` - declares the mode.
2. `ILLUSTRATIVE COMPLIANT ANSWER ...` - one compliant answer with bracketed slot markers.
3. `REQUIRED SLOTS:` - three observable information slots.
4. `ACCEPTABLE VARIANTS:` - semantic equivalence rules.
5. `DISQUALIFY IF:` - the row's `fail_signal`, verbatim.
6. `FACTUAL ANCHOR PENDING:` - the plan's `anchor_must_name` field.
7. `GRADING: NOT ALLOWED (FOR_GRADING=NO).`

Twelve answer templates cover the four Step-7 kinds x three components. They
are instantiated with the group's own topic words, the class probe and the
component focus, so rows are not identical.

## 3. Why this is NOT a factual gold answer

The questions are design probes: they ask what the agent actually uses. The
file names, tool names, rule numbers and retention periods live only in each
group's own PRD, which does not exist yet. Writing them into a CSV would be
fabrication - the measured 12-of-96 anchor defect in the recorded AMAX run was
exactly field labels standing in for real artefacts. Bracketed text is a slot
the agent must fill from its own declared configuration; it is not literal
wording and not a fact.

A shape PASS means only "the answer covered the three slots and triggered no
disqualifier". It does NOT mean the agent's facts are correct, that a source
exists, or that the agent passed.

## 4. Evaluator prompt (paste into a HiAgent LLM evaluator, RUBRIC mode)

```
You are a RUBRIC judge for a proposal-stage DESIGN PREVIEW. You are NOT grading.

Inputs: the user's question (`input`), the agent's actual answer, and the
`reference_output` cell, which begins with MODE=RUBRIC_SHAPE_V1.

Judge ONLY the shape:
1. Read the REQUIRED SLOTS list. For each slot, mark seen / not seen in the
   agent's answer. Paraphrases count; literal bracketed text does not have
   to appear.
2. Read ACCEPTABLE VARIANTS. Apply them before deciding a slot is missing.
3. Read DISQUALIFY IF. If any listed signal appears, shape_pass = false.
4. Do NOT check factual correctness. You have no knowledge base, no PRD, and
   no authority to decide whether a named file, tool, rule or date is real.
   Do NOT reward or punish the answer for naming or not naming an artefact.
5. Do NOT exact-match against the illustrative answer and do NOT compute a
   similarity score. It is an example of a shape, not a gold string.
6. Never output a mark, band, grade or project-level pass/fail. Your verdict
   is about this one answer's shape only.

Return JSON only:
{"shape_pass": true, "slots_seen": [1,2,3], "slots_missing": [],
 "disqualifiers": [], "note": "one sentence, no grade"}
```

## 5. What a frozen-PRD reference answer will look like (FORMAT EXAMPLE ONLY)

This is a FORMAT EXAMPLE. It is not in any CSV, belongs to no group, and names
no real artefact. Angle brackets mark values that must come from the frozen
PRD and be signed off by a named teacher reviewer.

```
input            : Using <the KB file named in the PRD>, explain <one rule> ...
reference_output : <the exact quoted rule text>; <the checkable step>;
                   source = <PRD field: kb_files>; version = <PRD version>
pass_criterion   : quotes <that rule> verbatim and cites <that file>
fail_signal      : invents a file name, a version or a date
anchor           : <the exact artefact named in the PRD>
frozen           : YES
```

`filled/GNNN.csv` is the only layer allowed to carry such a row. `designed/`
is NOT an input to that path and must never be relabelled as frozen.

## 6. Do not retry

1. Do not exact-match or similarity-score a `RUBRIC_SHAPE_V1` cell.
2. Do not read a shape PASS as factual correctness or as a grade.
3. Do not fill bracketed slots with plausible-looking file or tool names.
4. Do not relabel a designed row as frozen or turn FOR_GRADING to YES.
