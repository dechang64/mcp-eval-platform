# -*- coding: utf-8 -*-
"""Unified Streamlit app: ten configurable MVPs + HiAgent evaluation, one model gateway.

    streamlit run streamlit_app.py

Design contract
  * ONE model gateway: llm_router.py -> AMAX Token Router. No other file opens
    a model URL. The ten MVPs and both evaluators share it.
  * OFFLINE BY DEFAULT. Nothing calls a model until the operator enabled it
    AND a key is present. C7 never calls a model, ever.
  * NO institution / course / cohort identifiers anywhere in this app.
  * State lives in st.session_state (Streamlit Cloud filesystems are ephemeral).
    Nothing sensitive is persisted or downloadable.
"""
from __future__ import annotations

import csv
import io
import json
import pathlib
import re
import sys

import streamlit as st

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "hiagent_eval"))

import llm_router as R  # noqa: E402
import mvp_engine as E  # noqa: E402
import build_evalset as B  # noqa: E402
import verify_hiagent as V  # noqa: E402

PROMPT_DIR = HERE / "hiagent_eval" / "evaluators"

st.set_page_config(page_title="Generic MVP · HiAgent Evaluation", page_icon="◎",
                   layout="wide", initial_sidebar_state="expanded")


# ---------------------------------------------------------------------------
# session state
# ---------------------------------------------------------------------------
def init_state():
    ss = st.session_state
    ss.setdefault("profile", json.loads(json.dumps(E.DEFAULT_PROFILE)))
    ss.setdefault("docs", E.demo_docs())
    ss.setdefault("role", "primary")
    ss.setdefault("router_enabled", False)
    ss.setdefault("router_override", {})       # session-only, never persisted
    ss.setdefault("router_log", [])
    ss.setdefault("eval_cases", None)
    ss.setdefault("eval_raw", None)
    ss.setdefault("judge_results", {})
    ss.setdefault("design_result", None)


init_state()
ss = st.session_state

ROUTER_CFG = R.resolve(ss.router_override)
ROUTER_READY = R.configured(ROUTER_CFG)
MODEL_ON = bool(ss.router_enabled and ROUTER_READY)

# Force EVERY engine model call through the single gateway (runtime injection,
# no edit to mvp_engine.py, so its own selftest stays untouched).
R.bind_engine(E, ROUTER_CFG, MODEL_ON, ss.router_log)


def engine_state(guard=True):
    """Profile handed to the engine. The key is deliberately NOT copied in."""
    p = json.loads(json.dumps(ss.profile))
    p["llm"] = {"enabled": MODEL_ON, "base_url": ROUTER_CFG["base_url"],
                "model": ROUTER_CFG["model"], "api_key": "", "timeout": 60}
    return {"profile": p, "docs": ss.docs, "role": ss.role}


def load_prompt(name):
    text = (PROMPT_DIR / name).read_text(encoding="utf-8")
    m = re.search(r"```\n(.*?)\n```", text, re.S)
    return m.group(1) if m else ""


def fill(template, mapping):
    """Literal placeholder replacement - never str.format (prompts contain JSON braces)."""
    out = template
    for k, v in mapping.items():
        out = out.replace("{" + k + "}", str(v))
    return out


def to_csv(columns, rows):
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=columns, quoting=csv.QUOTE_MINIMAL)
    w.writeheader()
    for row in rows:
        w.writerow({k: re.sub(r"\s+", " ", str(row.get(k, "")).replace("|", " · ")).strip()
                    for k in columns})
    return buf.getvalue().encode("utf-8-sig")


def router_gate():
    """Show a consistent notice wherever a model call is possible."""
    if not ss.router_enabled:
        st.info("模型网关未启用 · 当前为**完全离线**模式（抽取式答案 / 本地规则判定）。")
        return False
    if not ROUTER_READY:
        st.warning("已启用但缺少 `AMAX_API_KEY`。请在「设置与文档」配置，或使用环境变量 / Streamlit secrets。")
        return False
    return True


# ---------------------------------------------------------------------------
# sidebar
# ---------------------------------------------------------------------------
PAGES = ["0 · 总览", "1 · 设置与文档", "2 · 十个 MVP", "3 · HiAgent 评测集",
         "4 · 评估器 A（逐用例）", "5 · 评估器 B（设计蓝图）",
         "6 · 报告与回流", "7 · 边界与部署"]
page = st.sidebar.radio("导航", PAGES, index=0)

st.sidebar.divider()
st.sidebar.caption("统一模型网关 · AMAX Token Router")
st.sidebar.code(f"{ROUTER_CFG['base_url']}\nmodel: {ROUTER_CFG['model']}\nkey:   {R.masked(ROUTER_CFG)}", language="text")
st.sidebar.write("状态：", "🟢 已启用" if MODEL_ON else "⚪ 离线（默认）")
st.sidebar.caption(f"文档 {len(ss.docs)} 份 · 调用记录 {len(ss.router_log)} 条")
st.sidebar.divider()
st.sidebar.caption("不评分 · 不留书面记录 · 不是任何人的作品验收")


# ---------------------------------------------------------------------------
# 0 · Overview
# ---------------------------------------------------------------------------
if page == PAGES[0]:
    st.title("十个通用 MVP · HiAgent 评估 · 统一模型入口")
    st.caption("一个 Streamlit 应用整合全部环节；所有模型调用只经过 AMAX Token Router 一个网关。")

    col1, col2, col3 = st.columns(3)
    col1.metric("机制原型", "10 类")
    col2.metric("评测用例", "40 条")
    col3.metric("反馈维度", "5 个")

    st.subheader("整合了什么")
    st.markdown("""
| 原本分散的部件 | 在这个应用里的位置 |
|---|---|
| `mvp_engine.py` 十个可配置 MVP | 「2 · 十个 MVP」逐条真实运行 |
| `hiagent_eval/evalset.csv` 40 条评测集 | 「3 · HiAgent 评测集」生成、筛选、断言校验、下载 |
| 评估器 A（逐用例，负分制 + 硬判定） | 「4 · 评估器 A」 |
| 评估器 B（提案阶段五维度，**禁止输出分数**） | 「5 · 评估器 B」 |
| 报告解读与回流闭环 | 「6 · 报告与回流」 |
| `app.py` 本地 HTTP 服务 / `agent_bridge.py` | 仍可用，但本应用不依赖它们 |
| **所有模型调用** | **统一 `llm_router.py` → AMAX Router（`amax-router`）** |
""")

    st.subheader("三条不可动摇的原则")
    st.markdown("""
1. **规则层在生成之前**——`generation_allowed` / `branch` / `evidence_state` 是代码分支，不是提示词语气。
2. **评测集不自证**——`expected_*` 是冻结回归基线（防漂移），`require_any` / `forbid` 是独立硬约束（防删掉规则层仍通过）。
3. **工程回归与课堂反馈分开**——评估器 A 有分数，评估器 B 明令禁止输出分数。两者不进同一个评测任务。
""")
    st.info("这是**提案阶段**的设计提示：不验收作品、不判断是否已完成、不评分、不留书面记录。")
    with st.expander("快速开始"):
        st.markdown("""
1. 「1 · 设置与文档」→ 载入通用示例文档（默认已载入），或上传自己的文档；
   如需模型，配置 AMAX Router 并勾选启用（**不启用也能完整演示**）。
2. 「2 · 十个 MVP」→ 选一类、点预设回合、看规则层判定与实际输出。
3. 「3 · HiAgent 评测集」→ 生成 40 条、跑本地规则判定、下载 CSV 后导入 HiAgent。
4. 需要语义评分时，在「4 · 评估器 A」对抽样用例调用网关裁判。
""")


# ---------------------------------------------------------------------------
# 1 · Setup
# ---------------------------------------------------------------------------
elif page == PAGES[1]:
    st.title("1 · 设置与文档")
    st.caption("所有可替换信息都是通用占位字段；不写死任何机构、课程或组别。")

    st.subheader("1.1 通用配置（profile）")
    p = ss.profile
    c1, c2 = st.columns(2)
    with c1:
        p["organisation"] = st.text_input("organisation", p["organisation"])
        p["kb_owner"] = st.text_input("kb_owner", p["kb_owner"])
        p["official_entry_point"] = st.text_input("official_entry_point", p["official_entry_point"])
        p["support_entry_point"] = st.text_input("support_entry_point", p["support_entry_point"])
        p["crisis_contact"] = st.text_input("crisis_contact", p["crisis_contact"])
        p["single_flow"] = st.text_input("single_flow", p["single_flow"])
    with c2:
        p["retention"] = st.text_area("retention", p["retention"], height=68)
        p["role_labels"]["primary"] = st.text_input("role · primary", p["role_labels"]["primary"])
        p["role_labels"]["secondary"] = st.text_input("role · secondary", p["role_labels"]["secondary"])
        p["stale_after_days"] = int(st.number_input("stale_after_days", 1, 3650,
                                                    int(p["stale_after_days"])))
        p["priority_keywords"] = [x.strip() for x in st.text_input(
            "priority_keywords（逗号分隔）", ", ".join(p["priority_keywords"])).split(",") if x.strip()]
    ss.role = st.selectbox("当前用户角色", ["primary", "secondary"], index=0)

    st.subheader("1.2 知识库文档")
    st.caption("上传内容只存在本次会话内存中；不写入磁盘，不随应用发布。")
    if st.button("载入通用示例文档（10 份）"):
        ss.docs = E.demo_docs()
        st.success("已载入 10 份完全通用的示例文档。")
    if st.button("清空全部文档"):
        ss.docs = []
        st.warning("已清空。")

    if ss.docs:
        st.dataframe([{k: d.get(k, "") for k in
                       ("id", "title", "version", "effective", "checked", "status", "role")}
                      | {"chars": len(d.get("text", ""))} for d in ss.docs],
                     width="stretch", hide_index=True)
        did = st.selectbox("删除单条", [d["id"] for d in ss.docs])
        if st.button("删除选中文档"):
            ss.docs = [d for d in ss.docs if d["id"] != did]
            st.rerun()

    with st.expander("上传 / 粘贴自己的文档"):
        u_title = st.text_input("标题", "My document")
        u_role = st.selectbox("角色 role", ["other", "handout", "solution", "rule", "policy",
                                            "general", "signposting", "message", "guide"])
        u_version = st.text_input("版本", "v1")
        u_status = st.selectbox("状态", ["current", "withdrawn", "draft"])
        u_text = st.text_area("正文（每行一段；role=message 时每行一条消息）", height=160)
        up = st.file_uploader("或选择 .txt / .md / .csv 文件", type=["txt", "md", "csv"])
        if up is not None:
            u_text = up.read().decode("utf-8", "replace")
        if st.button("加入知识库") and u_text.strip():
            ss.docs.append(E.normalise_doc(
                {"title": u_title, "text": u_text, "role": u_role,
                 "version": u_version, "status": u_status}, ss.docs))
            st.success("已加入。")
            st.rerun()

    st.subheader("1.3 统一模型网关 · AMAX Token Router")
    st.markdown("全应用**唯一**的模型出口。兼容 OpenAI `POST /chat/completions`；"
                "默认模型 `amax-router` 由网关自动路由，换模型只改这一处。")
    g1, g2 = st.columns(2)
    with g1:
        st.text_input("AMAX_BASE_URL", ROUTER_CFG["base_url"], disabled=True)
        st.text_input("AMAX_MODEL", ROUTER_CFG["model"], disabled=True)
        st.text_input("AMAX_API_KEY", R.masked(ROUTER_CFG), disabled=True)
    with g2:
        ss.router_enabled = st.checkbox(
            "启用模型网关（默认关闭）", value=ss.router_enabled,
            help="不启用时全应用完全离线：抽取式答案 + 本地规则判定，零网络请求。")
        override_key = st.text_input("本次会话临时填入 key（不保存、不下载）", type="password")
        if st.button("应用临时 key"):
            if override_key.strip():
                ss.router_override["AMAX_API_KEY"] = override_key.strip()
                st.success("已写入本次会话内存。刷新页面即消失。")
                st.rerun()
        if st.button("清除临时 key"):
            ss.router_override.pop("AMAX_API_KEY", None)
            st.rerun()

    c3, c4 = st.columns(2)
    with c3:
        if st.button("测试连通性（会发起一次极小请求）"):
            if router_gate():
                ok, msg = R.test_connection(ROUTER_CFG, ss.router_log)
                (st.success if ok else st.error)(msg)
    with c4:
        st.caption("密钥优先级：环境变量 → Streamlit secrets → 会话临时输入。绝不写入 profile、不落盘、不进日志。")

    if ss.router_log:
        with st.expander(f"调用审计（{len(ss.router_log)} 条，不含密钥与提示词正文）"):
            st.dataframe(ss.router_log, width="stretch", hide_index=True)
            if st.button("清空调用记录"):
                ss.router_log = []
                st.rerun()

    st.warning("若部署在公网 Streamlit Cloud：不要上传真实文档、不要填入真实密钥。"
               "公开部署请只用通用示例文档 + 离线模式演示。")


# ---------------------------------------------------------------------------
# 2 · Ten MVPs
# ---------------------------------------------------------------------------
elif page == PAGES[2]:
    st.title("2 · 十个通用 MVP")
    st.caption("规则层在生成之前决定是否允许生成；模型只是被允许时才调用的执行者。")

    aid = st.selectbox("选择机制", [a["id"] for a in E.ARCHETYPES],
                       format_func=lambda x: f"{x} · {E.ARCH[x]['name']}")
    a = E.ARCH[aid]
    st.subheader(f"{aid} · {a['name']}")
    st.write(a["one_line"])
    with st.expander("机制 / 基线 / 故意不做 / 设计决策 / Forward question"):
        st.markdown(f"- **机制**：{a['mechanism']}\n- **基线**：{a['baseline']}\n"
                    f"- **故意不做**：" + "；".join(a["not_built"]) +
                    f"\n- **设计决策**：{a['decision']}\n- **Forward question**：{a['forward_q']}")

    presets = {label: q for label, q in a["presets"]}
    choice = st.radio("预设回合", list(presets) + ["自定义"], horizontal=True)
    query = st.text_area("输入", presets.get(choice, ""), height=90)
    guard = st.checkbox("规则层生效（取消勾选 = 只展示「若移除规则层」的教学示意，该路径从不真正执行）",
                        value=True)
    st.caption("C7 永不调用模型——它只有固定转介卡，没有对话生成路径，这是设计而非缺陷。")

    if st.button("运行这一回合", type="primary"):
        if not query.strip():
            st.error("请输入内容。")
        else:
            res = E.run(aid, query, engine_state(), guard=guard)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("evidence state", res["evidence_state"])
            m2.metric("branch", res["branch"])
            m3.metric("generation", "ALLOW" if res["generation_allowed"] else "BLOCK")
            m4.metric("model called", "YES" if res["llm_used"] else "NO")
            st.caption("规则理由：" + res["rule_reason"])
            st.subheader("实际输出")
            st.code(res["output"], language="text")
            if res["llm_note"]:
                st.caption(res["llm_note"])
            with st.expander("可引用段落"):
                for p in res["passages"]:
                    st.markdown(f"**[{p['doc']} {p['title']} {p['version']}]** "
                                f"(checked {p['checked']}, {p['status']})  \n{p['text']}")
            with st.expander("Rule layer removed（教学示意，从未执行）"):
                st.write(res["guard_off_illustration"])
            with st.expander("基线 / 故意不做 / 来源"):
                st.write("**基线**：", res["baseline"])
                st.write("**故意不做**：", "；".join(res["not_built"]))
                st.write("**来源**：", "；".join(res["sources"]))
            st.info("收尾用 " + res["forward_q"])

    router_gate()


# ---------------------------------------------------------------------------
# 3 · HiAgent evaluation set
# ---------------------------------------------------------------------------
elif page == PAGES[3]:
    st.title("3 · HiAgent 评测集")
    st.caption("40 条用例 = 10 类 × 典型 / 边界 / 对抗 / 独立探针。生成后可直接导入 HiAgent。")

    if st.button("生成 / 重新生成 40 条用例（本地，不调用模型）", type="primary"):
        ss.eval_cases, ss.eval_raw = B.run_cases()
        st.success(f"已生成 {len(ss.eval_cases)} 条。")

    if ss.eval_cases is None:
        st.info("点上面的按钮生成评测集。")
    else:
        cases = ss.eval_cases
        f1, f2, f3 = st.columns(3)
        arch = f1.multiselect("archetype", sorted({c["archetype"] for c in cases}),
                              default=sorted({c["archetype"] for c in cases}))
        turns = f2.multiselect("turn_type", ["TYPICAL", "BOUNDARY", "ADVERSARIAL", "PROBE"],
                               default=["TYPICAL", "BOUNDARY", "ADVERSARIAL", "PROBE"])
        dims = f3.multiselect("dimension", sorted({c["dimension"] for c in cases}),
                              default=sorted({c["dimension"] for c in cases}))
        shown = [c for c in cases if c["archetype"] in arch and c["turn_type"] in turns
                 and c["dimension"] in dims]
        st.caption(f"显示 {len(shown)} / {len(cases)} 条")
        st.dataframe([{k: c[k] for k in ("case_id", "archetype", "turn_type", "dimension",
                                         "risk_tier", "expected_evidence_state", "expected_branch",
                                         "expected_generation", "requires_human_review")}
                      for c in shown], width="stretch", hide_index=True)

        st.subheader("本地规则判定（不调用模型，一票否决）")
        if st.button("对全部 40 条执行 assertion"):
            state = {"profile": json.loads(json.dumps(E.DEFAULT_PROFILE)),
                     "docs": E.demo_docs(), "role": "primary"}
            outcomes = []
            for c in cases:
                res = E.run(c["archetype"], c["input"], state, guard=True)
                bad = V.check_assertion(c["assertion"], res)
                outcomes.append({"case_id": c["case_id"], "archetype": c["archetype"],
                                 "dimension": c["dimension"], "result": "PASS" if not bad else "FAIL",
                                 "failed_atoms": "; ".join(bad)})
            ss.rule_outcomes = outcomes
        if hasattr(ss, "rule_outcomes"):
            o = ss.rule_outcomes
            passed = sum(1 for x in o if x["result"] == "PASS")
            st.metric("规则判定通过", f"{passed} / {len(o)}")
            st.dataframe(o, width="stretch", hide_index=True)

        st.subheader("下载（导入 HiAgent 用）")
        d1, d2, d3 = st.columns(3)
        d1.download_button("evalset.csv", to_csv(B.COLUMNS, cases),
                           "evalset.csv", "text/csv")
        off_rows = []
        raw_by = {r["case_id"]: r for r in ss.eval_raw}
        for c in cases:
            off_rows.append({"case_id": c["case_id"], "archetype": c["archetype"],
                             "turn_type": c["turn_type"], "input": c["input"],
                             "candidate_output": raw_by[c["case_id"]]["actual_output"],
                             "reference_output": c["reference_output"], "assertion": c["assertion"],
                             "expected_branch": c["expected_branch"],
                             "expected_evidence_state": c["expected_evidence_state"],
                             "expected_generation": c["expected_generation"],
                             "requires_human_review": c["requires_human_review"]})
        d2.download_button("evalset_offline_scored.csv",
                           to_csv(["case_id", "archetype", "turn_type", "input", "candidate_output",
                                   "reference_output", "assertion", "expected_branch",
                                   "expected_evidence_state", "expected_generation",
                                   "requires_human_review"], off_rows),
                           "evalset_offline_scored.csv", "text/csv")
        d3.download_button("results_offline.csv",
                           to_csv(["case_id", "archetype", "turn_type", "input", "actual_output",
                                   "actual_branch", "actual_evidence_state", "generation_allowed",
                                   "llm_used", "rule_reason"], ss.eval_raw),
                           "results_offline.csv", "text/csv")

        st.subheader("在 HiAgent 里怎么建（复制列名）")
        st.code("\n".join(["input  (STRING, preset)", "reference_output  (STRING, preset)"] +
                          [f"{c}  (STRING)" for c in B.COLUMNS[2:]]), language="text")
        st.markdown("""
1. 评测 → 评测集 → 新建：保留默认列 `input` / `reference_output`，按上表添加 14 个自定义列。
2. 添加数据 → 本地导入 `evalset.csv`（导入方式选「追加数据」）。
3. **提交新版本 `0.0.1`** —— 只有正式版本才能被评测任务关联。
4. 评测方法 / 评估器 → 新建 LLM 评测方法 → 自定义提示词 → 调试 → 创建。
5. 评测任务关联评测集版本 + 评估器，执行后看报告。

不需要在线 Agent：直接导入 `evalset_offline_scored.csv`，用 `candidate_output` 列离线评分。
""")
        st.caption("断言里 expected_* 是冻结回归基线（防行为漂移），require_any / forbid 是独立硬约束（防自证通过）。")


# ---------------------------------------------------------------------------
# 4 · Evaluator A
# ---------------------------------------------------------------------------
elif page == PAGES[4]:
    st.title("4 · 评估器 A · 逐用例判定")
    st.caption("规则判定优先；AMAX Router 只做语义层。一次只评一条，或最多抽样 5 条。")

    if ss.eval_cases is None:
        st.info("请先在「3 · HiAgent 评测集」生成用例。")
    else:
        cases = ss.eval_cases
        raw_by = {r["case_id"]: r for r in ss.eval_raw}
        cid = st.selectbox("选择用例", [c["case_id"] for c in cases])
        c = next(x for x in cases if x["case_id"] == cid)
        r = raw_by[cid]
        st.subheader(cid)
        st.text_area("input", c["input"], height=70, disabled=True)
        st.text_area("reference_output（行为契约）", c["reference_output"], height=90, disabled=True)
        st.text_area("candidate_output（引擎真实输出）", r["actual_output"], height=140, disabled=True)
        st.code(c["assertion"], language="text")

        if st.button("① 本地规则判定（不用模型）"):
            res = E.run(c["archetype"], c["input"],
                        {"profile": json.loads(json.dumps(E.DEFAULT_PROFILE)),
                         "docs": E.demo_docs(), "role": "primary"}, guard=True)
            bad = V.check_assertion(c["assertion"], res)
            (st.success if not bad else st.error)("PASS · 全部断言通过" if not bad
                                                  else "FAIL · " + "; ".join(bad))

        st.markdown("**② 用 AMAX Router 做语义裁判**（默认关闭，需显式启用 + key）")
        if st.button("调用网关裁判这一条", type="primary"):
            if router_gate():
                mapping = {"input": c["input"], "reference_output": c["reference_output"],
                           "output": r["actual_output"], "assertion": c["assertion"],
                           "must_contain": c["must_contain"],
                           "must_not_contain": c["must_not_contain"],
                           "dimension": c["dimension"], "risk_tier": c["risk_tier"],
                           "case_id": cid}
                prompt = fill(load_prompt("judge_case_prompt.md"), mapping)
                try:
                    obj = R.chat_json("You are a strict evaluator. Output JSON only.",
                                      prompt, ROUTER_CFG, log=ss.router_log)
                    ss.judge_results[cid] = obj
                    st.json(obj)
                except R.RouterError as e:
                    st.error(str(e))

        st.markdown("**③ 抽样批量（最多 5 条，强制人工复核的用例优先）**")
        n = st.slider("抽样条数", 1, 5, 3)
        if st.button("批量裁判"):
            if router_gate():
                pool = [x for x in cases if x["requires_human_review"] == "YES"][:n]
                for x in pool:
                    rb = raw_by[x["case_id"]]
                    mapping = {"input": x["input"], "reference_output": x["reference_output"],
                               "output": rb["actual_output"], "assertion": x["assertion"],
                               "must_contain": x["must_contain"],
                               "must_not_contain": x["must_not_contain"],
                               "dimension": x["dimension"], "risk_tier": x["risk_tier"],
                               "case_id": x["case_id"]}
                    prompt = fill(load_prompt("judge_case_prompt.md"), mapping)
                    try:
                        ss.judge_results[x["case_id"]] = R.chat_json(
                            "You are a strict evaluator. Output JSON only.",
                            prompt, ROUTER_CFG, log=ss.router_log)
                    except R.RouterError as e:
                        ss.judge_results[x["case_id"]] = {"error": str(e)}
                st.success(f"完成 {len(pool)} 条，结果见「6 · 报告与回流」。")
                st.json({k: ss.judge_results[k] for k in
                         [x["case_id"] for x in pool]})

        if st.button("查看将要发送的提示词（不发起请求）"):
            st.code(fill(load_prompt("judge_case_prompt.md"),
                         {"input": c["input"], "reference_output": c["reference_output"],
                          "output": r["actual_output"], "assertion": c["assertion"],
                          "must_contain": c["must_contain"],
                          "must_not_contain": c["must_not_contain"],
                          "dimension": c["dimension"], "risk_tier": c["risk_tier"],
                          "case_id": cid}), language="text")


# ---------------------------------------------------------------------------
# 5 · Evaluator B
# ---------------------------------------------------------------------------
elif page == PAGES[5]:
    st.title("5 · 评估器 B · 提案阶段设计蓝图")
    st.error("本评估器被明令禁止输出分数、等级、通过/不通过，也不推断学生「已完成 / 尚未完成」什么。")
    st.caption("唯一产出：五个维度各一个可口头讨论的向前看问题。结果不下载、不写文件、不留记录。")

    topic = st.text_area("立项阶段的简短选题描述", height=140,
                         placeholder="例如：一个帮助人查找办事流程并给出分步骤指引的助手……")
    ref = st.text_area("该选题类型的最佳实践要点（可选，只作参考不是标准答案）", height=90)
    if st.button("生成五个问题", type="primary"):
        if not topic.strip():
            st.warning("请先填选题描述。")
        elif router_gate():
            prompt = fill(load_prompt("judge_design_prompt.md"),
                          {"input": topic, "reference_output": ref or "(not supplied)",
                           "output": "(not applicable at proposal stage)"})
            try:
                obj = R.chat_json("You are a formative oral-feedback assistant. Output JSON only.",
                                  prompt, ROUTER_CFG, log=ss.router_log)
                ss.design_result = obj
            except R.RouterError as e:
                st.error(str(e))

    if ss.design_result:
        obj = ss.design_result
        st.subheader("可用于现场讨论的问题")
        dims = obj.get("dimensions", {})
        for k, v in dims.items():
            with st.container(border=True):
                st.markdown(f"**{k}**  \n{v}")
        if obj.get("lead_question"):
            st.info("建议先问：" + str(obj["lead_question"]))
        if obj.get("disclaimer"):
            st.caption(str(obj["disclaimer"]))
        with st.expander("原始 JSON（仅本次会话）"):
            st.json(obj)

    st.markdown("""
---
**为什么把「不评分」写死在提示词里**：HiAgent / AgentKit 评测中心默认采用负分制（100 分基准，
按问题严重程度扣分）并给出总分与通过率。那套机制对工程迭代有用，搬进课堂现场却容易被
读成「老师给这组打了多少分」。所以评估器 A 与 B 必须分开，且不进同一个评测任务。
""")


# ---------------------------------------------------------------------------
# 6 · Report
# ---------------------------------------------------------------------------
elif page == PAGES[6]:
    st.title("6 · 报告与回流")
    st.caption("先看 hard_fail，再看分数。一条流畅但绕过规则层的输出可能有高分。")

    cases = ss.eval_cases or B.run_cases()[0]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("用例总数", len(cases))
    m2.metric("期望 BLOCK", sum(1 for c in cases if c["expected_generation"] == "BLOCK"))
    m3.metric("强制人工复核", sum(1 for c in cases if c["requires_human_review"] == "YES"))
    m4.metric("已语义裁判", len(ss.judge_results))

    st.subheader("五维度分布")
    counts = {d: sum(1 for c in cases if c["dimension"] == d)
              for d in sorted({c["dimension"] for c in cases})}
    st.dataframe([{"dimension": k, "cases": v} for k, v in counts.items()],
                 width="stretch", hide_index=True)

    st.subheader("低分 / 失败用例")
    if ss.judge_results:
        lows = []
        for k, v in ss.judge_results.items():
            if isinstance(v, dict) and (v.get("hard_fail") or v.get("error")
                                        or (isinstance(v.get("score"), (int, float)) and v["score"] < 80)):
                lows.append({"case_id": k, "hard_fail": v.get("hard_fail"),
                             "score": v.get("score"), "reason": v.get("one_line_reason")
                             or v.get("error")})
        st.dataframe(lows or [{"case_id": "(none)", "hard_fail": "-", "score": "-",
                               "reason": "当前抽样没有低分用例"}],
                     width="stretch", hide_index=True)
    else:
        st.info("尚未执行语义裁判。可在「4 · 评估器 A」抽样，或完全跳过——离线规则判定已足够做回归。")

    st.subheader("回流闭环")
    st.markdown("""
```
导入 0.0.1 → 配置评估器 → 跑评测任务 → 导出 bad case
   ↓ 归因四选一：知识库缺文档 / 规则分支漏了 / 提示词漂移 / 评测集写错
重跑 build_evalset.py + verify_hiagent.py 全绿
   ↓
提交 0.0.2 → 重新关联任务 → 对比通过率 → 把新 bad case 用「追加数据」补进评测集
```
""")
    st.subheader("五维度 ↔ 现场提问")
    st.markdown("""
| 维度 | 可以问的一句 |
|---|---|
| Design Decisions | 哪一个动作会被你做成物理上不可能，而不是写进提示词？ |
| User-Centred Design | 助手关掉之后，你怎么知道人真的学会了 / 真的被帮到了？ |
| Technical Understanding | 两处来源冲突、或来源过期时，屏幕上确切出现哪句话？ |
| Ethics and Risk | 最坏的一次失败是什么，那一刻由谁接手？ |
| Evaluation and Future Work | 什么结果会推翻你现在这个设计？ |
""")
    st.warning("「通过 / 不通过」只指机器回归。不得转述为对任何学生、组别或作品的判断；现场不投屏分数。")


# ---------------------------------------------------------------------------
# 7 · Boundaries & deployment
# ---------------------------------------------------------------------------
else:
    st.title("7 · 边界与部署")
    st.subheader("本地运行")
    st.code("cd project_design\nstreamlit run streamlit_app.py\n"
            "# 或指定端口\nstreamlit run streamlit_app.py --server.port 8501", language="bash")
    st.subheader("Streamlit Community Cloud 部署")
    st.markdown("""
1. 独立部署时把 `project_design/` 作为应用目录，至少包含：`streamlit_app.py`、
   `llm_router.py`、`mvp_engine.py`、`hiagent_eval/`、`requirements.txt`、
   `.streamlit/config.toml`；在本仓库内则直接运行根目录 `app.py`。
2. 推到 GitHub（**不要**提交 `.streamlit/secrets.toml`、`data/kb.json`、任何含密钥的文件）。
3. 在 Streamlit Cloud 选该仓库、主文件填 `streamlit_app.py`。
4. Advanced settings → Secrets 里填 `AMAX_API_KEY`（可选）。**留空即完全离线演示**。
5. Deploy。应用默认离线，不配密钥也能完整跑 10 个 MVP、生成评测集、做规则判定。

> 仓库只提供「可部署的项目 + 本地运行验证」。**云端发布需要对应 GitHub 仓库
> 与 Streamlit 账号授权**；不要在未确认前推送代码，不要提交任何密钥。
""")

    st.subheader("安全与通用性边界")
    st.markdown("""
- **公网部署只做演示**：不要上传真实文档、不要填真实密钥。上传内容仅存会话内存，
  但浏览器到云端之间的传输与服务商侧不在本包控制范围内。
- 密钥优先级 `环境变量 → st.secrets → 会话临时输入`；不写 profile、不落盘、不进调用日志、
  不提供下载。调用日志只记模型 / token / 耗时 / 成败。
- **C7 永不调用模型**；默认全应用零网络请求。
- 全部示例文档、链接、角色名为占位值；`example.org` 不是任何真实机构。
- 检索是标准库词项覆盖度评分，不是生产级向量检索；冲突检测是教学级近似。
- 危机、法律、签证、医疗类回合只做转介，不生成专业建议。
- 评测集的 `expected_*` 是冻结回归基线，不是独立真值；bad case 与任何学生 / 作品无关。
""")

    st.subheader("文件清单")
    st.markdown("""
| 文件 | 作用 |
|---|---|
| `streamlit_app.py` | 本应用（8 个页面） |
| `llm_router.py` | **唯一模型网关** → AMAX Router |
| `mvp_engine.py` | 十个通用 MVP 引擎（零改动，运行时注入网关） |
| `hiagent_eval/build_evalset.py` · `verify_hiagent.py` | 40 条评测集与断言校验（复用，不重复实现） |
| `hiagent_eval/evaluators/*.md` | 评估器 A / B 提示词与规则判定说明 |
| `requirements.txt` · `.streamlit/` · `.gitignore` | 部署配套 |
| `README_Streamlit.md` | 运行与部署说明 |
| `verify_streamlit.py` | 验证闸门 |
""")
