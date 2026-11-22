# -*- coding: utf-8 -*-
"""Local web app for the ten configurable MVPs.

Quickstart:
    python app.py                 # then open http://127.0.0.1:8787
    python app.py --port 9000    # choose another port

Standard library only. Binds to 127.0.0.1 (loopback) - not exposed to a network.
All settings and uploaded documents live in ./data/ as plain JSON.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import mvp_engine as E

HERE = pathlib.Path(__file__).parent
DATA = HERE / "data"
PROFILE_PATH = DATA / "profile.json"
KB_PATH = DATA / "kb.json"
EXAMPLE = HERE / "profile.example.json"
UI = HERE / "ui.html"

DATA.mkdir(exist_ok=True)
if not EXAMPLE.exists():
    EXAMPLE.write_text(json.dumps(E.DEFAULT_PROFILE, ensure_ascii=False, indent=2),
                       encoding="utf-8")

_state_lock = threading.Lock()


def load_state():
    if PROFILE_PATH.exists():
        profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    else:
        profile = json.loads(json.dumps(E.DEFAULT_PROFILE))
    # merge nested defaults so an older/partial profile still works
    for k, v in E.DEFAULT_PROFILE.items():
        if k not in profile:
            profile[k] = json.loads(json.dumps(v))
        elif isinstance(v, dict):
            for kk, vv in v.items():
                profile[k].setdefault(kk, vv)
    docs = json.loads(KB_PATH.read_text(encoding="utf-8")) if KB_PATH.exists() else []
    return {"profile": profile, "docs": docs, "role": "primary"}


def save_state(state):
    DATA.mkdir(exist_ok=True)
    PROFILE_PATH.write_text(json.dumps(state["profile"], ensure_ascii=False, indent=2),
                            encoding="utf-8")
    KB_PATH.write_text(json.dumps(state["docs"], ensure_ascii=False, indent=1),
                       encoding="utf-8")


STATE = load_state()
STATE["_runtime_role"] = "primary"


class Handler(BaseHTTPRequestHandler):
    server_version = "GenericMVP/1.0"

    def log_message(self, fmt, *args):
        if "--quiet" not in sys.argv:
            sys.stderr.write("  " + (fmt % args) + "\n")

    # -- helpers -----------------------------------------------------------
    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, ctype):
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2_000_000:
            raise ValueError("request too large (2 MB limit)")
        raw = self.rfile.read(n) if n else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    def _public_state(self):
        p = STATE["profile"]
        cfg = p.get("llm", {})
        return dict(
            profile=p,
            llm_configured=bool(cfg.get("base_url") and cfg.get("model")),
            docs=[{k: d.get(k, "") for k in
                   ("id", "title", "version", "effective", "checked", "owner",
                    "source", "status", "role", "note")} | {"chars": len(d.get("text", ""))}
                  for d in STATE["docs"]],
            archetypes=[{k: a[k] for k in ("id", "name", "one_line", "mechanism", "presets",
                                           "baseline", "not_built", "decision", "forward_q",
                                           "sources")} for a in E.ARCHETYPES],
        )

    # -- routes ------------------------------------------------------------
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            return self._file(UI, "text/html; charset=utf-8")
        if path == "/api/state":
            with _state_lock:
                return self._json(self._public_state())
        if path == "/api/health":
            return self._json({"ok": True, "python": sys.version.split()[0],
                               "docs": len(STATE["docs"])})
        self.send_error(404)

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        try:
            body = self._body()
        except Exception as e:
            return self._json({"error": f"bad request: {e}"}, 400)

        if path == "/api/profile":
            with _state_lock:
                for k in E.DEFAULT_PROFILE:
                    if k in body:
                        if isinstance(E.DEFAULT_PROFILE[k], dict) and isinstance(body[k], dict):
                            STATE["profile"].setdefault(k, {})
                            STATE["profile"][k].update(body[k])
                        else:
                            STATE["profile"][k] = body[k]
                save_state(STATE)
                return self._json({"ok": True, "profile": STATE["profile"]})

        if path == "/api/upload":
            with _state_lock:
                d = E.normalise_doc(body, STATE["docs"])
                if not d["text"]:
                    return self._json({"error": "document text is empty"}, 400)
                STATE["docs"].append(d)
                save_state(STATE)
                return self._json({"ok": True, "doc": d["id"], "total": len(STATE["docs"])})

        if path == "/api/delete":
            with _state_lock:
                did = body.get("id")
                before = len(STATE["docs"])
                STATE["docs"] = [d for d in STATE["docs"] if d.get("id") != did]
                save_state(STATE)
                return self._json({"ok": True, "removed": before - len(STATE["docs"])})

        if path == "/api/demo":
            with _state_lock:
                STATE["docs"] = E.demo_docs()
                save_state(STATE)
                return self._json({"ok": True, "loaded": len(STATE["docs"])})

        if path == "/api/clear":
            with _state_lock:
                STATE["docs"] = []
                save_state(STATE)
                return self._json({"ok": True, "loaded": 0})

        if path == "/api/ask":
            aid = body.get("archetype")
            if aid not in E.ARCH:
                return self._json({"error": "unknown archetype"}, 400)
            q = (body.get("query") or "").strip()
            if not q:
                return self._json({"error": "empty query"}, 400)
            with _state_lock:
                st = dict(profile=STATE["profile"], docs=STATE["docs"],
                          role=body.get("role") or "primary")
                guard = body.get("guard", True) is not False
                try:
                    res = E.run(aid, q, st, guard=guard)
                except Exception as e:
                    return self._json({"error": f"engine error: {e}"}, 500)
            return self._json(res)

        self.send_error(404)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print("=" * 66)
    print("  Ten configurable MVPs  |  generic edition  |  standard library only")
    print(f"  Open: http://127.0.0.1:{args.port}")
    print(f"  Documents: {KB_PATH}")
    print(f"  Settings:  {PROFILE_PATH}")
    print("  Offline by default. Fill Setup > LLM to enable a model endpoint.")
    print("  Press Ctrl+C to stop.")
    print("=" * 66)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
