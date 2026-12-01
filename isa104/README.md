# ISA104 teaching assets (archived in this repository)

This directory is a **snapshot of the ISA104 course-support work**, checked in
at the instructor's request. It is teaching material, **not** part of the MCP
evaluation engine, and it is **not** a student marking scheme.

| Subdirectory | What it contains | Status |
|---|---|---|
| `TestSet_Generator/` | PRD-first test-set generator, prompt specs, nine-gate rule layer, offline replay, bilingual handouts | v2, all self-tests green |
| `TestPlan_AllGroups/` | 207 per-group test plans (`test_plans/G001..G207.json`), index CSV, teacher overview | design guidance from proposal-stage material only |
| `HiAgent_Datasets/` | `blank/` (placeholders), `smoke/` (format test), `designed/` (shape reference answers), `filled/` (deliberately empty) | `designed` is **NOT FROZEN**; `filled` stays empty until a real PRD is frozen |
| `MVP_TestSets/` | as-built gold test sets for 20 self-built deterministic mechanisms, exact `run()` replay, contract report | `PRD=NOT_APPLICABLE`, `FOR_STUDENT_GRADING=NO` |

The remaining files in this directory are the course decks, per-Lab feedback
packs, best-practice research, sample-video marking audits, the 40-case
teaching set, the runnable generic MVP, speaker scripts and the build/verify
scripts that produced all of the above.

## Boundaries that must not be blurred

- The **207 group proposals are proposal-stage material**, not finished
  submissions. Test plans and designed question sets are design probes only.
  They cannot be used to grade anyone.
- `HiAgent_Datasets/designed/` carries `RUBRIC_SHAPE_V1` **shape** reference
  answers, not verified gold outputs. `filled/` is empty on purpose: an exact
  answer key requires a frozen PRD and a real build.
- `MVP_TestSets/` replays **our own deterministic MVP**, not the ten
  representative student groups. The `C1..C10` labels in the MVP are mechanism
  numbers, not the ten disjoint project classes; do not equate them.
- The evaluation engine in the repository root uses its own five-dimension
  taxonomy and the A+–D grade. None of that is reused here, and none of the
  course rubrics in here should be merged into it.
- The newly added `🧪 Auto TestSet` feature in the repository root generates
  **MCP-server** test sets from `tools/list`. It is a different object under
  study from all four assets above. See
  [`docs/Auto_TestSet_Generation.md`](../docs/Auto_TestSet_Generation.md).

## Privacy

This is a **public** repository. Files copied here were scanned for live keys,
email addresses and student identity data. Real student names and 7-digit
student IDs in the raw topic dumps and in several decks were irreversibly
replaced with `[REDACTED]` before the push. See
[`REDACTION_NOTE.md`](REDACTION_NOTE.md) for the exact list and the rules used.
The unredacted originals remain only in the instructor's local workspace.

## Recompute (offline, no model key required)

```bash
cd isa104/TestSet_Generator    && python selftest.py
cd isa104/TestPlan_AllGroups   && python verify_test_plans.py
cd isa104/HiAgent_Datasets     && python verify_hiagent_datasets.py \
                               && python verify_designed_datasets.py
cd isa104/MVP_TestSets         && python verify_mvp_testsets.py
```

Do not upload real student documents or enter real API keys on a public
deployment. Keys are read only from environment variables; no live key is
stored in this directory.
