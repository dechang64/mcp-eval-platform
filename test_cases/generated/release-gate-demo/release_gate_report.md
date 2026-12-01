# Release gate report

Mode: `GOAL_DERIVED_RELEASE_GATE_V1` v1.0.0 · principles `1.0.0`

Rule: `TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)`

Measurement principles are global; each test set is derived from its own project goal. No common question bank, no grade, no ranking, and no cross-project comparison of questions.

Decisions: `{'NO_VETO_FOUND_PROVISIONAL': 3}`

| Project | Type | Decision | Vetoes | Unknowns | Blanks |
|---|---|---|---|---|---|
| example-courseware | content | `NO_VETO_FOUND_PROVISIONAL` | - | - | 2 |
| example-fl-prototype | executable | `NO_VETO_FOUND_PROVISIONAL` | - | - | 1 |
| example-mcp-platform | executable | `NO_VETO_FOUND_PROVISIONAL` | - | - | 1 |

## Per-check detail

### example-courseware — `NO_VETO_FOUND_PROVISIONAL`

| Check | Result | Detail |
|---|---|---|
| G01 | PASS | goal anchor fields: statement / source / sha256 / frozen date |
| G02 | PASS | generated_from_goal=true; 4/4 trace lines cite goal text; coverage_source=goal_anchor |
| G03 | PASS | cross_project_shared=False; common_baseline.used=False |
| G04 | PASS | testset hash == recompute hash, both 64-hex, and distinct from goal hash |
| M01 | PASS | P1 layers reported separately; no combined score |
| M02 | PASS | P2 comparability scope=NOT_APPLICABLE (cross-project stays NOT_APPLICABLE) |
| M03 | PASS | P3 protocol: command / runner version / no injected clock |
| M04 | PASS | P4 judgeable_rate=1.0, refs=STRICT, repeats=3, holdout=1 |
| M05 | PASS | P5 self_declared_only=False; author_independent_probe=True |
| M06 | PASS | P6 effort measured or disclosed as a blank (never imputed) |
| M07 | PASS | P7 human-review losses explicitly listed or blank disclosed |
| M08 | PASS | P8 disclosures well formed; negative control present and rejected |
| M09 | PASS | P9 no grade / no rank / noise band declared |

Disclosed blanks: effort, human review

### example-fl-prototype — `NO_VETO_FOUND_PROVISIONAL`

| Check | Result | Detail |
|---|---|---|
| G01 | PASS | goal anchor fields: statement / source / sha256 / frozen date |
| G02 | PASS | generated_from_goal=true; 3/3 trace lines cite goal text; coverage_source=goal_anchor |
| G03 | PASS | cross_project_shared=False; common_baseline.used=False |
| G04 | PASS | testset hash == recompute hash, both 64-hex, and distinct from goal hash |
| M01 | PASS | P1 layers reported separately; no combined score |
| M02 | PASS | P2 comparability scope=NOT_APPLICABLE (cross-project stays NOT_APPLICABLE) |
| M03 | PASS | P3 protocol: command / runner version / no injected clock |
| M04 | PASS | P4 judgeable_rate=1.0, refs=STRICT, repeats=3, holdout=1 |
| M05 | PASS | P5 self_declared_only=False; author_independent_probe=True |
| M06 | PASS | P6 effort measured or disclosed as a blank (never imputed) |
| M07 | PASS | P7 human-review losses explicitly listed or blank disclosed |
| M08 | PASS | P8 disclosures well formed; negative control present and rejected |
| M09 | PASS | P9 no grade / no rank / noise band declared |

Disclosed blanks: human review

### example-mcp-platform — `NO_VETO_FOUND_PROVISIONAL`

| Check | Result | Detail |
|---|---|---|
| G01 | PASS | goal anchor fields: statement / source / sha256 / frozen date |
| G02 | PASS | generated_from_goal=true; 2/3 trace lines cite goal text; coverage_source=goal_anchor |
| G03 | PASS | cross_project_shared=False; common_baseline.used=False |
| G04 | PASS | testset hash == recompute hash, both 64-hex, and distinct from goal hash |
| M01 | PASS | P1 layers reported separately; no combined score |
| M02 | PASS | P2 comparability scope=NOT_APPLICABLE (cross-project stays NOT_APPLICABLE) |
| M03 | PASS | P3 protocol: command / runner version / no injected clock |
| M04 | PASS | P4 judgeable_rate=1.0, refs=STRICT, repeats=3, holdout=1 |
| M05 | PASS | P5 self_declared_only=False; author_independent_probe=True |
| M06 | PASS | P6 effort measured or disclosed as a blank (never imputed) |
| M07 | PASS | P7 human-review losses explicitly listed or blank disclosed |
| M08 | PASS | P8 disclosures well formed; negative control present and rejected |
| M09 | PASS | P9 no grade / no rank / noise band declared |

Disclosed blanks: workflow traces

## Boundaries

- A decision here audits the test set, not the product. It is not a certification or a recommendation.
- The MCP 18-case fixed suite is a same-family comparison protocol; it must never be copied here as a release test set.
- `NO_VETO_FOUND_PROVISIONAL` is the strongest outcome while any blank (workflow traces, effort, human review, side effects) remains.
- This rule layer made 0 model calls, 0 network requests and 0 database writes; no wall-clock timestamp is injected.

Report sha256: `b3938df68048839e58bf82fe49212cae920cf5745d35b51c86ce6041ce6edc31`
