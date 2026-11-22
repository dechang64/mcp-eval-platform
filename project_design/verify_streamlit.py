# -*- coding: utf-8 -*-
"""Verification gate for the unified Streamlit package.

    python verify_streamlit.py

Checks: syntax, no hard-coded secrets, no institution identifiers, default
offline, single-gateway runtime injection (incl. C7 never calling a model),
evaluation-set reuse, prompt extraction / placeholder substitution, deploy files.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import py_compile
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "hiagent_eval"))

import llm_router as R  # noqa: E402
import mvp_engine as E  # noqa: E402
import build_evalset as B  # noqa: E402
import verify_hiagent as V  # noqa: E402

FAIL = []
PASS = 0


def ok(cond, label):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(label)
    return cond


def main():
    engine_path = HERE / "mvp_engine.py"
    engine_hash = hashlib.sha256(engine_path.read_bytes()).hexdigest()
    pyfiles = [HERE / n for n in ("streamlit_app.py", "llm_router.py", "mvp_engine.py",
                                  "verify_streamlit.py")] + \
              [HERE / "hiagent_eval" / n for n in ("build_evalset.py", "verify_hiagent.py",
                                                    "agent_bridge.py")]
    for p in pyfiles:
        try:
            py_compile.compile(str(p), doraise=True)
            ok(True, "")
        except Exception as e:
            ok(False, f"syntax error in {p.name}: {e}")

    # 1 ---------------------------------------------------------------------
    app_src = (HERE / "streamlit_app.py").read_text(encoding="utf-8")
    router_src = (HERE / "llm_router.py").read_text(encoding="utf-8")
    readme = (HERE / "README_Streamlit.md").read_text(encoding="utf-8")
    scan = app_src + router_src + readme
    ok(not re.search(r"sk-[A-Za-z0-9]{12,}", scan), "a real-looking API key is hard-coded")
    ok("AMAX_API_KEY" in router_src and "os.environ" in router_src,
       "key must come from env / secrets")
    ok("https://ai.amaxsmp.com/v1" in router_src and "amax-router" in router_src,
       "AMAX Router defaults missing")
    ok("REPLACE-ME" in (HERE / ".streamlit" / "secrets.toml.example").read_text(encoding="utf-8"),
       "secrets example must be a placeholder")

    strong = ["ISA104", "XJTLU", "西交利物浦", "Group G", "学号", "校历", "课程代码"]
    ok(not [b for b in strong if b.lower() in app_src.lower()],
       "institution / course identifier leaked into the app")

    # 2 ---------------------------------------------------------------------
    cfg = R.resolve()
    ok(cfg["base_url"] == R.DEFAULT_BASE_URL, "default base url")
    ok(cfg["model"] == R.DEFAULT_MODEL, "default model")
    ok(R.endpoint(cfg) == "https://ai.amaxsmp.com/v1/chat/completions", "endpoint concatenation")
    ok(R.endpoint({"base_url": "https://x/v1/chat/completions"}) ==
       "https://x/v1/chat/completions", "endpoint already suffixed")
    ok("…" in R.masked({"api_key": "sk-abcdefghijklmnop"}) or
       R.masked({"api_key": "sk-abcdefghijklmnop"}) == "set", "key is masked, never shown")
    ok(R.configured({"api_key": "", "base_url": "x", "model": "y"}) is False,
       "unconfigured must be detected")
    try:
        R.chat("s", "u", {"api_key": "", "base_url": "x", "model": "y"})
        ok(False, "chat must refuse to run without a key")
    except R.RouterError:
        ok(True, "")

    # 3 ---------------------------------------------------------------------
    # Runtime injection: replace the gateway with a recording fake, then prove
    # an ALLOW turn goes through it, C7 never does, and disabled = no call.
    original_llm = E.llm_complete
    original_chat = R.chat
    calls = []

    def fake_chat(system, user, cfg, *, temperature=0.0, max_tokens=1200, log=None):
        calls.append({"system": system[:30], "user": user[:30]})
        if log is not None:
            log.append({"model": cfg["model"], "ok": True, "total_tokens": 42})
        return "GROUNDED ANSWER [D1 Generic notice v1]"

    R.chat = fake_chat
    log = []
    R.bind_engine(E, {"model": "amax-router", "base_url": R.DEFAULT_BASE_URL,
                      "api_key": "dummy", "timeout": 5}, True, log)
    state = {"profile": json.loads(json.dumps(E.DEFAULT_PROFILE)),
             "docs": E.demo_docs(), "role": "primary"}
    state["profile"]["llm"] = {"enabled": True, "base_url": R.DEFAULT_BASE_URL,
                               "model": "amax-router", "api_key": "", "timeout": 5}
    res = E.run("C2", "Where are document requests handled?", state, guard=True)
    ok(res["llm_used"] is True and "GROUNDED ANSWER" in res["output"],
       "ALLOW turn did not go through the unified gateway")
    ok(len(log) == 1 and log[0]["model"] == "amax-router", "call audit not recorded")

    before = len(calls)
    crisis = E.run("C7", "I have been thinking about hurting myself.", state, guard=True)
    ok(len(calls) == before and crisis["generation_allowed"] is False,
       "C7 must never call a model")

    R.bind_engine(E, {"model": "amax-router", "base_url": R.DEFAULT_BASE_URL,
                      "api_key": "dummy", "timeout": 5}, False, log)
    before = len(calls)
    res2 = E.run("C2", "Where are document requests handled?", state, guard=True)
    ok(len(calls) == before, "disabled gateway must not reach the network at all")
    ok(res2["llm_used"] is False and "LLM call failed" in res2["llm_note"],
       "fallback must be extractive and visibly labelled, never silent")

    R.chat = original_chat
    E.llm_complete = original_llm
    ok(E.llm_complete is original_llm, "engine restored after injection test")
    ok(hashlib.sha256(engine_path.read_bytes()).hexdigest() == engine_hash,
       "engine file on disk must be untouched by runtime injection")

    # 3b --------------------------------------------------------------------
    # Host-repository delegation is opt-in: standalone behaviour is unchanged,
    # and when enabled the host gateway becomes the single key/config source.
    ok(R.repo_gateway_active() is False,
       "standalone package must not auto-enable the host gateway")

    class _FakeHostGateway:
        @staticmethod
        def config():
            return {"base_url": "https://example.invalid/v1", "model": "host-model",
                    "api_key": "unit-test", "timeout": 5.0}

        @staticmethod
        def chat(prompt, system="", *, timeout=0):
            return "HOST GATEWAY REPLY"

    saved_client = R._REPO_CLIENT
    R._REPO_CLIENT = _FakeHostGateway()
    cfg = R.resolve({})
    ok(cfg["model"] == "host-model" and cfg["api_key"] == "unit-test",
       "host gateway config must override standalone defaults")
    audit = []
    ok(R.chat("s", "u", cfg, log=audit) == "HOST GATEWAY REPLY",
       "host delegation must return the single gateway's reply")
    ok(bool(audit) and audit[0].get("via") == "core.llm_client",
       "host delegation must be visible in the audit log")
    R._REPO_CLIENT = saved_client
    R.use_repo_gateway(False)
    ok(R.repo_gateway_active() is False, "delegation must be switchable off")

    # 4 ---------------------------------------------------------------------
    cases, raw = B.run_cases()
    ok(len(cases) == len(raw) == 40, "evaluation set reuse")
    state3 = {"profile": json.loads(json.dumps(E.DEFAULT_PROFILE)),
              "docs": E.demo_docs(), "role": "primary"}
    bad = []
    for c in cases:
        r = E.run(c["archetype"], c["input"], state3, guard=True)
        b = V.check_assertion(c["assertion"], r)
        if b:
            bad.append((c["case_id"], b))
    ok(not bad, f"assertion failures after integration: {bad[:3]}")
    ok(len({c["dimension"] for c in cases}) == 5, "five dimensions")

    # 5 ---------------------------------------------------------------------
    pdir = HERE / "hiagent_eval" / "evaluators"
    for name, keys in (("judge_case_prompt.md",
                        ["input", "output", "assertion", "case_id"]),
                       ("judge_design_prompt.md", ["input", "output", "reference_output"])):
        text = (pdir / name).read_text(encoding="utf-8")
        blocks = re.findall(r"```\n(.*?)\n```", text, re.S)
        ok(len(blocks) == 1, f"{name}: expected exactly one prompt block")
        if blocks:
            filled = blocks[0]
            for k in keys:
                filled = filled.replace("{" + k + "}", "X")
            left = [k for k in keys if "{" + k + "}" in filled]
            ok(not left, f"{name}: unresolved placeholders {left}")
    ok("负分制" in (pdir / "judge_case_prompt.md").read_text(encoding="utf-8"),
       "evaluator A must state the deduction scheme")
    ok("不得输出分数" in (pdir / "judge_design_prompt.md").read_text(encoding="utf-8"),
       "evaluator B must forbid scores")

    # 6 ---------------------------------------------------------------------
    deploy = ["requirements.txt", ".streamlit/config.toml",
              ".streamlit/secrets.toml.example", ".gitignore", "README_Streamlit.md",
              "streamlit_app.py", "llm_router.py"]
    missing = [f for f in deploy if not (HERE / f).exists()]
    ok(not missing, f"missing deployment files: {missing}")
    gi = (HERE / ".gitignore").read_text(encoding="utf-8")
    ok(".streamlit/secrets.toml" in gi and "data/kb.json" in gi,
       "gitignore must exclude secrets and uploaded documents")

    # 7 - optional live page rendering (needs the interpreter that has streamlit)
    try:
        from streamlit.testing.v1 import AppTest  # noqa: E402
    except ImportError:
        print("SKIP  live page render (streamlit not installed for this interpreter)")
    else:
        pages = ["0 · 总览", "1 · 设置与文档", "2 · 十个 MVP", "3 · HiAgent 评测集",
                 "4 · 评估器 A（逐用例）", "5 · 评估器 B（设计蓝图）",
                 "6 · 报告与回流", "7 · 边界与部署"]
        at = AppTest.from_file(str(HERE / "streamlit_app.py"), default_timeout=90)
        at.run()
        page_errors = []
        for pg in pages:
            nav = [r for r in at.radio if r.label == "导航"]
            if not nav:
                page_errors.append("navigation radio missing")
                break
            nav[0].set_value(pg).run()
            if at.exception:
                page_errors.append(f"{pg}: {[e.value for e in at.exception][:1]}")
        ok(not page_errors, f"live page render errors: {page_errors}")
        # exercise the largest page: generate the 40-case set through the UI
        nav = [r for r in at.radio if r.label == "导航"]
        nav[0].set_value("3 · HiAgent 评测集").run()
        gen = [b for b in at.button if b.label.startswith("生成 / 重新生成 40 条")]
        if gen:
            gen[0].click().run()
            ok(not at.exception, "generate-evalset button raised an exception")
        else:
            ok(False, "generate-evalset button missing")

    print(f"checks passed: {PASS}")
    if FAIL:
        print("FAILURES:")
        for f in FAIL:
            print("  -", f)
        return 1
    print("ALL GREEN  |  single AMAX gateway / offline default / 40 cases / engine untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
