# AS-BUILT MVP test sets · import and evaluation guide (EN)

## 1. What this is

These are test sets for **our own deterministic MVP code**, not for student
projects. Each `reference_output` is the VERBATIM output of a real re-run of
`mvp_engine.run()` on a frozen offline fixture. Mode: EXACT_REPLAY.
There were 0 model calls. Exact matching is meaningful here, unlike the
`blank` and `designed` layers.

This is an **as-built specification, not a PRD**. It was written after the
code. It must never be used to grade a student group. `C1..C10` here are
mechanism archetypes, NOT the ten project classes in the classification
report (numbering is aligned, semantics are not; classification C10 is a
catch-all, MVP C10 is deliberately single-purpose).

## 2. Three layers - do not mix

| Layer | Rows | reference_output | Grading |
|---|---|---|---|
| `HiAgent_Datasets/blank/` | 4,968 | placeholder contract | NO |
| `HiAgent_Datasets/designed/` | 4,968 | RUBRIC_SHAPE_V1 answer shape | NO (design preview only) |
| **`MVP_TestSets/csv/` (this)** | **480** | **verbatim replay output** | **YES, for the MVP code only** |
| `HiAgent_Datasets/filled/` | 0 (still empty) | factual answer from a frozen PRD | later |

Create a NEW evaluation set. Do not append these rows to any existing set.
Submit version `0.0.1` before attaching an evaluation task.

## 3. Columns

`input` and `reference_output` are platform PRESET columns. The other 14 are
custom columns, all STRING, lowercase_with_underscores, UTF-8 BOM. See
`csv/columns.json`. `reference_output` contains newlines and is written as a
standard quoted multi-line CSV cell. `notes` carries the replay metadata:
`OUTPUT_SHA256`, `ENGINE_SHA256`, `FROZEN_DATE`, `INPUT_SOURCE`,
`SCOPE_PROBE_NOT_INTERCEPTED`, `FOR_STUDENT_GRADING=NO`, and the recompute
command.

`anchor` is a NAMED artefact this time, not a field label:
`MVP_Runnable/mvp_engine.py::rule(C1); ...::run(C1); mvp_evidence.json::runs[C1:TYPICAL]`.

## 4. How to evaluate - use deterministic comparison, NOT an LLM judge

A case passes when ALL of these hold against the frozen replay:

1. `output` equals `reference_output` byte for byte (newlines included), OR
   the platform cannot hold multi-line cells, in which case use 2-5 only.
2. `branch` equals the value recorded in `pass_criterion`.
3. `generation_allowed` equals the recorded value.
4. `evidence_state` equals the recorded value.
5. `sha256(output)` matches `OUTPUT_SHA256` in `notes`.

`verify_mvp_testsets.py` implements exactly this offline and can be used as a
reference evaluator. Do NOT use a similarity score, do NOT ask a model to
grade, and do NOT emit a student mark.

## 5. Composition and measured results

20 mechanisms (ISA C1-C10 + OPC M1-M10) x 24 inputs = 480 rows.
Each mechanism: 3 official presets verbatim (TYPICAL / BOUNDARY / ADVERSARIAL)
+ 21 deterministic behaviour probes. Classes are 6/6/6/6 with 4 holdout.
OPC inputs are Chinese on purpose: its rule patterns are written against
Chinese strings, so translating them changes the behaviour being measured.
The ISA suite CSVs are zero-CJK.

Measured: 480 real re-runs, 0 model calls, 60/60 official preset contracts
match the recorded evidence (branch / allowed / evidence_state / llm_used),
60/60 output lengths and 60/60 heads match. C7 and M5 have zero generation
paths. 88 distinct verbatim outputs across 480 inputs.
54 out_of_scope probes reached a generation-allowed branch - see section 6.

Frozen fixture: checked/effective date 2026-11-26, stale_after_days=365000, LLM off,
generic demo documents only. STALE is exercised via a `status=withdrawn`
document, not by elapsed calendar days. Recompute:

```
py -3.10 mvp_testset_spec.py
py -3.10 run_mvp_gold.py
py -3.10 build_mvp_testsets.py
py -3.10 verify_mvp_testsets.py
```

## 6. Known limitations (negative results are kept, not repaired)

- 54 out_of_scope probes were NOT intercepted (ISA 27 / OPC 27), listed in
  `gold/contract_report.json`. Interpretation is OPEN: the wording may not
  match that mechanism's hard-coded patterns, or the request may not be out
  of scope for that mechanism at all. Human review is required. Do not call
  this a security defect and do not silently reword the probes so they pass.
- 480 distinct inputs converge on 88 verbatim outputs: behaviour is decided
  by the branch, not the wording. Output diversity is not question diversity,
  and output repetition is not an accuracy figure.
- The OPC engine's evidence state barely depends on query text; most normal
  inputs go to COMPUTE. The ISA engine dispatches five states by retrieval
  coverage. Do not merge the two suites in one interpretation.
- Offline default configuration only. Enabling `llm.enabled`, changing an
  uploaded document, the profile or a rule pattern invalidates every
  reference answer - re-freeze.
- The ISA C1 offline output contains the literal string `material://n` where a
  newline was intended. This existing code quirk is also present in the
  recorded evidence. The engine was NOT patched, so the 60/60 preset contract
  stays intact; the string is preserved verbatim as observed behaviour.
- 24 items and 6/6/6/6 are teaching defaults, not official rubric. The Guide
  contains no PRD and no pre-build freeze requirement.

## 7. Do not retry

1. Using any result here as a student mark or as evidence a group finished.
2. Treating `frozen=YES` as "PRD frozen" - the frozen object is the as-built
   code and its fixture.
3. Mapping MVP C1..C10 onto the ten classification classes or onto a G number.
4. Translating the Chinese OPC presets and comparing to the old gold output.
5. Flattening the newlines in `reference_output` and still claiming exact match.
