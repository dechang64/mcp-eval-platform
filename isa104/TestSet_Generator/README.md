# Test-set generator · ISA104

Generate a **well-distributed** test-question set from a **frozen PRD**, using
one LLM gateway for candidate generation and a deterministic rule layer for
everything that can be checked without a model.

## PRD-first usage (v2)

The class rule is: a project writes its PRD (functional definition and
boundaries) BEFORE building the agent, and freezes the test set as an annex of
that PRD, at the same version and freeze date. The test set is the PRD's
executable acceptance contract, not a document produced during evaluation.

1. Copy `PRD_TEMPLATE_EN.md` into `prd_template.json` and fill every field.
2. Freeze it: `prd_version`, `freeze_date`, `frozen_by` (named teacher reviewer).
3. `py -3.10 prd_to_card.py prd_template.json` writes `prd_card.json` (same
   shape as a `projects.json` entry) and `prd_manifest.json` (PRD sha256,
   version, freeze date, test-set id, seed).
4. Feed `prd_card.json` to the generator. Keep the manifest with the frozen set.
5. Only now build the agent, run every item, and iterate.

`projects.json` is NOT a PRD: its four demo cards were reconstructed AFTER the
sample videos, from ASR transcripts and key-frame OCR. They are retrospective
and are used only to demonstrate the generator. That is the anti-pattern the
handout warns about.

## Single source of truth

| File | Role |
|---|---|
| `rubric_map.py` | Official criteria quoted from the Guide (§4 Step 7, §4 Step 5, §5) and marking scheme p.4 Appendix 2; verifies every phrase against the PDF text dumps |
| `prd_first.py` | PRD-first layer: verbatim Guide Step 1/2 quotes, PRD fields, timeline, freeze rules, anchor map, boundaries, 8-section presenter script; re-checks quotes against the Guide dump |
| `prd_to_card.py` | Validates a frozen PRD (placeholders, freeze record, KB/anchor consistency, acceptance contract) and emits the card + manifest; `--selftest` runs green regression first, then probes |
| `PRD_TEMPLATE_EN.md` | Blank all-English PRD template, copy-ready |
| `prompt_spec.py` | The only place prompts are written: `free`, `schema_only`, `quota`, `repair` |
| `gateway.py` | Loads the existing single AMAX Router gateway in `../MVP_Runnable/llm_router.py`; no second client, no key on disk |
| `engine.py` | Normalisation, quota selection with pool-wide scarcity weighting, nine gates, fixed-seed holdout, baselines |
| `run_demo.py` | Real model run, baseline study, four demo test sets; refuses to fabricate output if the gateway is down |
| `replay.py` | Recomputes every artefact offline from the 11 saved model replies - 0 model calls |
| `selftest.py` | Offline checks, no network |
| `build_docs.py` | Builds the DOCX deliverables from real run artefacts only |
| `projects.json` | Four RETROSPECTIVE demo cards extracted from sample-video ASR + key-frame OCR; demonstration only, NOT PRDs |

## Recompute

```
py -3.10 rubric_map.py              # 18 official phrases re-checked against PDF dumps
py -3.10 prd_first.py               # PRD-first Guide quotes re-checked
py -3.10 prd_to_card.py --selftest  # green regression, probes, idempotence
py -3.10 selftest.py                # ALL SELF-TESTS PASSED, offline
py -3.10 run_demo.py --probe        # one model call, inspect shape
py -3.10 run_demo.py                # full baseline study + 4 test sets
py -3.10 replay.py                  # OPTIONAL: recompute offline from saved replies
py -3.10 build_docs.py              # DOCX + prompt card + PRD template, real outputs only
py -3.10 verify_docs.py             # independent read-back
```

`run_demo.py` saves every raw model reply in `demo_output/raw/`. After changing
a quota or a gate, run `replay.py` instead of paying for another 11 model
calls; it replays those exact replies through the current rule layer.

Requires `AMAX_API_KEY` in the environment (or Streamlit secrets). No key is
written to any file or log. If the gateway is unreachable, `run_demo.py` writes
`demo_output/LLM_UNAVAILABLE.json` and stops.

## Real run recorded

`11` model calls, `336.1` s, model `amax-router`.
Full method: `8/9` gates, entropy `1.0`,
`100%` judgeable.

## Boundaries

- The PRD template and the freeze rule are **teaching additions**, not official
  rubric. The Guide orders definition (Step 2) before testing (Step 7); it does
  not use the word PRD or require a pre-build freeze.
- Quota numbers and the nine gates are **teaching defaults**, not official rubric.
- The LLM writes candidate items. It never scores an agent, never answers its own
  questions, and never decides whether a distribution is good.
- Generated items still need teacher review and an actual run log. A test set is
  the input to evaluation, not evaluation itself.
