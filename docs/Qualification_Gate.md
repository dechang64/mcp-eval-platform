# Qualification Gate — measurement-first MCP selection

**Status:** implemented, offline, deterministic. `core/qualification.py` ·
`tools/qualify.py` · `tools/verify_qualification.py` ·
`qualification/example_requirement.json` ·
`test_cases/generated/qualification-demo/`.

## Conclusion first

This feature answers one question: **"Has this candidate shown a
disqualifying signal under a comparable, reproducible protocol?"** It turns
blind selection into a sieve. It does **not** produce a grade, a rank, a
recommendation or a winner.

`NO_VETO_FOUND` means *no disqualifying signal was observed*. It never means
"safe to integrate". The durable contribution is a method for measuring, not
a single score — that sentence is the closing claim of the supplied teaching
deck (slide 17), and it is the design constraint for everything below.

No page was added to the Streamlit app, `core/scoring.py` was not modified,
and the existing 18-case baseline is unchanged.

---

## 1. Source and scope

The nine rules below come from the **measurement methodology** in the two
supplied documents: the technical report preview PDF (58 pages) and the
17-slide teaching deck with speaker notes. Page references are to the text
extraction of those supplied files, not to a separately published edition.

Only the **method** is borrowed:

- None of the report's scores, benchmarks, leaderboards or thresholds are used
  as selection evidence here.
- The report itself states that its harnesses and datasets are not released
  (only checkpoints), so independent replication of its results is limited.
  No such replication is claimed.
- Two known problems with the supplied teaching deck are **not** carried over:
  its speaker notes are cyclically misaligned by about eight slides, and it
  is a teaching summary, not a normative standard.

Two earlier web-search hits about weighted scoring and "four capability
pillars" were **discarded**: they are third-party commentary and are not this
methodology. Do not reintroduce them as authoritative.

---

## 2. Principle → platform rule → state

| # | Principle (source) | Platform rule | State |
|---|---|---|---|
| P1 | Three evaluation layers + effort as a fourth cross-cutting axis (deck 4, 17; PDF §5.1/§5.2/§5.4) | Report `contract` / `fixed_suite` / `workflow` side by side, plus `cost`, `blind_review`, `side_effects`; never fold them into one number | **Done.** Workflow layer is a disclosed blank unless real traces are supplied |
| P2 | All candidates share one strictly identical evaluation setting (PDF p.28 Table 1: *"share the same evaluation setting"*; deck 5) | `check_comparability()` requires one seed, one suite hash, one runner version, one generator version. A mismatch makes the whole batch `NOT_COMPARABLE` and every candidate fail-closed | **Done.** `modules/compare.py` still uses each server's latest run; do not use that page for qualification decisions |
| P3 | Report the protocol, not only the outcome (deck 16-1; PDF p.37, re-running competitors to *"standardiz[e] the configuration"*) | Every report carries protocol fields, suite hash, report hash and a recompute command | **Done.** No wall-clock timestamp is injected, so identical inputs give byte-identical files |
| P4 | Noise-tolerant tasks with strict verifiers (deck 7, 16-2; deterministic verifier used for code/math tasks) | `MIN_REPEATS = 3` and an explicit `rubric_verified` flag before a workflow trace counts; every case is tagged `STRICT` / `PARTIAL` / `WEAK` | **Done.** The shipped security runner remains liveness-only (see §4) |
| P5 | An internal harness must be paired with an author-independent set (deck 3, 11; PDF p.39 on *"MCPAtlas and Toolathlon"* — performing well *"not only on internal frameworks"*) | The server-aware layer is generated from the candidate's own `tools/list`. It is marked `self_declared=True` and **can never qualify a candidate alone**; the fixed 18-case suite is reported beside it as the generalization check | **Done and exercised:** the negative-control candidate has an all-green contract layer and is still `VETOED` by the fixed suite |
| P6 | Effort / cost is a controlled axis; never report a peak alone (deck 8, 15, 17-3) | `p95_ms`, `tool_calls`, `tokens` are required; a missing value is `UNKNOWN` with `score_equivalent = None` | **Done.** `core/scoring.py::_perf_score` still returns 50 for missing data; that behaviour is left untouched but barred from selection |
| P7 | Real-use alignment, blind pairwise review, explicit loss reporting (PDF §5.4 p.41–42 *"Annotators blindly assessed"*; deck 12, 13, 16-4) | `blind_review` records wins / ties / losses; losses are printed in the report and in disclosures, never collapsed into a win rate. No auto-ranking of semantics | **Done for reporting.** Conducting the review remains a human task |
| P8 | Reproducibility as infrastructure; disclose blanks; fail closed (deck 14, 16; PDF §3.3 on bitwise determinism, WAL and deterministic replay; PDF p.37 openly reporting an unavailable competitor API) | `skipped` → `UNKNOWN` and stays in the denominator; missing layers are named blank cells; incomplete blind review is `UNKNOWN`; instrument failure is never relabelled as server failure | **Done.** Decision vocabulary includes `UNKNOWN`, `NOT_COMPARABLE` and `NO_VETO_FOUND_PROVISIONAL` |
| P9 | Differences inside the noise band are the same tier (PDF p.28, ±0.3; deck 5) | `NOISE_BAND_PCT = 0.3`; candidates within the band are listed as `equivalent_within_noise_band`. No ordering is emitted | **Done.** The report declares `no_grade = true` and `no_rank = true` |

---

## 3. What the rule layer actually outputs

| Decision | Meaning |
|---|---|
| `VETOED` | At least one hard disqualifying signal (`V1` handshake, `V2` tools/list, `V3` declared tool unreachable, `V4` invalid args accepted, `V5` required capability missing, `V6` side effect outside allowlist, `V7` effort limit exceeded) |
| `NO_VETO_FOUND` | All layers evaluated, no veto observed |
| `NO_VETO_FOUND_PROVISIONAL` | No veto, but at least one blank layer (workflow, effort, blind review, side effects, or the security axis) |
| `UNKNOWN` | Evidence insufficient to decide |
| `NOT_COMPARABLE` | Batch violates the single-setting rule |

`strict-pass observation` is a **count** of strict-assertion passes over all 18
cases. Skipped cases and liveness-only cases stay in the denominator. It is
evidence, not a score.

Layers are never combined. There are no weights anywhere in the requirement
spec — see `qualification/example_requirement.json`. A requirement is a set of
gates, not a ranking function.

---

## 4. Negative results — recorded, do not retry

These are outcomes of reading the existing code. They are deliberately *not*
patched here, because patching them would change the shipped scoring baseline.
They are listed so nobody reintroduces them into selection.

1. **Do not use `core/scoring.py` `overall` / A+–D / 40·30·30 as a selection
   score.** Those weights are the platform author's engineering heuristics,
   not an agent's requirement function. README already says numeric thresholds
   are heuristics, not standard requirements. **Do not try to "fix" it by
   adding new weights** — the problem is the single-number form, not the
   coefficients.
2. **Do not impute a neutral value for missing measurements.**
   `_perf_score()` returns 50 when no p95 data exists, which disguises "not
   measured" as "medium" and lets untested candidates into a shortlist.
3. **Do not treat `sec_pct = 100` as "secure".** All seven shipped security
   cases assert only `no_crash`. `check_expected()` returns pass as long as
   the server stayed connected; a timeout with the process alive also passes.
   The gate therefore reports `security_verdict: NOT_ASSESSED` and downgrades
   the candidate to provisional.
4. **Do not rescale runs with different denominators.** README's denominator
   note (15-case historical run vs today's 18 cases) already documents why.
   The qualification gate refuses mixed batches instead of normalising them.
5. **Do not run unconstrained probes on production servers.** The generator
   has no side-effect classification or sandbox. A happy-path probe may write
   to a database, send mail or incur charges. `side_effects: null` is
   reported as `UNKNOWN` until a sandbox exists.
6. **Do not treat marketing claims as hard contracts.** Only `tools/list` and
   `inputSchema` are anchored by `snapshot_sha256`. Soft claims ("supports
   multi-turn context") have no `claim_source` anchor, so an apparent
   inconsistency cannot distinguish a product defect from stale material.
7. **Do not use the demo as a measurement.** `--demo` is a synthetic fixture
   for verifying the rule layer. Its reports state
   `simulated_fixture: true` and `for_real_selection: false`.

---

## 5. Boundaries

### 5.0 Scope boundary — the common baseline is not a release test set

The 18-case `fixed_suite` exists for **one** situation: a batch of candidates
that all belong to the same contract family (every candidate is an MCP server)
and are being compared side by side. It is a *comparison protocol*, not a
project test set. It must not be copied into another repository as that
repository's release test set, and it must not be used to judge projects with
different goals.

P2 ("one strictly identical evaluation setting") means **control variables are
fixed inside one comparison batch**: one seed, one suite hash, one runner
version, one denominator. It does not mean all projects take the same exam.
Across projects, `check_comparability()` cannot be satisfied at all — the
correct outcome is `NOT_COMPARABLE`, not a shared question bank.

For a release gate, every project's test set is a function of its own goal:

    TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)

What is global is the measurement grammar: P1–P9, the decision vocabulary,
evidence classes, fail-closed blanks and the report protocol. The gate audits
whether a test set was derived from its goal and is reproducible; it never
checks whether questions resemble those of another project. See
`docs/Release_Gate.md`.

- **Schema is not semantics.** Two servers both exposing `search_docs` may
  search entirely different corpora. Semantic fit stays a human decision.
- **A qualified server is not a qualified composition.** Tool-name
  collisions, auth domains, context growth and failure propagation are
  integration-level properties.
- **Compliance, licensing and cost policy are out of scope** for an automated
  veto.
- **Selection is a CI gate, not a one-off leaderboard.** A server upgrade
  invalidates the snapshot hash and requires a fresh batch.
- **Evaluation independence.** The rule layer makes 0 model calls and 0
  network requests. A candidate cannot influence the distribution of its own
  test set through prompting; a model may supply candidates elsewhere, but
  quotas, deduplication, holdout and gates stay in the rule layer.

---

## 6. Running it

```bash
# Synthetic fixture (verification only, not a measurement)
python tools/qualify.py --demo

# A real batch collected from your own runs
python tools/qualify.py --batch my_batch.json --out out_dir --fail-on-veto

# Independent self-check: green regression, then adversarial probes
python tools/verify_qualification.py
```

Current self-check result: **116 green checks, 28 adversarial probes,
6 negative-control servers**. The probes deliberately break one invariant at
a time (mixed suite hash, differing seed, missing effort data, hidden review
losses, single replay, invalid instrument, skipped handshake, …) and assert
the gate actually refuses. A gate that never rejects anything is not a gate.

### Input contract

`--demo` writes a complete, fully populated example to
`test_cases/generated/qualification-demo/qualification_batch.json`. Copy it as
a template. Minimal shape:

```json
{
  "batch_id": "B-001",
  "protocol": {
    "seed": 20261201,
    "fixed_suite_sha256": "<hash of test_cases/test_suites.json>",
    "runner_version": "your-runner-1.0",
    "generator_version": "1.0.0",
    "executed_at": "2026-12-01T12:00:00Z"
  },
  "requirement": {"required_capabilities": ["search_docs"],
                  "latency_p95_ms_max": 800, "max_tool_calls": 20,
                  "side_effect_allowlist": []},
  "candidates": [{
    "server_id": "docs-server",
    "snapshot": {"tools": [{"name": "search_docs",
                            "inputSchema": {"required": ["query"]}}]},
    "fixed_suite": {"suite_sha256": "<same hash>",
                    "results": [{"case_id": "FN-001", "status": "passed"}]},
    "contract": {"result": {"all_gates_pass": true,
                            "generator_version": "1.0.0", "model_calls": 0,
                            "items_sha256": "...", "items": []},
                 "executed": [{"case_id": "AT-001", "status": "passed"}]},
    "workflow": {"traces": [{"trace_id": "WF-001",
                             "repeats": ["passed", "passed", "passed"],
                             "rubric_verified": true}]},
    "cost": {"p95_ms": 220, "tool_calls": 7, "tokens": 1500},
    "blind_review": {"conducted": true, "wins": 4, "ties": 2, "losses": 1,
                     "loss_notes": ["..."]},
    "side_effects": []
  }]
}
```

Where each field comes from in this repository:

| Field | Source |
|---|---|
| `protocol.fixed_suite_sha256` | `core.qualification.load_suite()["sha256"]` |
| `fixed_suite.results` | `core.results_store.get_results(run_id)` — map `case_id`, `status`, `category`, `duration_ms` |
| `snapshot` | `tools/snapshot_mcp.py` (real `tools/list` introspection) |
| `contract.result` | `tools/generate_testset.py` output, plus the executed results of that generated suite |
| `workflow`, `cost`, `blind_review`, `side_effects` | Upstream real runs and human review; leave absent to get an honest blank |

**All candidates in one batch must come from the same execution window.** If
they do not, the report says `NOT_COMPARABLE` and no decision is emitted.
That is intentional.

### Recompute

The report contains `report_sha256`, computed over all other fields, and a
recompute command. With the same batch and suite, `tools/qualify.py` produces
byte-identical `qualification_report.json` and `.md`. No timestamp, no random
seed drawn at runtime, no model call.
