# -*- coding: utf-8 -*-
"""Single source of truth for HiAgent-importable ISA104 test datasets.

Column rules are inherited (not reinvented) from the already-verified
integration package at MVP_Runnable/hiagent_eval:

  * `input` and `reference_output` are platform PRESET columns;
  * every other column is a CUSTOM column, name must match
    ^[a-z][a-z0-9_]*$, typed STRING;
  * local import expects a UTF-8-with-BOM .csv / .xlsx / .xls file;
  * a new version must be submitted before an evaluation task can attach it.

No test question is invented here. Blank rows are explicitly marked
NOT_WRITTEN and RUN_ALLOWED=NO because every group's PRD is still unfrozen.
"""
from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREP = HERE.parent
PLANS_DIR = PREP / "TestPlan_AllGroups" / "test_plans"
DEMO_DIR = PREP / "TestSet_Generator" / "demo_output"
GENERATOR_DIR = PREP / "TestSet_Generator"
HIAGENT_README = PREP / "MVP_Runnable" / "hiagent_eval" / "README.md"
HIAGENT_EVALSET = PREP / "MVP_Runnable" / "hiagent_eval" / "evalset.csv"

PRESET_COLUMNS = ["input", "reference_output"]
CUSTOM_COLUMNS = [
    "case_id",
    "group_code",
    "lab",
    "primary_class",
    "item_class",
    "behaviour_target",
    "component",
    "anchor_must_name",
    "pass_criterion",
    "fail_signal",
    "anchor",
    "holdout",
    "frozen",
    "notes",
]
COLUMNS = PRESET_COLUMNS + CUSTOM_COLUMNS
N_CUSTOM = len(CUSTOM_COLUMNS)

COLUMN_RULE = re.compile(r"[a-z][a-z0-9_]*\Z")
CJK_RE = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")
STUDENT_ID_RE = re.compile(r"(?<!\d)\d{7}(?!\d)")
EMAIL_RE = re.compile(r"\S+@\S+")
SECRET_RE = re.compile(r"(?<![a-z-])sk-[A-Za-z0-9]{8,}")

NOT_WRITTEN = "NOT_WRITTEN"
PLACEHOLDER_HEAD = "[NOT WRITTEN - PRD NOT FROZEN]"
CONTRACT_HEAD = "CONTRACT ONLY, NOT A REFERENCE ANSWER."
SMOKE_HEAD = "DEMO_ONLY"

# Same measured anchor-defect signature as TestSet_Generator/build_docs.py.
# Do NOT change these heads independently: verify_hiagent_datasets.py asserts
# that the smoke CSV flags exactly the same 12-of-96 items.
RISK_TEXT_HEADS = ("bias:", "misinformation", "privacy:", "transparency:",
                   "professional conduct:")
KB_LABEL_HEADS = ("knowledge base files",)
ANCHOR_WARN_EXPECTED = 12

BOUNDARY_EN = (
    "Proposal-stage test design, NOT an assessment of a finished agent and "
    "NOT a mark. All 207 groups still have prd_status=NOT_WRITTEN and "
    "frozen=false, so no question text is generated. Blank files are "
    "import-ready for schema/coverage inspection but RUN_ALLOWED=NO: do not "
    "create an evaluation task on them. Question text, pass criteria, fail "
    "signals and anchors must come from each group's own frozen PRD."
)

SOURCE_NOTE = ("Column rules and import procedure: MVP_Runnable/hiagent_eval/README.md "
               "(Volcengine / HiAgent official docs). Deployment menu names and "
               "field names vary by version - follow the actual UI of your instance.")


def cell(value) -> str:
    """Flatten any value into one CSV-safe, single-line ASCII-ish cell."""
    if value is None:
        s = ""
    elif isinstance(value, bool):
        s = "YES" if value else "NO"
    else:
        s = str(value)
    return re.sub(r"\s+", " ", s.replace("|", " / ")).strip()


def anchor_suspect(anchor: str) -> bool:
    """True when an anchor is a field label / Section 5 wording, not an artefact.

    This is a VISIBLE FLAG, not a repair. The known limitation is that the rule
    layer cannot prove an anchor really belongs to the project card; teacher
    review remains mandatory.
    """
    a = str(anchor).strip().lower()
    return a.startswith(RISK_TEXT_HEADS) or a.startswith(KB_LABEL_HEADS)


def write_csv(path: Path, rows: list[dict], columns: list[str] = None):
    """UTF-8 BOM csv, fixed column order, deterministic bytes."""
    cols = list(columns or COLUMNS)
    if cols != COLUMNS:
        raise ValueError("column order differs from the single source of truth")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: cell(row.get(k, "")) for k in cols})


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_obj(obj) -> str:
    import json
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def yes(v) -> str:
    return "YES" if v else "NO"


if __name__ == "__main__":
    bad = [c for c in COLUMNS if not COLUMN_RULE.fullmatch(c)]
    print("columns:", len(COLUMNS), "custom:", N_CUSTOM,
          "rule:", "ALL PASS" if not bad else "FAIL " + str(bad))
    print("sources:", all(p.exists() for p in
                          (PLANS_DIR, DEMO_DIR, HIAGENT_README, HIAGENT_EVALSET)))
    raise SystemExit(1 if bad else 0)
