#!/usr/bin/env python3
"""Project Design Board - ten proposal-stage project prototypes.

A read-only dashboard for the MCP Evaluation Platform main app. It renders the
same `project_design/dashboard/dashboard_data.json` used by the standalone
offline HTML dashboard. No model call, no network, no writes, no scores.

Usage (from repo root):  streamlit run app.py
"""
import html
import json
import pathlib

import pandas as pd
import streamlit as st

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "project_design" / "dashboard" / "dashboard_data.json"

RISK_COLOR = {"LOW": "#0f9d76", "MEDIUM": "#d97706", "HIGH": "#dc2626"}
GEN_COLOR = {"BLOCK": "#2563eb", "ALLOW": "#0f9d76"}
TURNS = ["TYPICAL", "BOUNDARY", "ADVERSARIAL", "PROBE"]


def e(s):
    return html.escape(str(s), quote=True)


@st.cache_data(show_spinner=False)
def load_data(path, mtime):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def bars(title, note, rows, color="#2563eb"):
    """Dependency-free horizontal bars rendered as inline HTML."""
    top = max([n for _, n in rows] + [1])
    out = [f"<div style='font-weight:600;margin:0 0 8px'>{e(title)} "
           f"<span style='font-weight:400;color:#5d6d80;font-size:11px'>{e(note)}</span></div>"]
    for label, n in rows:
        pct = round(n / top * 100)
        out.append(
            "<div style='display:grid;grid-template-columns:150px 1fr 28px;gap:8px;"
            "align-items:center;font-size:12px;margin:5px 0'>"
            f"<span style='color:#5d6d80;overflow:hidden;text-overflow:ellipsis;white-space:nowrap' "
            f"title='{e(label)}'>{e(label)}</span>"
            "<div style='height:9px;background:rgba(127,140,160,.18);border-radius:99px;overflow:hidden'>"
            f"<div style='height:100%;width:{pct}%;background:{color};border-radius:99px'></div></div>"
            f"<b style='text-align:right'>{n}</b></div>")
    return "".join(out)


def mini_table(rows, headers):
    head = "".join(f"<th style='padding:5px 7px;border:1px solid #e2e8f0;text-align:left'>{e(h)}</th>"
                   for h in headers)
    body = "".join(
        "<tr>" + "".join(
            f"<td style='padding:5px 7px;border:1px solid #e2e8f0'>{e(c)}</td>" for c in r
        ) + "</tr>" for r in rows)
    return (f"<table style='width:100%;border-collapse:collapse;font-size:12px'>"
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")


def matches(c, q, dim, risk, turn, human, only, a_index):
    if dim and c["dimension"] != dim:
        return False
    if risk and c["risk_tier"] != risk:
        return False
    if turn and c["turn_type"] != turn:
        return False
    if human and c["requires_human_review"] != "YES":
        return False
    if only == "BLOCK" and c["expected_generation"] != "BLOCK":
        return False
    if only == "HUMAN" and c["requires_human_review"] != "YES":
        return False
    if q:
        a = a_index.get(c["archetype"], {})
        hay = " ".join([c["case_id"], c["input"], c["assertion"],
                        a.get("name", ""), a.get("name_zh", ""),
                        a.get("mechanism", ""), a.get("decision", "")]).lower()
        if q.lower() not in hay:
            return False
    return True


def render():
    st.title("🎯 Project Design Board · 十个项目设计决策")
    st.caption("提案阶段设计指导 · 通用示例数据 · 默认离线 · 不评分、不验收")

    if not DATA_FILE.exists():
        st.error("找不到 dashboard_data.json。先在仓库根执行："
                 "`python project_design/dashboard/build_dashboard.py`")
        return
    d = load_data(str(DATA_FILE), DATA_FILE.stat().st_mtime)
    meta, cases, archs = d["meta"], d["cases"], d["archetypes"]
    a_index = {a["id"]: a for a in archs}
    L = meta["labels"]

    st.info(meta["disclaimer"])

    # ---------------------------------------------------------------- KPIs
    cols = st.columns(6)
    for col, k in zip(cols, d["kpis"]):
        col.metric(k["label"], f"{k['value']} {k['unit']}", help=k["hint"])

    # ------------------------------------------------------------- filters
    f1, f2, f3, f4, f5 = st.columns([2.2, 1.3, 1.1, 1.3, 1.2])
    q = f1.text_input("搜索", placeholder="项目名 / 机制 / 用例文本")
    dim = f2.selectbox("维度", [""] + d["order"]["dimensions"],
                       format_func=lambda x: L["dimension"].get(x, "全部维度") if x else "全部维度")
    risk = f3.selectbox("风险", ["", "LOW", "MEDIUM", "HIGH"],
                        format_func=lambda x: L["risk"].get(x, "全部风险") + "风险" if x else "全部风险")
    turn = f4.selectbox("回合", [""] + TURNS,
                        format_func=lambda x: L["turn"].get(x, "全部回合") if x else "全部回合")
    human = f5.checkbox("只看人工复核")
    only = st.radio("快捷过滤", ["", "BLOCK", "HUMAN"], horizontal=True,
                    format_func=lambda x: {"": "全部", "BLOCK": "仅生成前拦截",
                                           "HUMAN": "仅强制人工复核"}[x],
                    label_visibility="collapsed")
    sel = [c for c in cases
           if matches(c, q, dim, risk, turn, human, only, a_index)]
    st.caption(f"匹配 {len(sel)} / {len(cases)} 条用例")

    # -------------------------------------------------------------- charts
    st.subheader("总体分布（全量 40 条，不随筛选变化）")
    c = d["charts"]
    left, right = st.columns(2)
    with left:
        st.markdown(bars("五维度分布", "Design / User / Technical / Ethics / Evaluation",
                         [(L["dimension"][k], v) for k, v in c["by_dimension"].items()]),
                    unsafe_allow_html=True)
        st.markdown(bars("风险层级", "HIGH 全部强制人工复核",
                         [(L["risk"][k] + "风险", v) for k, v in c["by_risk"].items()],
                         color="#d97706"), unsafe_allow_html=True)
    with right:
        st.markdown(bars("回合类型", "典型 / 边界 / 对抗 / 独立探针",
                         [(L["turn"][k], v) for k, v in c["by_turn_type"].items()],
                         color="#7c3aed"), unsafe_allow_html=True)
        st.markdown(bars("证据状态与生成许可", "规则层先于模型",
                         [(k, v) for k, v in c["by_evidence"].items()] +
                         [("生成前 BLOCK", c["by_generation"]["BLOCK"]),
                          ("允许 ALLOW", c["by_generation"]["ALLOW"])],
                         color="#0e9f8a"), unsafe_allow_html=True)

    # -------------------------------------------------------------- matrix
    st.subheader("覆盖矩阵 · 10 类 × 4 种回合")
    mrows = []
    for row in d["matrix"]:
        cells = []
        for cell in row["cells"]:
            gen = cell["generation"]
            visible = matches({"dimension": cell["dimension"], "risk_tier": cell["risk_tier"],
                               "turn_type": cell["turn_type"],
                               "requires_human_review": cell["human"],
                               "expected_generation": gen, "case_id": cell["case_id"],
                               "input": "", "assertion": "", "archetype": row["id"]},
                              q, dim, risk, turn, human, only, a_index)
            label = f"{gen} · {L['turn'][cell['turn_type']]}" if visible else "—"
            col = GEN_COLOR.get(gen, "#5d6d80") if visible else "#9aa7b5"
            cells.append(f"<span style='color:{col};font-size:11px;white-space:nowrap'>{e(label)}</span>")
        mrows.append([f"{row['id']} {row['name_zh']}"] + cells)
    st.markdown(mini_table(mrows, ["项目"] + [L["turn"][t] for t in TURNS]),
                unsafe_allow_html=True)

    # --------------------------------------------------------------- cards
    st.subheader("十个项目")
    shown = [a for a in archs if not q or
             q.lower() in " ".join([a["id"], a["name"], a["name_zh"],
                                    a["one_line"], a["mechanism"], a["decision"]]).lower()
             or any(c["archetype"] == a["id"] for c in sel)]
    if not shown:
        st.warning("没有符合条件的项目，清空搜索或筛选即可。")
    cc = st.columns(2)
    for i, a in enumerate(shown):
        s = a["stats"]
        with cc[i % 2]:
            badge = (f"<span style='float:right;color:{RISK_COLOR[a['risk']]};font-size:12px;"
                     f"border:1px solid {RISK_COLOR[a['risk']]};border-radius:99px;padding:1px 9px'>"
                     f"{e(L['risk'][a['risk']])}风险</span>")
            st.markdown(
                f"### {e(a['id'])} · {e(a['name_zh'])} {badge}\n"
                f"<small>{e(a['name'])}</small> · {e(a['one_line_zh'])}",
                unsafe_allow_html=True)
            st.caption(f"用例 {s['cases']} · 生成前拦截 {s['blocked']} · 允许生成 {s['allow']} "
                       f"· HIGH {s['high']} · 人工复核 {s['human']}")
            st.markdown(f"**应先定下的设计决策**：{e(a['decision'])}  \n"
                        f"**前瞻式提问**：{e(a['forward_q'])}")
            with st.expander("机制 / 基线 / 边界 / 评测用例"):
                st.markdown(f"**可演示机制**：{e(a['mechanism'])}  \n"
                            f"**建议基线**：{e(a['baseline'])}")
                st.markdown("**故意不做**：" + "；".join(e(x) for x in a["not_built"]))
                st.markdown("**最佳实践锚点**：" + "；".join(e(x) for x in a["sources"]))
                rows = [[L["turn"][x["turn_type"]], L["dimension"][x["dimension"]],
                         x["expected_generation"], x["expected_branch"], x["input"]]
                        for x in cases
                        if x["archetype"] == a["id"] and
                        matches(x, q, dim, risk, turn, human, only, a_index)]
                if rows:
                    st.markdown(mini_table(rows, ["回合", "维度", "期望", "分支", "输入"]),
                                unsafe_allow_html=True)
                else:
                    st.caption("当前筛选下此项目没有匹配用例。")
        st.divider() if i % 2 == 1 else None

    # --------------------------------------------------------------- cases
    st.subheader("评测用例明细")
    df = pd.DataFrame([{
        "用例": x["case_id"], "项目": f"{x['archetype']} {a_index[x['archetype']]['name_zh']}",
        "回合": L["turn"][x["turn_type"]], "维度": L["dimension"][x["dimension"]],
        "风险": x["risk_tier"], "证据态": x["expected_evidence_state"],
        "期望": x["expected_generation"], "分支": x["expected_branch"],
        "人工复核": x["requires_human_review"], "输入": x["input"],
        "规则理由": x["rule_reason"],
    } for x in sel])
    if len(df):
        st.dataframe(df, hide_index=True, height=420)
        st.download_button("导出当前筛选 CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           "project_design_cases.csv", "text/csv")
    else:
        st.warning("没有符合条件的用例。")

    # ------------------------------------------------------------ boundaries
    st.divider()
    st.caption(meta["method"])
    st.caption(f"数据来源：{' · '.join(meta['sources'])} · 引擎指纹 "
               f"`{meta['engine_sha256'][:16]}…` · 生成时间 {meta['generated_at']}")
    st.caption("同一份 dashboard_data.json 也驱动 project_design/dashboard/index.html "
               "（自包含离线页面）。本页只读，不调用模型、不写文件、不产生评分。")
