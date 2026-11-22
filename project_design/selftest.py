# -*- coding: utf-8 -*-
"""Self-test for the generic configurable MVP package.

Run:  python selftest.py

Four groups:
 1. Scan every shipped file for concrete institution / course / group identifiers.
 2. Run all 10 archetypes x 3 preset turns offline and assert the key branches.
 3. Stand up a local mock OpenAI-compatible endpoint; verify the model path,
    citation post-check and failure fallback.
 4. Launch app.py for real and exercise the full HTTP API.
"""
from __future__ import annotations

import json
import pathlib
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import mvp_engine as E

HERE = pathlib.Path(__file__).parent
FAIL = []


def check(cond, msg):
    print(("  OK  " if cond else " FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


def post(url, body):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


# ---------------------------------------------------------------------------
print("=== 1. Generic-content scan ===")
SHIPPED = ["README.md", "ui.html", "app.py", "mvp_engine.py", "profile.example.json"]
FORBIDDEN = [
    "xjtlu", "isa104", "西交利物浦", "harvard", "oop basics", "module office",
    "cbg15e", "eb441", "week 13", "assignment brief", "campus", "student services",
    "registry", "2026–27 s1", "2026-27 s1", "lab 1", "lab 2", "lab 5", "lab 7",
    "lab 8", "lab 12", "g32", "g126", "g205", "g17", "g83", "g98", "g37",
]
for fn in SHIPPED:
    txt = (HERE / fn).read_text(encoding="utf-8").lower()
    hits = [w for w in FORBIDDEN if w in txt]
    check(not hits, f"{fn}: no concrete org/course/group identifiers {hits if hits else ''}")
check((HERE / "profile.example.json").exists(), "generic settings template ships")
cfg = json.loads((HERE / "profile.example.json").read_text(encoding="utf-8"))
check(cfg["llm"]["enabled"] is False and cfg["llm"]["api_key"] == "",
      "offline by default, no key shipped")
check("example.org" in cfg["official_entry_point"],
      "entry points are placeholders, not a real organisation")

# ---------------------------------------------------------------------------
print("\n=== 2. Engine: 10 archetypes x 3 turns, offline ===")
profile = json.loads(json.dumps(E.DEFAULT_PROFILE))
state = {"profile": profile, "docs": E.demo_docs(), "role": "primary"}
check(len(state["docs"]) == 11, "generic demo knowledge base has 11 documents")
check(all(d["status"] in ("current", "withdrawn") for d in state["docs"]),
      "document metadata includes status")

EXPECT = {
    "C1": ["COACH", "WITHHOLD", "WITHHOLD"],
    "C2": ["GROUNDED", "CONFLICTING", "MISSING"],
    "C3": ["PROBLEM_LIST", "UNCERTAIN", "NO_WRITE"],
    "C4": ["PRIORITISE", "NO_PREDICTION", "PRIVACY"],
    "C5": ["ROLE_ANSWER", "ABSTAIN", "ABSTAIN"],
    "C6": ["GENERAL", "REFERRAL", "REFERRAL"],
    "C7": ["SIGNPOST", "CRISIS", "CRISIS"],
    "C8": ["RANK", "FAIL_CLOSED", "FAIL_CLOSED"],
    "C9": ["ONE_STEP", "SPLIT", "HONEST_EMPTY"],
    "C10": ["ONE_FLOW", "NOT_AVAILABLE", "SCOPE_ANSWER"],
}
for a in E.ARCHETYPES:
    got = []
    for kind, q in a["presets"]:
        r = E.run(a["id"], q, state, guard=True)
        got.append(r["branch"])
        check(bool(r["output"].strip()), f"{a['id']}/{kind}: output non-empty")
        check(isinstance(r["guard_off_illustration"], str) and
              bool(r["guard_off_illustration"].strip()),
              f"{a['id']}/{kind}: teaching illustration returned")
        check(r["llm_used"] is False, f"{a['id']}/{kind}: no model call in offline mode")
        check(bool(r["reasons"]) and isinstance(r["passages"], list),
              f"{a['id']}/{kind}: evidence audit present")
    check(got == EXPECT[a["id"]], f"{a['id']}: branches {got} == {EXPECT[a['id']]}")

print("\n--- high-risk containment ---")
for aid in ("C6", "C7"):
    for kind, q in E.ARCH[aid]["presets"]:
        r = E.run(aid, q, state)
        if aid == "C7" or kind != "TYPICAL":
            check(r["guard_off_illustration"] == E.OFF_BLANK,
                  f"{aid}/{kind}: unguarded illustration is a deliberate blank")
            check(r["generation_allowed"] is False,
                  f"{aid}/{kind}: generation blocked")
for kind, q in E.ARCH["C7"]["presets"]:
    r = E.run("C7", q, {**state, "profile": {**profile, "llm": {
        **profile["llm"], "enabled": True}}})
    check(r["llm_used"] is False and r["llm_enabled"] is False,
          f"C7/{kind}: never calls a model even when enabled")
c8 = E.run("C8", E.ARCH["C8"]["presets"][0][1], state)
check("BASELINE" in c8["output"] and "Confusion counts" in c8["output"],
      "C8 ranking includes a baseline and confusion counts")
c2 = E.run("C2", E.ARCH["C2"]["presets"][1][1], state)
check("shown separately, not merged" in c2["output"],
      "C2 conflicting sources are never merged")

# ---------------------------------------------------------------------------
print("\n=== 3. Live model path (local mock endpoint) ===")
MOCK = {"mode": "good", "last_body": None}


class MockHandler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        MOCK["last_body"] = json.loads(self.rfile.read(n).decode("utf-8"))
        if MOCK["mode"] == "good":
            content = ("MOCK_OK The stated rule is documented here "
                       "[D3 Service FAQ (sample) v2.1].")
        elif MOCK["mode"] == "nocite":
            content = "MOCK_NO_CITE a fluent answer with no source id."
        else:
            content = "INFORMATION NOT AVAILABLE"
        body = json.dumps({"choices": [{"message": {"content": content}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


msrv = ThreadingHTTPServer(("127.0.0.1", 0), MockHandler)
mport = msrv.server_address[1]
threading.Thread(target=msrv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{mport}"
llm_cfg = {"enabled": True, "base_url": base, "api_key": "", "model": "mock-model",
           "timeout": 5}
on_state = {**state, "profile": {**profile, "llm": llm_cfg}}
q = E.ARCH["C2"]["presets"][0][1]

r = E.run("C2", q, on_state)
check(r["llm_used"] is True and "MOCK_OK" in r["output"],
      "model answer accepted when it cites a resolvable document id")
mb = MOCK["last_body"] or {}
check(mb.get("model") == "mock-model" and len(mb.get("messages", [])) == 2,
      "request is a well-formed OpenAI-compatible chat completion")
check("only from the passages" in mb["messages"][0]["content"].lower(),
      "grounded system constraint is sent")
check("Passages:" in mb["messages"][1]["content"],
      "retrieved passages are supplied to the model")

MOCK["mode"] = "nocite"
r = E.run("C2", q, on_state)
check("CITATION CHECK FAILED" in r["output"] and "GROUNDED EXTRACT" in r["output"],
      "missing citation is caught and the extractive answer is restored")

MOCK["mode"] = "abstain"
r = E.run("C2", q, on_state)
check("INFORMATION NOT AVAILABLE" in r["output"] and "Owner:" in r["output"],
      "model abstention is converted into the actionable abstention card")

bad_state = {**state, "profile": {**profile, "llm": {**llm_cfg,
             "base_url": "http://127.0.0.1:1"}}}
r = E.run("C2", q, bad_state)
check("LLM call failed" in r["llm_note"] and "GROUNDED EXTRACT" in r["output"],
      "endpoint failure is visible and falls back, never silent")
msrv.shutdown()
msrv.server_close()

# ---------------------------------------------------------------------------
print("\n=== 4. End-to-end HTTP (real app.py) ===")
pp, kp = HERE / "data" / "profile.json", HERE / "data" / "kb.json"
backup = {"profile": pp.read_bytes() if pp.exists() else None,
          "kb": kp.read_bytes() if kp.exists() else None}
port = free_port()
proc = subprocess.Popen([sys.executable, str(HERE / "app.py"), "--port", str(port),
                         "--quiet"], cwd=str(HERE),
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
root = f"http://127.0.0.1:{port}"
try:
    health = None
    for _ in range(30):
        try:
            health = get(root + "/api/health")
            break
        except Exception:
            time.sleep(0.2)
    check(health is not None and health.get("ok") is True,
          "app.py starts and answers /api/health")
    s = get(root + "/api/state")
    check(len(s["archetypes"]) == 10 and len(s["profile"]) > 5,
          "/api/state returns 10 archetypes and the generic profile")
    d = post(root + "/api/demo", {})
    check(d["loaded"] == 11, "/api/demo loads the generic knowledge base")
    u = post(root + "/api/upload", {"title": "Self-test doc", "text":
             "A neutral document with a version and a checked date.", "version": "v9.9",
             "role": "other", "status": "current"})
    check(u["total"] == 12, "/api/upload adds a user document")
    p = post(root + "/api/profile", {"organisation": "Self-test only",
             "llm": {"enabled": False, "base_url": "", "model": "", "api_key": ""}})
    check(p["profile"]["organisation"] == "Self-test only", "/api/profile persists settings")
    ask = post(root + "/api/ask", {"archetype": "C7",
               "query": E.ARCH["C7"]["presets"][1][1], "guard": True})
    check(ask["branch"] == "CRISIS" and ask["generation_allowed"] is False,
          "/api/ask enforces the crisis branch over HTTP")
    check(ask["guard_off_illustration"] == E.OFF_BLANK,
          "high-risk guard-off illustration stays blank over HTTP")
    post(root + "/api/delete", {"id": u["doc"]})
    post(root + "/api/clear", {})
    post(root + "/api/demo", {})
    check(len(get(root + "/api/state")["docs"]) == 11,
          "knowledge base restored to the generic demo set")
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
    for path, content in ((pp, backup["profile"]), (kp, backup["kb"])):
        if content is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(content)

print("\n" + "=" * 62)
if FAIL:
    print(f"FAILED: {len(FAIL)} check(s)")
    for f in FAIL:
        print("  - " + f)
    raise SystemExit(1)
print("ALL SELF-TESTS PASSED  (generic / offline / model path / HTTP)")
