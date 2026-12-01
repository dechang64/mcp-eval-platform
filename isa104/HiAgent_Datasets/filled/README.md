# `filled/` is empty on purpose

`freeze_and_fill.py` writes here, but **no group has a frozen PRD yet**
(all 207 plans are `prd_status = NOT_WRITTEN`, `frozen = false`). Writing a
runnable CSV now would require inventing question text, KB file names and tool
names - the exact defect measured in the recorded AMAX run, where 12 of 96
anchors were field labels instead of real artefacts.

`verify_hiagent_datasets.py` asserts that this directory contains no `.csv`.
That assertion is a gate, not an omission.

## What appears here after a group freezes its PRD

| File | Meaning |
|---|---|
| `G032.csv` | 24 real questions, `frozen=YES`, `RUN_ALLOWED=YES`, importable and runnable |
| `G032.manifest.json` | PRD sha256, version, freeze date, named signers, test-set id, gate results |

Command (run from this package's parent directory):

```
py -3.10 freeze_and_fill.py --prd prd_template.json --testset testset.json --group G032
```

The tool refuses to write unless the PRD passes `prd_to_card.validate()`, the
quota is 6/6/6/6, every item has `question / pass_criterion / fail_signal /
anchor`, every anchor resolves to a named PRD artefact, and the five-risk,
component, abstain, holdout and near-duplicate gates pass.

Any later PRD change invalidates the CSV: bump the version, re-freeze,
regenerate the items and re-run every one of them.
