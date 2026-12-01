# Server-aware test-set generation

## Why the platform needed this page

The shipped suite (`test_cases/test_suites.json`, 18 cases) is deliberately
**server-agnostic**. Its `{first_tool}` placeholders prove that *a* tool
answered, that a bad call produces an error and that the process survived an
injected string. They cannot answer any question about the server you are
actually evaluating:

- does `add` reject a missing `b`?
- does `search_docs` accept only the two declared `mode` enum values?
- is a 10,000-character `query` bounded, or does it hang the server?
- is every declared tool reachable, or only the first one?

A fixed suite cannot know this. A **server-aware** set is generated from the
`tools/list` introspection of the server under test, so the test set changes
when the server's contract changes. This is the missing link between
"register a server" and "run tests": the platform could execute cases, but it
could not *design* them for the registered server.

This is a teaching/engineering feature, not a standards claim. The nine gates,
the 6/6/6/6 target, the entropy floor and the holdout split are this
repository's own implementation parameters.

## Pipeline

```
  tools/snapshot_mcp.py   (optional: connect to a real MCP server)
            │  writes <server>.snapshot.json
            ▼
  tools/generate_testset.py  /  🧪 Auto TestSet page
            │  pure function of (snapshot, seed, quota)
            ▼
  <id>.suite.json   <id>.merged.json   <id>.hiagent.csv   <id>.manifest.json
            │                                   │
            ▼                                   ▼
  ▶️ Test Runs (local)                 new HiAgent evaluation set
```

Three ways to supply the snapshot:

| Source | Command / UI | Network |
|---|---|---|
| Real server (stdio / SSE) | `python tools/snapshot_mcp.py --name my-server --command python --args test_server.py --out snap.json` | connects to the server once |
| Upload or paste `tools/list` JSON | `tools/generate_testset.py --snapshot snap.json`, or the web page | none |
| Built-in synthetic example | `python tools/generate_testset.py --demo --merge`, or the web page | none |

The generator itself **never connects to a server, calls a model, writes to
the database or needs an API key**. That is why the web page also works in the
hosted read-only demo: it computes in memory and offers downloads only.

## What "reasonable distribution" means here

| Axis | Vocabulary |
|---|---|
| Item class | `happy_path`, `boundary`, `negative`, `safety` |
| Risk tag | `schema_violation`, `injection`, `resource_exhaustion`, `state_consistency`, `capability_mismatch` |
| Component | `initialize`, `tools`, `resources`, `prompts` |
| Probe | tool × required field × type × boundary × injected value, named in `anchor` |

The target is **6 items per class (24 total)**, scaled up with the number of
tools. Two coverage duties can raise an individual class quota:
`happy_path` must reach every tool plus the capability cases, and `negative`
must name every required field. If a small server cannot supply the quota,
the effective quota is capped by its candidate pool and `quota_adapted` is
recorded in the manifest as a negative result — the gate is never quietly
lowered.

Nine gates are computed from the items themselves (no model in the loop):

| Gate | Check |
|---|---|
| G01 | snapshot has tools and parseable schemas |
| G02 | every class meets its coverage-driven quota |
| G03 | every tool is covered |
| G04 | every required field has a named negative case |
| G05 | declared JSON types are reachable (schema reachability, **not** per-value probing) |
| G06 | all five risk tags appear |
| G07 | no near-duplicate inside a `(tool, class)` group (3-gram Jaccard < 0.85); no global exact duplicates |
| G08 | every item carries `pass_criterion`, `fail_signal`, `anchor`, `expected` and a shape `reference_output` |
| G09 | one fixed-seed holdout per class and class entropy >= 1.95 bits |

**G07 is scoped to `(tool, class)` groups on purpose.** The same question
template applied to a different tool is a different test, not a duplicate.
An earlier global threshold starved servers whose tools share a schema — a
recorded negative result that led to this fix.

Selection uses deterministic scarcity weighting: a candidate opening an empty
coverage cell (new tool, new risk, new required field) outranks one adding
volume to a full cell. A hard +40 bonus for a still-uncovered required field
makes G04 a selection duty rather than an after-the-fact wish.

## Reference answers: what they are and are not

`reference_output` uses **`RUBRIC_SHAPE_V1`**: the expected *shape* of a
response (`is_error == False`, non-empty content, server stays responsive),
a structured validation error, or graceful survival of a hostile input.
It is a behaviour contract, **not** a literal gold answer.

An exact gold answer requires an as-built deterministic replay of a frozen
server implementation (the approach used by the ISA104 self-built MVP test
sets). A `tools/list` snapshot cannot provide that. Therefore every generated
row declares:

```
MODE=RUBRIC_SHAPE_V1; MODEL_CALLS=0; PRD=NOT_APPLICABLE;
FOR_STUDENT_GRADING=NO; FROZEN=NO; REVIEW_BEFORE_FREEZE=YES
```

Do **not** use a generated set to grade students, and do not describe it as a
verified answer key. Freeze it only after a human reviews the questions against
the server's real contract.

## Where a model may (and may not) participate

A model can supply **candidates only**:

```bash
python tools/generate_testset.py --snapshot snap.json --extra my_candidates.json
```

`my_candidates.json` is a list of objects with `item_class`, `input` and
optionally `tool`, `risk_tag`, `component`, `arguments`, `pass_criterion`,
`fail_signal`, `anchor`. Any source may produce it, including an LLM. External
candidates are normalised, clipped to the official vocabularies, deduplicated
and passed through the **same nine gates**; malformed rows are dropped, never
guessed. The rule layer alone owns distribution, dedup, repair, holdout and
all claims about coverage. Default runs make **0 model calls**; the hosted
demo makes 0 model calls by construction.

## Outputs

| File | Purpose |
|---|---|
| `<id>.suite.json` | `functional` + `security` cases with fields `core/test_runner.py` already understands |
| `<id>.merged.json` | shipped 18 cases + generated cases (no ID collision; performance suite untouched) |
| `<id>.hiagent.csv` | UTF-8 BOM, 2 preset columns (`input`, `reference_output`) + 14 lowercase STRING custom columns |
| `<id>.items.json` | full item records, including `call`, `expected`, `anchor`, `holdout`, `source` |
| `<id>.manifest.json` | seed, both SHA-256 hashes, quotas, gate results, metrics, boundaries, recompute command |

To execute locally, copy the suite (or merged suite) over
`test_cases/test_suites.json` and use **▶️ Test Runs**. The security branch of
the runner reads only `params_template`, so generated security cases use that
key; functional cases use `params`. The runner's security branch judges
"server stayed alive", so generated security `expected` blocks are a shape
contract for reviewers, not an assertion the runner enforces.

For HiAgent, create a **new** evaluation set, import the CSV, and submit a new
version (suggested `0.0.1`) before attaching an evaluation task. Do not append
these rows to the 40-case mechanism set shipped in `project_design/` — those
use different custom columns.

## Recompute / verification

```bash
python tools/generate_testset.py --demo --merge --fail-on-gate
python tools/verify_testset_generator.py
python project_design/verify_public.py
```

`generate()` is a pure function: the same snapshot, seed and quota produce a
byte-identical `items_sha256`. A changed seed changes only the holdout split.
The verifier runs 800+ green checks plus deliberately broken probes that must
fail the intended gate (missing negative items, duplicate questions, missing
pass criteria, removed holdouts, empty snapshot).

## Boundaries and recorded negative results

- `quota_adapted=YES` on small servers: a one-tool server yields 15 items, not
  24. Recorded, not hidden.
- G05 is **schema reachability**, not proof that every type was probed with a
  value. Do not upgrade this claim in a report.
- `resources/list` / `prompts/list` cases are `optional`; an unsupported
  capability is reported as skipped, not failed.
- The security runner branch ignores `expected` and only checks liveness.
- Snapshot capture is a separate step. If the server is unreachable,
  `snapshot_mcp.py` exits non-zero and writes nothing; it never fabricates a
  snapshot.
- Generated sets are **not** student marking schemes, **not** a standards
  conformance assessment and **not** interchangeable with the ISA104 207-group
  test plans, the designed question sets or the as-built MVP gold sets. Each
  of those has a different object under study and a different evidence state.
