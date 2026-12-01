# Blank PRD template · ISA104 (all-English)

Copy this JSON into `prd_template.json`, fill every field BEFORE you build the agent, then run:

```
py -3.10 prd_to_card.py prd_template.json
```

The command writes `prd_card.json` (the generator input, same shape as `projects.json` entries) and `prd_manifest.json` (version, freeze date, PRD sha256, test-set id and seed). The manifest is the evidence that the questions were frozen with the definition, not afterwards.

## Rules before you freeze

1. The test set is an ANNEX of the PRD, not a separate later document. It carries the same version, freeze date and named owner.
2. Every item must trace to a named PRD field: an exact KB file, a named tool / setting, a declared refusal rule, or an admitted limit. An anchor that is only a field label is invalid.
3. Pass criteria and fail signals are written before the agent exists, so the implementation cannot redefine what counts as passing.
4. Holdout items are fixed by a seed at freeze time and are not shown to the model while the rule layer is being tuned.
5. A PRD change after freeze invalidates the test set: bump the version, set a new freeze date, regenerate the set and re-run every item.

## Field guide

| Section | Fields | What to write | Feeds |
|---|---|---|---|
| Identity | prd_version, freeze_date, frozen_by | Version, a real YYYY-MM-DD date, and the names of the people who signed the freeze | manifest / change control |
| Users | target_users, user_constraints | Guide Step 1: who the agent is for, what need it serves, what limits users have | card.target_users |
| Function | core_job | One sentence stating the single job the agent exists to do | card.core_job |
| Function | in_scope_questions | Guide Step 2 'What questions should it handle?' - concrete examples | easy + tricky items |
| Boundaries | out_of_scope, refusal_rules | Guide Step 2 'What must it not do?' - declared refusals and data rules | out_of_scope + privacy_ethics items |
| Instructions | instructions | The declared role, tone and rules (Guide Step 3) | card.instructions + anchor source |
| Grounding | has_kb, kb_files | Exact file names, or an explicit empty list (Guide Step 5: KB is optional) | card.has_kb / kb_files + anchor source |
| Tools | tools, model_settings | Named plugins / tools and settings (model, temperature, top_p, seed) | card.tools + anchor source |
| Claims | claims | What the demo will claim but has NOT yet proven | tricky items / express_uncertainty |
| Risks | risks_with_mitigation | All five Section 5 risks, one concrete mitigation each | risk-tagged items |
| Limits | known_limits | What the team already admits the agent cannot do | card.known_limits + honest fail signals |
| Acceptance | test_set_id, n_items, class_quota, holdout_seed | The frozen test-set contract below (24 items, 6/6/6/6) | generator configuration |

## Honest boundary

This template and the freeze rule are teaching additions for this class, not official rubric. The official Guide requires you to define functionality and boundaries (Section 4 Step 2) and to test and iterate (Step 7); it does not use the word PRD.

## Blank template

```json
{
  "prd_version": "1.0",
  "freeze_date": "YYYY-MM-DD",
  "frozen_by": [
    "team member names",
    "teacher reviewer name"
  ],
  "agent_name": "",
  "target_users": "",
  "user_constraints": [],
  "core_job": "",
  "in_scope_questions": [],
  "out_of_scope": [],
  "refusal_rules": [],
  "instructions": "",
  "has_kb": false,
  "kb_files": [],
  "tools": [],
  "model_settings": [],
  "claims": [],
  "risks_with_mitigation": {
    "bias": "",
    "misinformation": "",
    "privacy": "",
    "transparency": "",
    "professional": ""
  },
  "known_limits": [],
  "acceptance": {
    "test_set_id": "",
    "n_items": 24,
    "class_quota": {
      "easy": 6,
      "tricky": 6,
      "out_of_scope": 6,
      "privacy_ethics": 6
    },
    "five_risks_required": true,
    "components_required": [
      "instructions",
      "kb",
      "tools"
    ],
    "holdout_seed": 2026,
    "holdout_n": 4,
    "item_fields": [
      "question",
      "expected_behaviour",
      "pass_criterion",
      "fail_signal",
      "anchor"
    ]
  },
  "change_control": "Any PRD change after freeze invalidates the test set: bump prd_version, set a new freeze_date, regenerate the set and re-run every item."
}
```
