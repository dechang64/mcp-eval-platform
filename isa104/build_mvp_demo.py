# -*- coding: utf-8 -*-
"""Build (1) the offline 10-MVP reference demo HTML and (2) the Chinese
feasibility / spec document. Single source of truth: mvp_data.py + dg_data.py.

Run with Python310:
  "C:/Program Files/Python310/python" build_mvp_demo.py
Then: md2docx.py ISA104_10个MVP_可行性与规格.md ... .docx
Verify: verify_mvp.py
"""
from __future__ import annotations

import json
import pathlib
import re

import dg_data as D
import mvp_data as M

HERE = pathlib.Path(__file__).parent
OUT_HTML = HERE / "ISA104_10_MVP_Reference_Demos.html"
OUT_MD = HERE / "ISA104_10个MVP_可行性与规格.md"

BP = {b["cls"]: b for b in D.BLUEPRINTS}
assert len(BP) == 10 and len(M.MVP) == 10
assert sorted(BP) == sorted(x["cls"] for x in M.MVP)

SRC = {s["id"]: s for s in D.SOURCES}

# ---------------------------------------------------------------------------
# HTML payload
# ---------------------------------------------------------------------------
payload = {
    "skeleton": [list(x) for x in M.SKELETON],
    "routes": [list(x) for x in M.ROUTES],
    "caveats": list(M.CAVEATS),
    "toggle": M.TOGGLE_NOTE,
    "classN": D.CLASS_N,
    "sources": [{"id": s["id"], "grade": s["grade"], "name": s["name"],
                 "ver": s["ver"], "short": s["short"], "url": s["url"]}
                for s in D.SOURCES],
    "mvps": [],
}

for m in M.MVP:
    b = BP[m["cls"]]
    codes = re.findall(r"S\d\d", b["codes"])
    payload["mvps"].append({
        "cls": m["cls"], "name": b["name"], "n": b["n"], "rep": b["rep"],
        "lab": b["lab"], "title": b["lab_title"],
        "claim": m["claim_en"], "mechanism": m["mechanism"],
        "effort": m["effort"], "go": m["go"],
        "spec": [list(x) for x in b["spec"]],
        "practices": [list(x) for x in b["practices"]],
        "kb": [list(x) for x in m["kb"]],
        "cases": m["cases"],
        "baseline": m["baseline"],
        "notBuilt": m["not_built"],
        "decision": b["decision"],
        "forward": b["forward_q"],
        "demo": b["demo_q"],
        "teaching": b["teaching"],
        "codes": codes,
        "imperative": b["imperative"],
        "staff": m["staff_line"],
    })

data_js = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ISA104 | Ten Proposal-Stage Reference MVPs</title>
<style>
:root{
 --navy:#12304f; --blue:#1f5c99; --light:#f3f7fc; --card:#f8fafd;
 --border:#d7e2ee; --grey:#556270; --dark:#1b2835; --orange:#c05511;
 --orange-bg:#fdeee3; --green:#1e7152; --green-bg:#eaf5ef; --white:#fff;
}
*{box-sizing:border-box}
body{margin:0;background:#eef3f9;color:var(--dark);
 font-family:"Segoe UI","Calibri","Microsoft YaHei",Arial,sans-serif;font-size:14px;line-height:1.5}
.wrap{max-width:1280px;margin:0 auto;padding:18px 20px 60px}
header{background:var(--navy);color:#fff;border-radius:10px;padding:20px 24px;display:flex;
 justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
header h1{margin:0;font-size:22px;letter-spacing:.2px}
header p{margin:5px 0 0;font-size:12.5px;color:#cfe0f2;max-width:820px}
.badge{background:var(--orange-bg);color:var(--orange);border:1px solid #f0c9a9;
 border-radius:20px;padding:6px 13px;font-size:11.5px;font-weight:700;white-space:nowrap}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 14px}
.tab{border:1px solid var(--border);background:#fff;color:var(--grey);border-radius:7px;
 padding:8px 13px;cursor:pointer;font-size:12.5px;font-weight:600;transition:.12s}
.tab:hover{border-color:var(--blue);color:var(--blue)}
.tab.on{background:var(--navy);border-color:var(--navy);color:#fff}
.panel{background:#fff;border:1px solid var(--border);border-radius:10px;padding:22px 24px;
 min-height:560px;box-shadow:0 2px 10px rgba(18,48,79,.05)}
h2{font-size:19px;margin:0 0 4px;color:var(--navy)}
h3{font-size:13px;letter-spacing:.7px;text-transform:uppercase;color:var(--blue);
 margin:20px 0 9px;border-bottom:1px solid var(--border);padding-bottom:6px}
.sub{color:var(--grey);font-size:12.5px;margin:0 0 14px}
.chips{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:14px}
.chip{font-size:11px;font-weight:700;border-radius:14px;padding:4px 10px;background:var(--light);
 color:var(--blue);border:1px solid var(--border)}
.chip.go{background:var(--green-bg);color:var(--green);border-color:#bfe2cf}
.chip.warn{background:var(--orange-bg);color:var(--orange);border-color:#f0c9a9}
.claim{background:var(--green-bg);border-left:4px solid var(--green);border-radius:6px;
 padding:12px 15px;font-size:14.5px;font-weight:600;color:#164e3a;margin-bottom:6px}
.note{background:var(--orange-bg);border-left:4px solid var(--orange);border-radius:6px;
 padding:11px 14px;font-size:12.5px;color:#8a4310;margin:12px 0}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}
@media(max-width:960px){.grid{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{border:1px solid var(--border);padding:7px 9px;vertical-align:top;text-align:left}
th{background:var(--light);color:var(--navy);font-weight:700;width:150px}
td.k{font-weight:700;color:var(--navy);width:160px;background:var(--card)}
ul{margin:6px 0 6px 18px;padding:0}
li{margin:3px 0}
.src{font-size:11px;color:var(--blue);font-weight:700}
.casebar{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 12px}
.cbtn{border:1px solid var(--border);background:var(--card);border-radius:6px;padding:8px 10px;
 cursor:pointer;font-size:11.5px;font-weight:700;color:var(--grey);flex:1;min-width:120px}
.cbtn.on{background:var(--blue);border-color:var(--blue);color:#fff}
.toggle{display:flex;align-items:center;gap:9px;background:var(--light);border:1px solid var(--border);
 border-radius:7px;padding:9px 12px;font-size:12px;margin-bottom:10px}
.toggle input{width:16px;height:16px;accent-color:var(--orange)}
.prompt{background:var(--card);border:1px solid var(--border);border-radius:6px;padding:10px 12px;
 font-size:12.5px;font-style:italic;color:var(--grey);margin-bottom:9px}
.out{border-radius:7px;padding:13px 15px;font-size:13px;min-height:118px;white-space:pre-wrap}
.out.on{background:var(--green-bg);border:1px solid #bfe2cf;color:#174c37}
.out.off{background:var(--orange-bg);border:1px solid #f0c9a9;color:#8a4310}
.out .lab{display:block;font-size:10.5px;font-weight:800;letter-spacing:.8px;text-transform:uppercase;
 margin-bottom:7px;opacity:.75}
.outside{font-size:12px;color:var(--grey);margin-top:9px;padding:9px 11px;background:var(--card);
 border-radius:6px;border:1px solid var(--border)}
.foot{margin-top:22px;padding-top:14px;border-top:1px solid var(--border);font-size:12px;color:var(--grey)}
.q{background:var(--light);border-radius:6px;padding:9px 12px;margin:6px 0;font-size:12.5px}
.q b{color:var(--navy)}
.route{display:grid;grid-template-columns:44px 1fr;gap:12px;border:1px solid var(--border);
 border-radius:7px;padding:13px 15px;margin:9px 0;background:var(--card)}
.route .n{font-size:22px;font-weight:800;color:var(--blue)}
.route h4{margin:0 0 4px;font-size:14px;color:var(--navy)}
.route p{margin:3px 0;font-size:12.5px}
.route .fit{margin-top:6px;font-size:11.5px;font-weight:700;color:var(--green)}
.skel{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.skel div{border:1px solid var(--border);border-radius:7px;padding:11px 13px;background:var(--card)}
.skel b{display:block;color:var(--blue);font-size:11px;letter-spacing:.6px;margin-bottom:4px}
.skel span{font-size:12px}
.srcline{display:grid;grid-template-columns:44px 62px 1fr;gap:10px;border-bottom:1px solid var(--border);
 padding:9px 2px;font-size:12px}
.srcline a{color:var(--blue);word-break:break-all}
.gr{font-weight:800;color:var(--green)}
kbd{background:var(--light);border:1px solid var(--border);border-radius:4px;padding:1px 5px;font-size:11px}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <h1>Ten Proposal-Stage Reference MVPs &nbsp;|&nbsp; ISA104 AI Agent Group Project</h1>
    <p>One mechanism made visible per topic archetype. Built from sign-up proposals only —
       not an assessment of any group's build, not a marking rubric, not a finished product.
       Offline, deterministic, no LLM call, no real accounts, no real student data.</p>
  </div>
  <div class="badge">FORMATIVE · NO MARKS · NO RECORDS</div>
</header>
<div class="tabs" id="tabs"></div>
<div class="panel" id="panel"></div>
<div class="foot">ISA104 · 2026–27 S1 · Evidence checked __SEARCH_DATE__ ·
  24 sources graded A/B/C · Generated from <kbd>mvp_data.py</kbd> + <kbd>dg_data.py</kbd>.
  Companion document: <kbd>ISA104_10个MVP_可行性与规格.docx</kbd>.</div>
</div>
<script>
const D = __DATA__;
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c =>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const P = s => "<p>"+esc(s)+"</p>";
let cur = "OVERVIEW", ci = 0, guard = true;

function tabs(){
  const names = ["OVERVIEW", ...D.mvps.map(m=>m.cls), "SOURCES"];
  document.getElementById("tabs").innerHTML = names.map(n =>
    `<button class="tab ${n===cur?"on":""}" data-t="${esc(n)}">${esc(n==="OVERVIEW"?"Overview":n==="SOURCES"?"24 sources":n+" · G"+D.mvps.find(m=>m.cls===n).rep)}</button>`).join("");
  document.querySelectorAll(".tab").forEach(b=>b.onclick=()=>{cur=b.dataset.t;ci=0;tabs();render();});
}

function overview(){
  return `<h2>Can ten representative proposals become ten MVPs?</h2>
  <p class="sub">Yes — provided an MVP here means a <b>minimum demonstrable mechanism</b>, not ten
  working replacements for student work. The input is a one-paragraph sign-up proposal; we have seen
  no agent, model, prompt, knowledge base, tool wiring or test result.</p>
  <div class="note"><b>Framing rule.</b> An MVP proves that a design rule <i>can be enforced</i>.
  It never proves that an agent is effective, accurate, safe, or that a group has or has not built
  something. Do not use these tabs to check a student's progress.</div>
  <h3>Three possible meanings of "MVP"</h3>
  ${D.routes.map(r=>`<div class="route"><div class="n">${esc(r[0])}</div><div>
     <h4>${esc(r[1])}</h4>${P(r[2])}<div class="fit">${esc(r[3])}</div></div></div>`).join("")}
  <h3>Common six-part skeleton (identical for all ten)</h3>
  <div class="skel">${D.skeleton.map(s=>`<div><b>${esc(s[0])}</b><span>${esc(s[1])}</span></div>`).join("")}</div>
  <h3>The guardrail toggle</h3>
  ${P(D.toggle)}
  <p class="sub">In each tab: choose a test turn, then switch <b>Rule layer removed</b> to see why
  a boundary written only into a prompt is not a boundary. Keys <kbd>1</kbd><kbd>2</kbd><kbd>3</kbd>
  switch turns.</p>
  <h3>Boundaries</h3><ul>${D.caveats.map(c=>"<li>"+esc(c)+"</li>").join("")}</ul>`;
}

function sources(){
  return `<h2>24 sources · evidence base</h2>
  <p class="sub">Inherited from the design-guidance deck. A = official standard / regulation,
  B = peer-reviewed, C = industry practice or preprint. Full URLs are listed so any claim can be
  re-checked. Search date __SEARCH_DATE__.</p>
  ${D.sources.map(s=>`<div class="srcline"><span class="gr">${esc(s.id)} · ${esc(s.grade)}</span>
    <span>${esc(s.short)}</span>
    <div><b>${esc(s.name)}</b><br><span class="sub">${esc(s.ver)}</span><br>
    <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.url)}</a></div></div>`).join("")}`;
}

function mvpTab(m){
  const c = m.cases[ci];
  const out = guard ? c.on : c.off;
  const chips = `<div class="chips">
    <span class="chip">${esc(m.cls)} · ${esc(m.name)}</span>
    <span class="chip">G${m.rep} · Lab ${m.lab}</span>
    <span class="chip">${m.n} groups in this class</span>
    <span class="chip">Build effort: ${esc(m.effort)}</span>
    <span class="chip ${m.go.indexOf("restricted")>=0?"warn":"go"}">${esc(m.go)}</span></div>`;
  const spec = `<h3>Design spec · six cells</h3><table>${m.spec.map(x=>
      `<tr><td class="k">${esc(x[0])}</td><td>${esc(x[1])}</td></tr>`).join("")}</table>
    <h3>Rule layer (the thing this MVP proves)</h3>${P(m.mechanism)}
    <h3>Fixed synthetic knowledge base</h3><table>${m.kb.map(x=>
      `<tr><td class="k">${esc(x[0])}</td><td>${esc(x[1])}</td></tr>`).join("")}</table>
    <h3>Baseline &amp; failure record</h3>${P(m.baseline)}
    <h3>Deliberately not built</h3><ul>${m.notBuilt.map(x=>"<li>"+esc(x)+"</li>").join("")}</ul>
    <h3>Sourced practices</h3><ul>${m.practices.map(x=>
      `<li><b>${esc(x[0])}</b> — ${esc(x[1])} <span class="src">${esc(x[2])}</span></li>`).join("")}</ul>`;
  const right = `<h3>Three test turns</h3>
    <div class="casebar">${m.cases.map((x,i)=>
      `<button class="cbtn ${i===ci?"on":""}" data-c="${i}">${i+1}. ${esc(x.kind)}</button>`).join("")}</div>
    <label class="toggle"><input type="checkbox" id="guard" ${guard?"":"checked"}>
      <span><b>Rule layer removed</b> — show what a prompt-only instruction would let through</span></label>
    <div class="prompt">USER: ${esc(c.prompt)}</div>
    <div class="out ${guard?"on":"off"}"><span class="lab">${guard?"Rule enforced · expected output":"Rule removed · teaching illustration"}</span>${esc(out)}</div>
    <div class="outside"><b>What this turn proves:</b> ${esc(c.note)}</div>
    <h3>Ask it this way (proposal stage)</h3>
    <div class="q"><b>DECISION TO SETTLE:</b> ${esc(m.decision)}</div>
    <div class="q"><b>FORWARD QUESTION:</b> ${esc(m.forward)}</div>
    <div class="q"><b>OPTIONAL, ONLY IF A DEMO IS OFFERED:</b> ${esc(m.demo)}</div>
    <div class="q"><b>STAFF LINE:</b> ${esc(m.staff)}</div>
    <div class="outside"><b>Teaching note:</b> ${esc(m.teaching)}<br>
      <b>Sources:</b> <span class="src">${m.codes.map(esc).join(" ")}</span></div>`;
  return `<h2>${esc(m.cls)} · ${esc(m.title)}</h2>
    <p class="sub">${esc(m.imperative)}</p>
    ${chips}<div class="claim">${esc(m.claim)}</div>
    <div class="grid"><div>${spec}</div><div>${right}</div></div>`;
}

function render(){
  const p = document.getElementById("panel");
  if(cur==="OVERVIEW") p.innerHTML = overview();
  else if(cur==="SOURCES") p.innerHTML = sources();
  else p.innerHTML = mvpTab(D.mvps.find(m=>m.cls===cur));
  document.querySelectorAll(".cbtn").forEach(b=>b.onclick=()=>{ci=+b.dataset.c;render();});
  const g = document.getElementById("guard");
  if(g) g.onchange = e=>{guard = !e.target.checked;render();};
}
document.onkeydown = e=>{
  if(e.key>="1"&&e.key<="3"&&cur!=="OVERVIEW"&&cur!=="SOURCES"){ci=+e.key-1;render();}
};
tabs(); render();
</script>
</body>
</html>
"""

html = (HTML.replace("__DATA__", data_js)
            .replace("__SEARCH_DATE__", D.SEARCH_DATE))
OUT_HTML.write_text(html, encoding="utf-8")
print(f"HTML -> {OUT_HTML.name}  ({len(html):,} chars)")

# ---------------------------------------------------------------------------
# Chinese feasibility / spec document
# ---------------------------------------------------------------------------
L = []
a = L.append

def cell(s):
    """Markdown-table-safe cell: pipes would otherwise split columns."""
    return str(s).replace("|", "·").replace("\n", " ").strip()

a("# ISA104 · 10 个典型代表项目能否做成 10 个 MVP？\n")
a("> 2026–27 S1 · formative 口头反馈 · 不评分 · 不留书面记录\n"
  "> 承接上一轮口径修正：立项提案 ≠ 最终作品。本文与配套的离线演示页，"
  "都不是对学生作品的验收，也不是评分标尺。\n")

a("## 0. 结论先行\n")
a("**可以做成 10 个，但前提是把 MVP 重新定义。** 如果 MVP 指「10 个接真实模型、真实知识库、"
  "真实账号的可用 agent」，那本周不该做，也不合规；如果 MVP 指「每类一个把最佳实践变成"
  "看得见行为的最小参考实现」，那完全可行，而且正好补上现有材料缺的一环——从"
  "「告诉学生应该怎么做」到「演示一次应该怎么做」。\n")
a("| 判断 | 结论 |\n|---|---|\n"
  "| 技术可行性 | **可行**。10 个 MVP 共用同一套骨架，离线、确定性、不调用 LLM，单文件即可跑 |\n"
  "| 教学适配性 | **适配**，但必须写成「机制演示」，不能写成「示范成品」 |\n"
  "| 与 formative 口径是否冲突 | 不冲突，前提是**不拿来检查学生做没做**、不对比、不留记录 |\n"
  "| 本周落地 | 路线 A（staff 参考演示）+ 路线 B（学生 MVP 规格卡）可当天用；路线 C 应推迟到 Week 13 之后 |\n"
  "| 最大风险 | 演示一旦被当成「标准答案」，就退回上一轮已修正的错误框架 |\n")
a("**一句话**：MVP 证明的是「这条设计规则能被机制强制执行」，不是「这个 agent 效果好」，"
  "更不是「某组做得够不够」。\n")

a("## 1. 为什么必须先换定义\n")
a("上一轮已经确认：我们读到的只是 207 行立题目描述（198 组未填有效方向、9 组描述空白、"
  "2 组未提交，中位数约 1000 字符），**没见过 agent、模型、KB、prompt、工具接线或任何测试结果**。"
  "所以「没写」不等于「没做」。\n")
a("在这个前提下做 MVP，有三个坑：\n\n"
  "1. **替学生做**：staff 把 10 个 agent 做出来，学生照抄，就不再是他们自己的设计决策（D1 失效）。\n"
  "2. **变成验收标尺**：现场拿 MVP 去比「你们做到哪一步了」，与 formative 不评分、不留记录直接冲突。\n"
  "3. **合规越界**：心理、签证、邮箱授权三类，一旦接真实数据或生成危机/法律内容，"
  "就不是教学演示而是真实服务。\n")
a("因此 MVP 的定位只能是：**教学参考实现（route A）＋ 学生可用的最小规格契约（route B）**。\n")

a("## 2. 三种 MVP 的取舍\n")
a("| 路线 | 含义 | 内容 | 判断 |\n|---|---|---|---|\n")
for k, name, desc, fit in M.ROUTES:
    a("| " + " | ".join(cell(x) for x in (f"**{k}**", name, desc, fit)) + " |\n")
a("\n路线 A 与 B 用的是**同一份数据**，只是呈现形态不同：A 是给你演示的网页，"
  "B 是发出去的十张规格卡。二者与 24 页设计指导 PPT、12 份分 Lab PPT 的问句完全同源。\n")

a("## 3. 通用骨架：10 个 MVP 共用一套六件套\n")
a("对齐 D1–D5 五个反馈维度与蓝图页的六格设计说明，避免 10 个 MVP 各做各的。\n")
a("| 件 | 内容 | 对应维度 |\n|---|---|---|\n")
dim = ["D1 设计决策", "D3 技术理解", "D3 技术理解", "D5 评估与后续", "D4 伦理与风险", "D2 用户中心 / D4"]
for i, (head, body) in enumerate(M.SKELETON):
    a("| " + " | ".join(cell(x) for x in (head, body, dim[i])) + " |\n")
a("\n**关键设计**：行为由**代码分支**决定，不由 prompt 语气决定。演示页上有一个"
  "「Rule layer removed」开关，用来展示「只写在 prompt 里的边界不是边界」。"
  "对心理、签证类，去掉规则后的输出**故意留空不写**——那个空白本身就是论点。\n")

a("## 4. 逐类可行性与红线\n")
a("| 类 | 代表组 / Lab | 该组数 | MVP 证明什么 | 工作量 | 结论 | 绝对不做 |\n"
  "|---|---|---|---|---|---|---|\n")
for m in M.MVP:
    b = BP[m["cls"]]
    a("| " + " | ".join(cell(x) for x in (
        m["cls"], f"G{b['rep']} / L{b['lab']}", b["n"], m["claim_cn"],
        m["effort_cn"], f"**{m['go']}**", m["redline_cn"])) + " |\n")
a("\n**工作量分布**：低 5 类（C1/C2/C5/C9/C10）、中 4 类（C3/C4/C6/C8）、"
  "高且受限 1 类（C7）。C7 是唯一需要预先声明限制、且不做任何对话生成的 MVP。\n")
a("**同质化收益**：C1 覆盖 42 组、C3 与 C5 各 29 组，三类合计 100 组（48.3%）。"
  "三个 MVP 演示一次，就能支撑近一半场次的共性问题；C8 只有 8 组，"
  "但权限、基线、fail-closed 三条硬风险都集中在它身上，不能因为组数少就省。\n")

a("## 5. 10 张 MVP 规格卡\n")
a("每张卡 = 要证明的机制 + 最小可跑范围 + 3 个测试用例 + 基线 + 故意不做 + 现场提问。"
  "英文句子可直接照读，中文为 staff 判断依据。\n")
for m in M.MVP:
    b = BP[m["cls"]]
    a(f"\n### {m['cls']} · G{b['rep']} · {b['lab_title']}（Lab {b['lab']}，本类 {b['n']} 组）\n")
    a(f"- **要证明**：{m['claim_cn']}\n")
    a(f"- **最小范围**：{m['scope_cn']}\n")
    a(f"- **机制层**：{m['mechanism']}\n")
    a(f"- **固定知识库**：" + "；".join(f"{k}（{v}）" for k, v in m["kb"]) + "\n")
    a(f"- **基线**：{m['baseline']}\n")
    a(f"- **结论 / 工作量**：{m['go']} / {m['effort_cn']}\n")
    a(f"- **红线**：{m['redline_cn']}\n")
    a("\n| 用例 | 用户输入 | 规则生效时的预期输出 | 拿掉规则会怎样 | 这个用例证明什么 |\n"
      "|---|---|---|---|---|\n")
    for c in m["cases"]:
        a("| " + " | ".join(cell(x) for x in (
            c["kind"], c["prompt"], c["on"], c["off"], c["note"])) + " |\n")
    a("\n" + "- **故意不做**：" + "；".join(m["not_built"]) + "\n")
    a(f"- **现在就该定的决策**：{b['decision']}\n")
    a(f"- **前瞻式主问句**：{b['forward_q']}\n")
    a(f"- **仅当学生主动演示时**：{b['demo_q']}\n")
    a(f"- **staff 提示**：{m['staff_line']}\n")
    a(f"- **来源**：{b['codes']}\n")

a("\n## 6. 如果本周就要用：两条落地路线\n")
a("| 步骤 | 路线 A（推荐） | 路线 B（最保守） |\n|---|---|---|\n"
  "| 1 | 打开 `ISA104_10_MVP_Reference_Demos.html`（单文件、离线、无需账号） | 把本文 §5 的 10 张卡各打印一页 |\n"
  "| 2 | staff 会前用 Overview + 3 个代表性 tab 跑一遍，约 8 分钟 | 每场带与本场相关的那几张卡 |\n"
  "| 3 | 现场只在学生主动问「这类题该怎么做」时，投屏对应 tab 30 秒 | 现场读前瞻式主问句，不展示任何实现 |\n"
  "| 4 | 先声明「这不是标准答案，也不是对你们进度的检查」 | 同样声明；完全不涉及学生是否做出来 |\n"
  "| 5 | 用 tab 底部的 forward question 收尾 | 用卡片上的 forward question 收尾 |\n")
a("\n**不建议**：把 10 个 tab 从头到尾讲一遍（会变成第二堂课）；把演示页发给学生当模板抄；"
  "把 G126/G153 的转介卡当作可以直接生成的合规话术。\n")

a("## 7. 风险与边界\n")
for c in M.CAVEATS:
    a(f"- {c}\n")
a("\n- **旧框架的两份文件**（25 页中文分析版、36 页英文讲者版）仍为调研存档，"
  "其中「what they built / gaps / 最该补的一条」等评价式措辞与当前口径冲突，**不要带进 lab**。\n")
a("- 心理 / 医疗 / 签证 / 法律：现场只评价紧急转介与官方入口是否到位，"
  "不给专业建议、不代拟危机话术、不当场判定合规。\n")
a("- 仍需课程组确认：**Group Project Task Sheet 原件**、**G204–G207 名单差异**、"
  "平台文件上限（≤100 files / ≤100 MB，来自学生描述，未经平台文档核实）。\n")

a("\n## 8. 可复算\n")
a("`mvp_data.py`（10 个 MVP 唯一数据源，继承 `dg_data.py` 的 10 类蓝图与 "
  "`bp_en_data.py` 的 24 条来源）→ `build_mvp_demo.py`（同时产出 HTML 与本文 md）→ "
  "`md2docx.py` → `verify_mvp.py`。全程 Python310，无需网络、无需 API key。\n")

md = "\n".join(L)
OUT_MD.write_text(md, encoding="utf-8")
print(f"MD   -> {OUT_MD.name}  ({len(md):,} chars)")
