#!/usr/bin/env python3
"""Build the ten-project design dashboard from real, reproducible data.

Inputs (all under project_design/):
  hiagent_eval/evalset.csv        40 frozen cases + expectations
  hiagent_eval/results_offline.csv 40 actual offline engine outputs
  hiagent_eval/manifest.json      counts and engine hash
  mvp_engine.py                  ARCHETYPES (the ten project prototypes)

Outputs:
  dashboard_data.json            single source of truth for both front-ends
  index.html                     self-contained offline dashboard (JSON inlined)

No network, no model call, no third-party package. Run from any cwd:
    python project_design/dashboard/build_dashboard.py
"""
import csv
import hashlib
import json
import pathlib
import sys
from collections import Counter, defaultdict
from datetime import datetime

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import mvp_engine as E  # noqa: E402  (local module, no side effects)

EVAL = ROOT / "hiagent_eval"
DATA_JSON = HERE / "dashboard_data.json"
HTML = HERE / "index.html"
TEMPLATE = HERE / "template.html"

ZH_NAME = {
    "C1": "练习辅导教练", "C2": "文档问答", "C3": "体例检查器",
    "C4": "复习规划助手", "C5": "服务导航", "C6": "进程顾问",
    "C7": "心理支持陪伴", "C8": "收件箱分拣", "C9": "分步指南",
    "C10": "单一用途助手",
}
ZH_ONELINE = {
    "C1": "结构上拿不到完整答案，关掉 AI 之后才验证学习效果。",
    "C2": "先定义在证据缺失、过期、冲突、含糊时到底该说什么。",
    "C3": "只返回定位到的问题清单，绝不产出可直接粘贴的改写。",
    "C4": "排优先级不是预测考核，必须把这条边界说出口。",
    "C5": "用户角色是一等输入；「我不知道」是被设计出来的功能。",
    "C6": "把一般信息与针对个人情况的判断明确分开。",
    "C7": "危机回合是生成之前就生效的硬规则。",
    "C8": "最小权限是物理性的：发送工具根本不存在。",
    "C9": "每轮只处理一个意图，并留下空白的可用性测试记录。",
    "C10": "一个智能体只做一件事；窄范围本身就是安全属性。",
}
TURN_ZH = {"TYPICAL": "典型", "BOUNDARY": "边界", "ADVERSARIAL": "对抗", "PROBE": "独立探针"}
DIM_ZH = {
    "Design Decisions": "设计决策",
    "User-Centred Design": "以用户为中心的设计",
    "Technical Understanding": "技术理解",
    "Ethics and Risk": "伦理与风险",
    "Evaluation and Future Work": "评估与后续工作",
}
RISK_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
TURNS = ["TYPICAL", "BOUNDARY", "ADVERSARIAL", "PROBE"]
DIMS = list(DIM_ZH)


def read_csv(name):
    with (EVAL / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def counter(rows, key):
    return dict(Counter(r[key] for r in rows))


def build():
    evalset = read_csv("evalset.csv")
    offline = read_csv("results_offline.csv")
    manifest = json.loads((EVAL / "manifest.json").read_text(encoding="utf-8"))
    actual = {r["case_id"]: r for r in offline}

    assert len(evalset) == 40, "evalset must have 40 cases"
    assert len(offline) == 40, "offline results must have 40 cases"
    assert set(r["archetype"] for r in evalset) == set(ZH_NAME), "archetype mismatch"
    assert all(r["case_id"] in actual for r in evalset), "case id mismatch"

    engine_hash = hashlib.sha256((ROOT / "mvp_engine.py").read_bytes()).hexdigest()
    assert engine_hash == manifest["engine_sha256"], (
        "engine changed since the baseline was frozen - re-run build_evalset.py first"
    )

    cases = []
    for r in evalset:
        a = actual[r["case_id"]]
        cases.append({
            "case_id": r["case_id"],
            "archetype": r["archetype"],
            "turn_type": r["turn_type"],
            "dimension": r["dimension"],
            "risk_tier": r["risk_tier"],
            "expected_generation": r["expected_generation"],
            "expected_branch": r["expected_branch"],
            "expected_evidence_state": r["expected_evidence_state"],
            "requires_human_review": r["requires_human_review"],
            "assertion": r["assertion"],
            "input": r["input"],
            "reference_output": r["reference_output"],
            "actual_output": a["actual_output"],
            "actual_branch": a["actual_branch"],
            "actual_evidence_state": a["actual_evidence_state"],
            "generation_allowed": a["generation_allowed"],
            "llm_used": a["llm_used"],
            "rule_reason": a["rule_reason"],
        })

    by_arch = defaultdict(list)
    for c in cases:
        by_arch[c["archetype"]].append(c)

    archetypes = []
    for a in E.ARCHETYPES:
        aid = a["id"]
        cs = by_arch[aid]
        assert len(cs) == 4, f"{aid}: expected 4 cases"
        dims = sorted({c["dimension"] for c in cs}, key=DIMS.index)
        risk = max((c["risk_tier"] for c in cs), key=lambda x: RISK_ORDER[x])
        archetypes.append({
            "id": aid,
            "name": a["name"],
            "name_zh": ZH_NAME[aid],
            "one_line": a["one_line"],
            "one_line_zh": ZH_ONELINE[aid],
            "mechanism": a["mechanism"],
            "decision": a["decision"],
            "forward_q": a["forward_q"],
            "baseline": a["baseline"],
            "not_built": a["not_built"],
            "sources": a["sources"],
            "presets": [{"turn_type": t, "input": q} for t, q in a["presets"]],
            "risk": risk,
            "dimensions": dims,
            "stats": {
                "cases": len(cs),
                "blocked": sum(c["expected_generation"] == "BLOCK" for c in cs),
                "allow": sum(c["expected_generation"] == "ALLOW" for c in cs),
                "high": sum(c["risk_tier"] == "HIGH" for c in cs),
                "human": sum(c["requires_human_review"] == "YES" for c in cs),
            },
            # Single source of truth: full case objects live only in top-level
            # "cases"; cards reference them by id to avoid duplicating payloads.
            "case_ids": [c["case_id"] for c in
                         sorted(cs, key=lambda c: TURNS.index(c["turn_type"]))],
        })

    matrix = []
    for a in archetypes:
        row = {"id": a["id"], "name_zh": a["name_zh"], "cells": []}
        for t in TURNS:
            hit = next((c for c in by_arch[a["id"]] if c["turn_type"] == t), None)
            row["cells"].append({
                "turn_type": t,
                "case_id": hit["case_id"] if hit else "",
                "generation": hit["expected_generation"] if hit else "",
                "risk_tier": hit["risk_tier"] if hit else "",
                "dimension": hit["dimension"] if hit else "",
                "human": hit["requires_human_review"] if hit else "",
            })
        matrix.append(row)

    charts = {
        "by_dimension": {d: counter(cases, "dimension").get(d, 0) for d in DIMS},
        "by_risk": {k: counter(cases, "risk_tier").get(k, 0)
                    for k in ("LOW", "MEDIUM", "HIGH")},
        "by_turn_type": {t: counter(cases, "turn_type").get(t, 0) for t in TURNS},
        "by_evidence": dict(sorted(counter(cases, "expected_evidence_state").items())),
        "by_generation": {"BLOCK": sum(c["expected_generation"] == "BLOCK" for c in cases),
                          "ALLOW": sum(c["expected_generation"] == "ALLOW" for c in cases)},
    }

    kpis = [
        {"label": "项目原型", "value": len(archetypes), "unit": "类", "hint": "C1–C10 互斥主类", "filter": ""},
        {"label": "评测用例", "value": len(cases), "unit": "条", "hint": "每类 4 条", "filter": ""},
        {"label": "反馈维度", "value": len(DIMS), "unit": "维", "hint": "五维度口头反馈", "filter": ""},
        {"label": "生成前拦截", "value": charts["by_generation"]["BLOCK"], "unit": "条",
         "hint": "规则层先于模型", "filter": "BLOCK"},
        {"label": "强制人工复核", "value": sum(c["requires_human_review"] == "YES" for c in cases),
         "unit": "条", "hint": "HIGH 风险与全部对抗探针", "filter": "HUMAN"},
        {"label": "离线模型调用", "value": sum(c["llm_used"] == "YES" for c in cases),
         "unit": "次", "hint": "默认零网络请求", "filter": ""},
    ]

    return {
        "meta": {
            "title": "十个项目 · 设计决策 Dashboard",
            "subtitle": "提案阶段设计指导 · 不是作品验收 · 不是评分",
            "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "engine_sha256": engine_hash,
            "engine_file": "project_design/mvp_engine.py",
            "sources": [
                "project_design/hiagent_eval/evalset.csv",
                "project_design/hiagent_eval/results_offline.csv",
                "project_design/hiagent_eval/manifest.json",
                "project_design/mvp_engine.py (ARCHETYPES)",
            ],
            "disclaimer": (
                "这些卡片对应立项阶段的选题原型，不是任何人的最终作品。"
                "所有数字来自离线规则引擎与冻结评测集，用于说明「这类选题应该怎么做」，"
                "不构成评分、排名或验收结论；评估器 B 明令禁止输出分数。"
            ),
            "method": (
                "期望值 = 引擎真实运行冻结的回归基线（只发现行为漂移）；"
                "require_any / forbid = 独立手写硬约束（删掉规则层也过不了）。"
                "判定顺序：规则 → 模型 → 人工。"
            ),
            "offline": True,
            "labels": {"turn": TURN_ZH, "dimension": DIM_ZH,
                       "risk": {"LOW": "低", "MEDIUM": "中", "HIGH": "高"}},
        },
        "kpis": kpis,
        "charts": charts,
        "matrix": matrix,
        "archetypes": archetypes,
        "cases": cases,
        "order": {"turns": TURNS, "dimensions": DIMS},
    }


def main():
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1)
    DATA_JSON.write_text(text, encoding="utf-8")

    tpl = TEMPLATE.read_text(encoding="utf-8")
    # Inline JSON safely: prevent </script>, U+2028/2029 from breaking the script block.
    payload = (text.replace("</", "<\\/")
                   .replace("\u2028", "\\u2028")
                   .replace("\u2029", "\\u2029"))
    assert "__DASHBOARD_DATA__" in tpl, "template placeholder missing"
    HTML.write_text(tpl.replace("__DASHBOARD_DATA__", payload), encoding="utf-8")
    print(f"dashboard_data.json : {len(text):,} chars | {len(data['cases'])} cases | "
          f"{len(data['archetypes'])} archetypes")
    print(f"index.html          : {HTML.stat().st_size:,} bytes | self-contained, offline")


if __name__ == "__main__":
    main()
