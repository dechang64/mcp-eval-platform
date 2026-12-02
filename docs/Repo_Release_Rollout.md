# Per-repository release checks — rollout

**Status:** prepared offline, deterministic, not yet a certification.
`core/repo_release.py` · `tools/prepare_repo_release.py` ·
`tools/verify_repo_release.py` · `release_gate/verify_template.py` ·
`release_gate/principles.json` (the only shared file).

## Conclusion first

**The measurement grammar is global; the exam is not.** 45 local repository
copies were scanned (43 public `fork=false` repositories plus 2 private
copies). 38 were judged applicable and received their own goal-derived test
set; 7 were left untouched with a written reason. Every applicable repository
has a distinct test-set hash. There is no shared question bank, no grade, no
ranking and no cross-project comparison of questions.

```
TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)
```

| Layer | Shared? | Where |
|---|---|---|
| Measurement principles P1–P9, decision vocabulary, evidence classes, fail-closed blanks | **Yes, one file** | `release_gate/principles.json`, sha256 `c8ee0966…22edb` |
| Goal anchor, goal-derived test set, hash, derivation trace, disclosed blanks | **No, one per repository** | `RELEASE_CHECK.json` in each repository |
| Self-contained verifier | No, but identical code template | `release_check.py` in each repository |

## 1. Applicability — "if applicable" is a rule, not a judgement call

A repository is prepared only when it has **a declared goal that can anchor a
measurement**. The rule is implemented in `core/repo_release.classify()` and
recomputed on every run:

| Condition | Outcome |
|---|---|
| No goal statement in README / package metadata | `NOT_APPLICABLE` — inventing questions for a goal-free asset manufactures false certainty |
| No readable git HEAD (no frozen version) | `NOT_APPLICABLE` |
| Personal profile page with ≤3 code files | `NOT_APPLICABLE` — a self-introduction is not a project goal |
| Declared goal, no code files | `APPLICABLE`, `content` — a structure gate, not a scored behavioural suite |
| Declared goal + locatable as-built contract | `APPLICABLE`, `executable` |

The 7 not-applicable repositories were: `AIBT2026`, `dgy-treehole`,
`dechang64`, `dechang64.github.io`, `reading-fl`, `streamlit-cloud`,
`video-delivery`. Forks are excluded from the scope entirely.

## 2. What each applicable repository receives

| File | Purpose |
|---|---|
| `RELEASE_CHECK.json` | This project's goal anchor, test-set hash, derivation trace, layers, verification command and disclosed blanks |
| `test_cases/release/<project_id>.items.json` | The actual test set: items with STRICT reference outputs, nine gates, holdout, fixed seed |
| `release_check.py` | Self-contained verifier (stdlib only), so the repository can recompute without this platform |
| `RELEASE_GATE.md` | Human-readable summary, recompute command and honest boundaries |

Recompute inside any repository:

```bash
python release_check.py --verify
```

It recomputes the test-set hash, checks the shared principles hash, replays
three times for idempotence and runs three negative controls (shared question
bank → `G03`, tampered hash → `G04`, injected grade → `M09`). A tampered
manifest must come back `VETOED`.

## 3. How the questions come from the goal, not from a bank

`core/repo_release.py` reads each repository's own snapshot and derives:

* **happy_path** — one item per capability bullet extracted from *that* README,
  quoting that repository's goal statement;
* **boundary** — declared quantities (module/endpoint/role counts) from that
  README, or a fallback boundary taken from the frozen tracked-file count;
* **negative** — missing-required-input assertions over real entrypoints, or a
  goal-anchor tamper assertion when no entrypoint exists;
* **author_independent** — function/class/route/CLI signatures read from the
  code, ignoring README claims entirely;
* **safety** — hard-coded credential pattern scan and CI/test presence, both
  reported as static facts.

Every item carries a STRICT `reference_output` taken from the snapshot. When a
class has no supporting evidence in a repository, the generator fills coverage
from that repository's own as-built facts — it never copies a question from
another project. Cross-repository uniqueness is asserted, not assumed.

## 4. Verification protocol

```bash
python tools/prepare_repo_release.py --source-list <local paths> \
    --out-root packages/ --summary summary.json
python tools/prepare_repo_release.py --source-list <local paths> \
    --out-root packages_replay/ --summary summary_replay.json
python tools/verify_repo_release.py --summary summary.json \
    --packages packages/ --idempotence-dir packages_replay/ \
    --report verification_report.md
```

Checks: every self-contained verifier passes; every manifest also passes the
platform's real `core/release_gate.py`; test-set hashes are unique; no prompt
is identical across repositories; goals are not one copied template; one shared
principles hash everywhere; not-applicable repositories produced nothing;
re-generation is byte-identical; a deliberately shared suite is `VETOED`;
generated artefacts contain no credentials; the new tool files compile.

Green regression first, then adversarial probes, then a negative control. A
gate that never rejects is not a gate.

## 5. Honest boundaries — read before interpreting any decision

* These are **static contract assertions**, not executed behavioural tests.
  No item was run against a running system; semantics and product quality were
  not judged.
* Runtime execution, workflow traces, effort measurement, human blind review,
  side-effect sandbox and soft-claim source anchors are **disclosed blanks**.
  The strongest available decision is therefore
  `NO_VETO_FOUND_PROVISIONAL` — never "certified to release".
* `NO_VETO_FOUND` means *no disqualifying signal in this project's own
  measurement protocol*, not a grade.
* The 18-case MCP `fixed_suite` remains a same-family comparison protocol. It
  is never copied here as a release test set.
* The rule layer makes 0 model calls, 0 network requests, 0 database writes
  and injects no wall-clock timestamp.
* `snapshot` / goal-free repositories declare their blank openly instead of
  receiving synthetic questions.

## 6. Negative results — recorded, do not retry

1. Do not require one question bank across repositories; different goals imply
   different denominators.
2. Do not check question similarity as a quality signal.
3. Do not fabricate questions for a repository with no declared goal.
4. Do not impute neutral values for missing effort or human review.
5. Do not introduce grades, ranks or combined scores.
6. Do not use these manifests as measurements of the product itself.
