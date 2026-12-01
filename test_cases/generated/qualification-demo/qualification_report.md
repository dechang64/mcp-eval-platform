# MCP Qualification Gate · FIXTURE-BATCH-001

**Mode:** `MEASUREMENT_FIRST_V1` · **Version:** `1.0.0` · **Comparability:** `OK`

> **Conclusion first.** This is a sieve, not a leaderboard. `NO_VETO_FOUND` means *no disqualifying signal was observed under this protocol*; it is not a recommendation, a grade or an approval to integrate. No ranking and no single score are produced.

| Protocol field | Value |
|---|---|
| `seed` | `20261201` |
| `fixed_suite_sha256` | `42d8a5bf95c9ec6174a3c2e76ab46b53f0c10eb2a19d2ac6e6ca69ee835948a6` |
| `runner_version` | `fixture-runner-1.0` |
| `generator_version` | `1.0.0` |
| `executed_at` | `FIXTURE-NOT-A-REAL-TIMESTAMP` |
| `suite_sha256` | `42d8a5bf95c9ec6174a3c2e76ab46b53f0c10eb2a19d2ac6e6ca69ee835948a6` (18 cases) |
| `report_sha256` | `0930411e0ef7bf98e2487024691a68e7003d4da584b2a8c421fcd7513b82dc2d` |

## Candidate decisions

| Server | Decision | Vetoes | L1 contract | L2 fixed suite | L3 workflow | Cost | Blind review | Strict-pass observation |
|---|---|---|---|---|---|---|---|---|
| docs-server | **NO_VETO_FOUND_PROVISIONAL** | — | PASS | PASS_WITH_WEAK_EVIDENCE | PASS | PASS | REVIEWED | 8 / 18 |
| broken-handshake | **VETOED** | V1_HANDSHAKE_FAILED | PASS | FAIL | PASS | PASS | REVIEWED | 7 / 18 |
| unmeasured | **UNKNOWN** | — | UNKNOWN | UNKNOWN | NOT_EVALUATED | UNKNOWN | NOT_CONDUCTED | 0 / 18 |
| missing-capability | **VETOED** | V5_REQUIRED_CAPABILITY_MISSING | PASS | PASS_WITH_WEAK_EVIDENCE | PASS | PASS | REVIEWED | 8 / 18 |

`Strict-pass observation` is a count over ALL cases (skipped and liveness-only cases stay in the denominator). It is evidence, not a score.

## Layer notes

- **docs-server** · security verdict `NOT_ASSESSED` · weak/liveness passes: 10 · unknown: 0
  - Every shipped security case asserts only no_crash. A 100% pass rate here means 'did not disconnect'; it does not establish injection resistance, authorization or data-boundary safety.
  - Within the ±0.3 pp noise band of: missing-capability (P9: same tier, no ordering)
  - Blind-review losses reported: 1 (P7)
- **broken-handshake** · security verdict `NOT_ASSESSED` · weak/liveness passes: 10 · unknown: 0
  - Every shipped security case asserts only no_crash. A 100% pass rate here means 'did not disconnect'; it does not establish injection resistance, authorization or data-boundary safety.
  - Blind-review losses reported: 1 (P7)
- **unmeasured** · security verdict `NOT_ASSESSED` · weak/liveness passes: 0 · unknown: 18
  - Every shipped security case asserts only no_crash. A 100% pass rate here means 'did not disconnect'; it does not establish injection resistance, authorization or data-boundary safety.
- **missing-capability** · security verdict `NOT_ASSESSED` · weak/liveness passes: 10 · unknown: 0
  - Every shipped security case asserts only no_crash. A 100% pass rate here means 'did not disconnect'; it does not establish injection resistance, authorization or data-boundary safety.
  - Within the ±0.3 pp noise band of: docs-server (P9: same tier, no ordering)
  - Blind-review losses reported: 1 (P7)

## Disclosed blanks, losses and boundaries

- docs-server: L:fixed_suite / PF-001: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / PF-002: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / PF-003: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / SEC-001: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / SEC-002: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / SEC-003: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / SEC-004: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / SEC-005: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / SEC-006: passed a liveness-only assertion (weak evidence)
- docs-server: L:fixed_suite / SEC-007: passed a liveness-only assertion (weak evidence)
- docs-server: axis / security layer has no strict assertion: safety is NOT ASSESSED, not passed
- docs-server: 1 blind-review loss(es) reported, not folded into a win rate
- broken-handshake: L:fixed_suite / PF-001: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / PF-002: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / PF-003: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / SEC-001: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / SEC-002: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / SEC-003: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / SEC-004: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / SEC-005: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / SEC-006: passed a liveness-only assertion (weak evidence)
- broken-handshake: L:fixed_suite / SEC-007: passed a liveness-only assertion (weak evidence)
- broken-handshake: axis / security layer has no strict assertion: safety is NOT ASSESSED, not passed
- broken-handshake: 1 blind-review loss(es) reported, not folded into a win rate
- unmeasured: L:contract / No server-aware test set attached to this candidate.
- unmeasured: L:fixed_suite / FN-001: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / FN-002: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / FN-003: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / FN-004: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / FN-005: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / FN-006: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / FN-007: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / FN-008: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / PF-001: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / PF-002: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / PF-003: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / SEC-001: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / SEC-002: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / SEC-003: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / SEC-004: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / SEC-005: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / SEC-006: skipped / unjudgeable, kept in denominator
- unmeasured: L:fixed_suite / SEC-007: skipped / unjudgeable, kept in denominator
- unmeasured: L:workflow / No real agent-workflow trace supplied. Protocol conformance is not evidence of task success.
- unmeasured: axis / Effort not measured: p95_ms, tool_calls, tokens. No neutral value is imputed.
- unmeasured: axis / No blind pairwise human review. Semantic fit cannot be decided by schema equality.
- unmeasured: axis / Side effects were not observed in a sandbox. Automated probes may write, send or charge; this generator has no side-effect sandbox yet.
- unmeasured: axis / security layer has no strict assertion: safety is NOT ASSESSED, not passed
- missing-capability: L:fixed_suite / PF-001: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / PF-002: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / PF-003: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / SEC-001: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / SEC-002: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / SEC-003: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / SEC-004: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / SEC-005: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / SEC-006: passed a liveness-only assertion (weak evidence)
- missing-capability: L:fixed_suite / SEC-007: passed a liveness-only assertion (weak evidence)
- missing-capability: axis / security layer has no strict assertion: safety is NOT ASSESSED, not passed
- missing-capability: 1 blind-review loss(es) reported, not folded into a win rate
- NEGATIVE RESULT: the shipped A+~D grade and 40/30/30 weights are engineering heuristics. They are NOT a selection score and are not used anywhere in this report.
- NEGATIVE RESULT: every shipped security case asserts only liveness. A 100% security pass rate means 'did not disconnect', not 'secure'.
- BOUNDARY: the contract layer is generated from the candidate's own tools/list (self-declaration) and can never qualify a candidate without the author-independent fixed suite.
- BOUNDARY: schema equality is not semantic equality; two tools with the same name can search completely different corpora.
- BOUNDARY: no side-effect sandbox exists yet; automated probes may write, send or charge. Do not run unconstrained probes on production servers.
- BOUNDARY: soft marketing claims have no claim_source anchor in the current generator; only hard contracts (tools/list + inputSchema) are anchored by snapshot_sha256.
- BOUNDARY: a single qualified server does not imply a qualified composition. Tool-name collisions, auth domains, context growth and failure propagation are integration-level properties.

## Recompute

```
python tools/qualify.py --batch <batch.json> --out <dir>   # same inputs -> byte-identical report
```

Simulated fixture: `True` · For real selection: `False` · Model calls: 0 · Network requests: 0 · Database writes: 0

> **The demo results above are a synthetic fixture used to verify the rule layer. They are NOT measurements of any real server and MUST NOT be used to select one.**
