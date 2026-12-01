# Release gate — shared measurement grammar, per-project test sets

**Status:** implemented, offline, deterministic. `core/release_gate.py` ·
`tools/release_gate_check.py` · `tools/verify_release_gate.py` ·
`release_gate/` · `test_cases/generated/release-gate-demo/`.

## Conclusion first

**Measurement principles are global. Test sets are not.** Every repository
generates its own test set from its own goal:

```
TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)
```

There is no shared question bank, no cross-project ranking and no check that
one project's questions resemble another's. The gate audits **whether a test
set was derived from its goal and is reproducible** — it does not audit the
product, and it emits no grade and no recommendation.

`NO_VETO_FOUND` means *no disqualifying signal observed in this project's own
measurement protocol*. It never means "certified to release".

## 1. Three things that must not be confused

| | Unified? | Content |
|---|---|---|
| **Principle layer** | Yes, one global file | `release_gate/principles.json`: P1–P9, decision vocabulary, evidence classes, fail-closed blanks, noise band, report protocol, meta-gate check list |
| **Test-set layer** | No, one per project | `RELEASE_CHECK.json` in each repository: goal anchor, goal-derived test set, its hash, its verification command, its disclosed blanks |
| **Common baseline** | Only for one specific case | The 18-case `fixed_suite` is a **comparison protocol** for one batch of same-family candidates (all MCP servers). It is never a project's release test set and never applies across different goals |

P2 ("one strictly identical evaluation setting") means **control variables
are fixed inside one comparison batch**: one seed, one suite hash, one runner
version, one denominator. It does not mean all projects take the same exam.
Across projects, comparability cannot be satisfied; the correct outcome is
`NOT_COMPARABLE`, not a shared question bank. See
`docs/Qualification_Gate.md` §5.0 for that boundary.

## 2. Per-project manifest

Each repository ships one `RELEASE_CHECK.json`
(`release_gate/RELEASE_CHECK.schema.json`). Required fields:

| Field | Why it exists |
|---|---|
| `goal_anchor` | Goal statement, source path, source SHA-256, freeze date. The test set must be traceable to this anchor. |
| `testset.generated_from_goal` + `derivation_trace` | At least one trace line must cite concrete goal text. A copied template is rejected. |
| `testset.sha256` + `verification.recompute_hash` | 64-hex, equal to each other, and **distinct from the goal hash** — prevents copy-paste identity. |
| `testset.cross_project_shared` / `coverage_source` | Must be false / `goal_anchor`. A common baseline may only be added to a same-family comparison batch. |
| `judgeable_rate`, `reference_outputs`, `holdout`, `repeats` | Strict verifier, repeated replay, excluded holdout. |
| `layers`, `effort`, `human_review`, `disclosures` | Layers reported separately; effort and losses never imputed; every blank named. |
| `verification.negative_control` | A deliberately broken fixture must be rejected by the gate. |

Three worked examples ship in `release_gate/examples/`: an executable tool
platform, a content/structure project, and a numerical-reproducibility
prototype. They differ in goals, item classes, risks and derivation traces —
and all three pass. That is the point.

## 3. Meta-gate checks (4 goal + 9 principle)

| ID | Verifies | On failure |
|---|---|---|
| `G01` | Goal anchor present and well formed | `VETOED` |
| `G02` | Test set declared goal-derived; trace cites goal text; coverage from goal | `VETOED` |
| `G03` | No shared question bank masquerading as this project's test set | `VETOED` |
| `G04` | Test-set hash = recompute hash, 64-hex, distinct from goal hash | `VETOED` |
| `M01` | P1 layers side by side, no combined score | `UNKNOWN` |
| `M02` | P2 comparability stays `NOT_APPLICABLE` across projects | `UNKNOWN` |
| `M03` | P3 protocol with command / version / no injected clock | `UNKNOWN` |
| `M04` | P4 judgeable rate ≥ 0.9, non-placeholder references, ≥ 3 replays, holdout | `UNKNOWN` |
| `M05` | P5 not self-declared-only; author-independent probe present | `VETOED` |
| `M06` | P6 effort measured or disclosed blank, never a neutral midpoint | `UNKNOWN` |
| `M07` | P7 human-review losses listed | `UNKNOWN` |
| `M08` | P8 blanks well formed; negative control rejected | `UNKNOWN` |
| `M09` | P9 no grade, no rank, noise band declared | `VETOED` |

Decisions: `VETOED` · `NO_VETO_FOUND` ·
`NO_VETO_FOUND_PROVISIONAL` · `UNKNOWN` · `NOT_EVALUATED` ·
`NOT_COMPARABLE`. The first five are shared with the qualification gate so
the measurement grammar stays identical; `NOT_EVALUATED` is added for
snapshot projects that declare their measurement blank openly.

A `snapshot` project is **not** required to invent a test set. It runs the
public-repository hygiene gates and declares `NOT_EVALUATED`. Fabricating
questions for a goal-free asset would manufacture false certainty.

## 4. Project types

| Type | Needs |
|---|---|
| `executable` | A frozen goal-derived test set, an author-independent probe, and a recomputable report. |
| `content` | A goal-derived structure gate: counts, terminology, idempotence, link reachability. Not a scored test set. |
| `snapshot` | Hygiene gates plus an explicit `NOT_EVALUATED` blank. |

## 5. Negative results — recorded, do not retry

1. **Never copy the MCP 18-case fixed suite into another repository as its
   release test set.** It is a same-family comparison protocol.
2. **Never require a common question bank across projects.** Different goals
   imply different denominators; rescaling them is not valid.
3. **Never check question similarity as a quality signal.** Two good test
   sets can be completely different.
4. **Never introduce a grade, a rank or new weights.** The problem is the
   single-number form, not its coefficients.
5. **Never impute a neutral value for a missing measurement.**
6. **Never treat a liveness-only security case as evidence of safety.**
7. **Never run unconstrained probes on production systems** without a
   side-effect sandbox.
8. **Never treat marketing claims as hard contracts** without a
   `claim_source` anchor.
9. **Never use the synthetic examples as measurements.** `--demo` reports
   set `simulated_fixture: true`.

## 6. Boundaries and honest blanks

- This gate **audits a manifest**, not a running system. It does not execute
  tests, collect workflow traces, conduct human review or judge semantics.
- Hashes in the shipped examples are deterministic synthetic identities;
  they are **not** verified against a real test-set file on disk. A real
  `verify_command` must recompute and compare them.
- No CI wiring, no side-effect sandbox, no soft-claim source anchor and no
  real workflow-trace collector ship yet. Until they do,
  `NO_VETO_FOUND_PROVISIONAL` is the strongest available outcome.
- The rule layer makes 0 model calls, 0 network requests and 0 database
  writes, and injects no wall-clock timestamp, so identical inputs give
  byte-identical reports.
- No Streamlit page was added; `core/scoring.py` and the 18-case baseline
  are unchanged.

## 7. Running it

```bash
# Synthetic worked examples (verification only, not measurements)
python tools/release_gate_check.py --demo

# One repository's manifest
python tools/release_gate_check.py --check path/to/RELEASE_CHECK.json --fail-on-veto

# A directory of manifests
python tools/release_gate_check.py --dir path/to/manifests --out out_dir

# Green regression first, then adversarial probes and a negative control
python tools/verify_release_gate.py
```

Current self-check: **green regression, 30+ adversarial probes and one
negative-control repository**. The probes break exactly one invariant each
(removed goal anchor, template trace, shared question bank, copied hash,
hidden losses, injected clock, missing holdout, grade/rank fields, …) and
assert the gate refuses. A gate that never rejects is not a gate.
