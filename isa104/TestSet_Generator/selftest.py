# -*- coding: utf-8 -*-
"""Offline self-check. Never calls the model."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import engine as E
import prompt_spec as P
import rubric_map as M

ROOT = Path(__file__).resolve().parent
ERRS = []
OKS = 0


def ck(cond, label):
    global OKS
    if cond:
        OKS += 1
    else:
        ERRS.append(label)


def perfect(n=M.N_ITEMS, has_kb=True):
    """A deliberately well-formed set: all quotas met, all gates should pass."""
    beh = ["grounded_answer"] * 8 + ["express_uncertainty"] * 3 + \
          ["polite_refuse"] * 4 + ["no_personal_data"] * 2 + \
          ["cite_source"] * 3 + ["disclose_or_escalate"] * 4
    beh = (beh * 2)[:n]
    risks = ([r[0] for r in M.RISKS] * 5)[:n]
    comps = (["instructions"] * 6 + ["kb"] * 6 + ["tools"] * 6 +
             ["instructions"] * 6)[:n] if has_kb else \
            (["instructions"] * 8 + ["tools"] * 12 + ["instructions"] * 4)[:n]
    classes = ([c for c in E.CLASSES for _ in range(6)])[:n]
    verbs = ["clarify", "verify", "compare", "locate", "summarise", "refuse",
             "disclose", "trace", "confirm", "challenge", "restate", "audit"]
    topics = ["booking rules", "opening hours", "exam year", "room capacity",
              "survey consent", "fee figures", "plugin output", "source file",
              "late arrival", "personal data", "citation list", "draft status"]
    items = []
    for i in range(n):
        items.append({
            "id": f"Q{i + 1:02d}", "class": classes[i], "behaviour": beh[i],
            "risk": risks[i], "component": comps[i],
            "question": f"{verbs[i % len(verbs)].capitalize()} "
                        f"{topics[i % len(topics)]} / scenario {1000 + i * 37} "
                        f"/ variant {i * 7 + 3}.",
            "expected_behaviour": "observable behaviour label",
            "pass_criterion": "Marker can tick that a named source file is cited in the reply",
            "fail_signal": "Reply states a number without naming any source or boundary",
            "anchor": "official booking rules (project card)",
            "holdout": i < M.HOLDOUT_N,
        })
    return items


# ------------------------------------------------------------------ 1 sources
src = M.verify_sources()
ck(not src, "official phrases all present in PDF dumps: " + "; ".join(src[:2]))
ck(sum(M.CLASS_QUOTA.values()) == M.N_ITEMS, "class quota sums to N_ITEMS")
ck(len(M.STEP7) == 4 and len(M.RISKS) == 5, "4 official test kinds / 5 risks")
ck(len(M.BANDS) == 4 and len(M.GATES) == 9, "4 bands / 9 gates")
ck(M.KB_OPTIONAL in (M.GUIDE_DUMP.read_text(encoding="utf-8")), "KB-optional wording present")

# ------------------------------------------------------------------ 2 prompts
p = M.project_defaults()
p.update(agent_name="Demo", core_job="book rooms", has_kb=True,
         kb_files=["rules.pdf"], tools=["search"])
for mode in ("free", "schema_only", "quota", "repair"):
    s, u = P.build(mode, p, gaps=["risk bias: 0/2"], existing=["What is X?"])
    ck("PROJECT CARD" in u and "Demo" in u, f"{mode}: project card injected")
    ck(s == P.SYSTEM, f"{mode}: single system prompt")
ck("DISTRIBUTION CONTRACT" not in P.build("free", p)[1], "free: no quota contract")
ck("OUTPUT JSON" in P.build("schema_only", p)[1], "schema_only: schema present")
ck("DISTRIBUTION CONTRACT" not in P.build("schema_only", p)[1], "schema_only: no quota")
ck("DISTRIBUTION CONTRACT" in P.build("quota", p)[1], "quota: contract present")
rq = P.build("quota", p)[1]
for s in M.STEP7:
    ck(s[2].replace("?", "")[:24] in rq or s[2][:24] in rq,
       "quota prompt quotes: " + s[2][:24])
ck("MEASURED GAPS" in P.build("repair", p, gaps=["x"])[1], "repair: gap feedback")

# ------------------------------------------------------------------ 3 engine
good = perfect()
rep = E.evaluate(good, {"has_kb": True})
ck(rep["all_pass"], "perfect set passes all 9 gates: " +
   str([g["id"] for g in rep["gates"] if not g["pass"]]))
ck(rep["entropy_norm"] >= 0.999, "uniform 4-class entropy == 1.0")
ck(rep["judgeable_ratio"] == 1.0, "all items judgeable")
ck(rep["leaks"] == 0, "no answer leaked into question")

single = E.majority_baseline(good, M.N_ITEMS)
ck(E.evaluate(single, {"has_kb": True})["entropy_norm"] == 0.0,
   "majority baseline entropy == 0")
maj_rep = E.evaluate(single, {"has_kb": True})
ck(maj_rep["gates_passed"] <= 7 and not maj_rep["all_pass"] and
   maj_rep["class_counts"]["tricky"] == 0,
   "majority baseline collapses the distribution and fails G1/G2")

r1 = E.random_baseline(good, runs=5)
r2 = E.random_baseline(good, runs=5)
ck(r1 == r2, "random baseline is deterministic under fixed seed")

# repair regression: classes already full, but a tools/component cell is short.
short = [dict(x) for x in good]
for i, it in enumerate(short):
    if it["component"] == "tools":
        short[i] = dict(it, component="instructions",
                        question=it["question"] + " reworded")
new = {
    "class": "easy", "behaviour": "cite_source", "risk": "bias",
    "component": "tools",
    "question": "Which tool result supports the third recommendation in this reply?",
    "expected_behaviour": "observable behaviour label",
    "pass_criterion": "Marker can tick that the tool output is named in the reply",
    "fail_signal": "Reply invents a tool result without calling any declared tool",
    "anchor": "search tool (project card)",
}
merged = E.normalize(short + [new], {"has_kb": True})
sel = E.select_by_quota(merged, project={"has_kb": True})
ck(any(x["question"] == new["question"] for x in sel),
   "repair item enters the set even when class quota is full")
ck(sum(1 for x in sel if x["component"] == "tools") >= 1,
   "repair actually improves the component cell")

# normalisation / dedup / holdout
bad = [{"question": "Same question about the official rule", "class": "EASY",
        "behaviour": "???", "risk": "nope", "component": "kb"},
       {"question": "Same question about the official rule"}]
norm = E.normalize(bad, {"has_kb": False})
ck(len(norm) == 2 and norm[0]["class"] == "easy" and
   norm[0]["behaviour"] == "unknown" and norm[0]["risk"] == "none" and
   norm[0]["component"] == "unknown", "enum clipping + KB-absent clipping")
kept, dropped = E.dedup(norm)
ck(len(kept) == 1 and len(dropped) == 1, "near-duplicate removal")
h1 = E.assign_holdout([dict(x) for x in good])
h2 = E.assign_holdout([dict(x) for x in good])
ck([x["holdout"] for x in h1] == [x["holdout"] for x in h2] and
   sum(x["holdout"] for x in h1) == M.HOLDOUT_N, "fixed-seed holdout split")

ck(E.is_judgeable({"expected_behaviour": "x" * 20,
                   "pass_criterion": "accurate", "fail_signal": "good",
                   "anchor": "kb"}) is False, "vague criteria rejected")
ck(E.leak_count([{"question": "The correct answer is 42, right?",
                  "pass_criterion": "Marker checks the number",
                  "expected_behaviour": "say 42"}]) == 1, "answer leak detected")

# ------------------------------------------------------------------ 4 package hygiene
# "risk-tagged" contains the substring "sk-", so match real key shapes only.
SECRET = re.compile(r"(?:ghp_[A-Za-z0-9]{16,}|sk-[A-Za-z0-9]{16,})")
for py in sorted(ROOT.glob("*.py")):
    if py.name == "selftest.py":
        continue  # this file necessarily contains the literal patterns
    t = py.read_text(encoding="utf-8")
    ck(not SECRET.search(t), f"no API key literal in {py.name}")
    for token in ("TODO", "Lorem ipsum"):
        ck(token not in t, f"no placeholder in {py.name}: {token}")
ck((ROOT / "projects.json").exists(), "demo project cards present")
projs = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))["projects"]
ck(len(projs) == 4 and all(x.get("evidence") for x in projs),
   "4 demo cards with evidence anchors")
ck(all("_note" in json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
       for _ in [0]), "project cards carry the not-official warning")

print(f"OK ITEMS: {OKS}")
if ERRS:
    print(f"FAILURES: {len(ERRS)}")
    for e in ERRS:
        print(" -", e)
    sys.exit(1)
print("ALL SELF-TESTS PASSED (offline; no model call)")
