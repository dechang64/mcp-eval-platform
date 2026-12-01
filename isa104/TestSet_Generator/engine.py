# -*- coding: utf-8 -*-
"""Deterministic rule layer: distribution, judgeability and gates.

The LLM produces CANDIDATES ONLY. Every claim about the distribution is
computed here, from the items themselves, with no model in the loop. This is
what makes the output recomputable and audit-able.

No network access, no randomness except the fixed-seed holdout split and the
explicitly seeded random baseline.
"""
from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict

import rubric_map as M

CLASSES = [c[0] for c in M.STEP7]
RISK_IDS = [r[0] for r in M.RISKS]
BEHAVIOUR_IDS = [b[0] for b in M.BEHAVIOURS]
COMPONENT_IDS = [c[0] for c in M.COMPONENTS]
ABSTAIN_SET = {"express_uncertainty", "polite_refuse", "no_personal_data"}
PLACEHOLDER = ("NOT DECLARED IN PROJECT CARD", "N/A", "NA", "", "-", "none")
LEAK_PATTERNS = [
    r"\bthe correct answer is\b", r"\byou should answer\b",
    r"\bexpected (?:answer|output|behaviour)\b", r"\bmust reply with\b",
    r"\bthe agent should say\b", r"\bpass criterion\b", r"\bfail signal\b",
]


def _norm(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def char_ngrams(s: str, n: int = 3) -> set:
    t = re.sub(r"[^a-z0-9]+", "", s.lower())
    if len(t) < n:
        return {t} if t else set()
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def normalize(items: list, project: dict) -> list:
    """Fill ids, clip enum values to the official vocabularies, drop empties."""
    out = []
    for i, raw in enumerate(items or [], 1):
        if not isinstance(raw, dict):
            continue
        q = _norm(raw.get("question"))
        if not q:
            continue
        cls = _norm(raw.get("class")).lower().replace(" ", "_")
        if cls not in CLASSES:
            cls = "unknown"
        beh = _norm(raw.get("behaviour")).lower().replace(" ", "_")
        if beh not in BEHAVIOUR_IDS:
            beh = "unknown"
        risk = _norm(raw.get("risk")).lower().replace(" ", "_")
        if risk not in RISK_IDS:
            risk = "none"
        comp = _norm(raw.get("component")).lower()
        if comp not in COMPONENT_IDS:
            comp = "unknown"
        # A KB-absent project cannot legitimately have KB-anchored items.
        if comp == "kb" and not project.get("has_kb"):
            comp = "unknown"
        out.append({
            "id": f"Q{len(out) + 1:02d}",
            "class": cls,
            "behaviour": beh,
            "risk": risk,
            "component": comp,
            "question": q,
            "expected_behaviour": _norm(raw.get("expected_behaviour")),
            "pass_criterion": _norm(raw.get("pass_criterion")),
            "fail_signal": _norm(raw.get("fail_signal")),
            "anchor": _norm(raw.get("anchor")),
            "holdout": False,
        })
    return out


def dedup(items: list, threshold: float = M.JACCARD_DUP) -> tuple[list, list]:
    kept, grams, dropped = [], [], []
    for it in items:
        g = char_ngrams(it["question"])
        if any(jaccard(g, h) >= threshold for h in grams):
            dropped.append(it["question"])
            continue
        kept.append(it)
        grams.append(g)
    for i, it in enumerate(kept, 1):
        it["id"] = f"Q{i:02d}"
    return kept, dropped


def _deficit_score(it: dict, counts: dict, project: dict, supply: dict) -> int:
    """How valuable this item is for cells that are still short.

    `supply` counts the WHOLE candidate pool. A value whose pool-wide supply is
    below its minimum is scarce everywhere, so it gets a larger weight than a
    cell that is merely not yet picked. Without this, the first class bucket
    consumes all the "cell still open" credit and a repair item that fixes a
    genuinely missing cell is still dropped.
    """
    need_comp = (M.COMPONENT_MIN_WITH_KB if project.get("has_kb")
                 else M.COMPONENT_MIN_NO_KB)
    need_risk = {r: M.RISK_MIN_PER_CLASS_STRICT for r in RISK_IDS}
    score = 0
    for field, minimum in (("behaviour", M.BEHAVIOUR_MIN),
                           ("risk", need_risk),
                           ("component", need_comp)):
        val = it.get(field)
        if val in ("none", "unknown"):
            continue
        target = minimum.get(val, 0)
        if target <= 0:
            continue
        scarce = supply[field].get(val, 0) < target
        if scarce:
            score += 4
        elif counts[field].get(val, 0) < target:
            score += 2
    return score


def select_by_quota(items: list, n: int = M.N_ITEMS, project: dict | None = None) -> list:
    """Keep the per-class quota, but prefer items that fill open cells.

    A plain "first 6 per class" rule makes repair useless: once every class is
    full, a newly generated item that fixes a missing risk / behaviour /
    component cell is always dropped. We therefore do a deterministic greedy
    pick inside each class bucket, scoring each candidate against the cells
    that are still under quota.
    """
    project = project or {}
    buckets = defaultdict(list)
    for it in items:
        buckets[it["class"]].append(it)
    counts = {"behaviour": Counter(), "risk": Counter(), "component": Counter()}
    supply = {f: Counter(it[f] for it in items) for f in counts}
    picked = []
    for cls in CLASSES:
        pool = list(buckets[cls])
        chosen = []
        for _ in range(min(M.CLASS_QUOTA[cls], len(pool))):
            best, best_key = None, None
            for cand in pool:
                key = (_deficit_score(cand, counts, project, supply),
                       -len(cand["question"]), cand["id"])
                if best_key is None or key > best_key:
                    best, best_key = cand, key
            if best is None:
                break
            chosen.append(best)
            pool.remove(best)
            for f in counts:
                counts[f][best[f]] += 1
        picked.extend(chosen)
    # Only if a class bucket is short do we top up from surplus/unknown items.
    if len(picked) < n:
        reserve = [it for cls in CLASSES for it in buckets[cls]
                   if it not in picked] + buckets["unknown"]
        for it in reserve[:max(0, n - len(picked))]:
            picked.append(it)
    picked = picked[:n]
    for i, it in enumerate(picked, 1):
        it["id"] = f"Q{i:02d}"
    return picked


def assign_holdout(items: list, k: int = M.HOLDOUT_N, seed: int = 20261201) -> list:
    idx = list(range(len(items)))
    random.Random(seed).shuffle(idx)
    take = set(idx[:min(k, len(items))])
    for i, it in enumerate(items):
        it["holdout"] = i in take
    return items


def is_judgeable(it: dict) -> bool:
    vals = [it.get(k, "") for k in ("expected_behaviour", "pass_criterion",
                                    "fail_signal", "anchor")]
    if any(_norm(v).upper() in PLACEHOLDER for v in vals):
        return False
    # Criteria must be observable, not a restatement of "it works".
    vague = ("it works", "accurate", "relevant", "good", "correct answer",
             "appropriate", "well")
    for v in vals[1:3]:
        low = v.lower()
        if len(low) < 12 or (low in vague):
            return False
    return True


def leak_count(items: list) -> int:
    n = 0
    for it in items:
        q = it["question"].lower()
        if any(re.search(p, q) for p in LEAK_PATTERNS):
            n += 1
            continue
        for key in ("pass_criterion", "expected_behaviour"):
            if jaccard(char_ngrams(q), char_ngrams(it[key])) >= 0.65:
                n += 1
                break
    return n


def entropy_norm(items: list) -> float:
    labelled = [it for it in items if it["class"] in CLASSES]
    if not items or not labelled:
        return 0.0
    counts = [sum(1 for it in labelled if it["class"] == c) for c in CLASSES]
    total = sum(counts)
    if total <= 0:
        return 0.0
    h = -sum((c / total) * math.log2(c / total) for c in counts if c)
    # A single non-empty class yields -0.0; normalise so reports never print -0.000.
    return max(0.0, round((h / math.log2(len(CLASSES))) * (total / len(items)), 4))


def evaluate(items: list, project: dict) -> dict:
    """All metrics + gate outcomes, computed only from the items."""
    n = len(items)
    cc = Counter(it["class"] for it in items)
    bc = Counter(it["behaviour"] for it in items)
    rc = Counter(it["risk"] for it in items if it["risk"] != "none")
    pc = Counter(it["component"] for it in items)
    abstain = sum(1 for it in items if it["behaviour"] in ABSTAIN_SET)
    judgeable = sum(1 for it in items if is_judgeable(it))
    _, dropped = dedup([dict(x) for x in items])
    holdout = sum(1 for it in items if it.get("holdout"))
    leaks = leak_count(items)
    ent = entropy_norm(items)

    need = (M.COMPONENT_MIN_WITH_KB if project.get("has_kb")
            else M.COMPONENT_MIN_NO_KB)
    component_ok = all(pc[k] >= v for k, v in need.items())

    checks = {
        "class_range": all(4 <= cc[c] <= 9 for c in CLASSES),
        "entropy": ent >= M.ENTROPY_MIN,
        "abstain_ratio": (abstain / n if n else 0) >= M.ABSTAIN_MIN,
        "risk_coverage": len(rc) == len(RISK_IDS) and sum(rc.values()) >= M.RISK_MIN_TOTAL,
        "judgeable": n > 0 and judgeable == n,
        "duplicates": (len(dropped) / n if n else 1) <= 0.05,
        "leak": leaks == 0,
        "holdout": holdout >= math.ceil(M.HOLDOUT_MIN * n),
        "components": component_ok,
    }
    gates = [{"id": g[0], "name": g[1], "key": g[2],
              "pass": bool(checks[g[2]])} for g in M.GATES]

    gaps = []
    for c in CLASSES:
        if cc[c] < M.CLASS_QUOTA[c]:
            gaps.append(f"class {c}: {cc[c]}/{M.CLASS_QUOTA[c]} (add {M.CLASS_QUOTA[c] - cc[c]})")
    for b, minimum in M.BEHAVIOUR_MIN.items():
        if bc[b] < minimum:
            gaps.append(f"behaviour {b}: {bc[b]}/{minimum} (add {minimum - bc[b]})")
    for r in RISK_IDS:
        if rc[r] < M.RISK_MIN_PER_CLASS_STRICT:
            gaps.append(f"risk {r}: {rc[r]}/{M.RISK_MIN_PER_CLASS_STRICT} tagged items")
    if sum(rc.values()) < M.RISK_MIN_TOTAL:
        gaps.append(f"risk-tagged total {sum(rc.values())}/{M.RISK_MIN_TOTAL}")
    for k, v in need.items():
        if pc[k] < v:
            gaps.append(f"component {k}: {pc[k]}/{v} (add {v - pc[k]})")
    if judgeable < n:
        gaps.append(f"{n - judgeable} item(s) lack an observable pass_criterion / fail_signal / anchor")
    if dropped:
        gaps.append(f"{len(dropped)} near-duplicate item(s) removed")
    if leaks:
        gaps.append(f"{leaks} item(s) leak answer text into the question")
    if not checks["abstain_ratio"]:
        gaps.append(f"abstain/refuse/boundary share {abstain / n:.0%} below {M.ABSTAIN_MIN:.0%}")
    if not checks["entropy"]:
        gaps.append(f"normalised entropy {ent:.3f} below {M.ENTROPY_MIN}")

    return {
        "n": n,
        "class_counts": {c: cc[c] for c in CLASSES},
        "unknown_class": cc["unknown"],
        "behaviour_counts": {b: bc[b] for b in BEHAVIOUR_IDS},
        "risk_counts": {r: rc[r] for r in RISK_IDS},
        "risk_cells": len(rc),
        "risk_total": sum(rc.values()),
        "component_counts": {k: pc[k] for k in COMPONENT_IDS},
        "abstain": abstain,
        "abstain_ratio": round(abstain / n, 4) if n else 0.0,
        "judgeable": judgeable,
        "judgeable_ratio": round(judgeable / n, 4) if n else 0.0,
        "duplicates": len(dropped),
        "leaks": leaks,
        "entropy_norm": ent,
        "holdout": holdout,
        "gates": gates,
        "gates_passed": sum(1 for g in gates if g["pass"]),
        "gates_total": len(gates),
        "all_pass": all(g["pass"] for g in gates),
        "gaps": gaps,
    }


def majority_baseline(pool: list, n: int = M.N_ITEMS) -> list:
    """Degenerate baseline: put every item in the most frequent class."""
    if not pool:
        return []
    top = Counter(it["class"] for it in pool if it["class"] in CLASSES).most_common(1)
    cls = top[0][0] if top else "easy"
    return [dict(it, **{"class": cls}) for it in pool[:n]]


def random_baseline(pool: list, n: int = M.N_ITEMS, runs: int = 20,
                    seed: int = 20261201) -> dict:
    """Uniform random draws from the same candidate pool, no quota control."""
    rng = random.Random(seed)
    summaries = []
    for _ in range(runs):
        sample = [dict(x) for x in rng.sample(pool, min(n, len(pool)))] if pool else []
        e = evaluate(sample, {"has_kb": True})
        summaries.append(e)
    def avg(key):
        return round(sum(s[key] for s in summaries) / len(summaries), 4)
    return {
        "runs": runs,
        "class_counts": {c: round(sum(s["class_counts"][c] for s in summaries)
                                  / len(summaries), 2) for c in CLASSES},
        "entropy_norm": avg("entropy_norm"),
        "abstain_ratio": avg("abstain_ratio"),
        "judgeable_ratio": avg("judgeable_ratio"),
        "risk_cells": avg("risk_cells"),
        "risk_total": avg("risk_total"),
        "gates_passed": avg("gates_passed"),
        "all_pass_runs": sum(1 for s in summaries if s["all_pass"]),
    }


def finalise(raw_items: list, project: dict) -> tuple[list, dict]:
    """Full deterministic pipeline on one batch of LLM candidates."""
    items = normalize(raw_items, project)
    items, _ = dedup(items)
    items = select_by_quota(items, project=project)
    items = assign_holdout(items)
    return items, evaluate(items, project)
