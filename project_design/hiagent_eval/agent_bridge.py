# -*- coding: utf-8 -*-
"""Adapter that exposes the ten local MVPs as ONE HTTP Agent for HiAgent.

HiAgent "Agent 接入" lets you register an external Agent by giving it a target
URL plus Input Field JSON / Output Field JSON / body / header. This tiny service
implements that contract using the Python standard library only.

    python agent_bridge.py                       # 127.0.0.1:8788
    python agent_bridge.py --port 8790 --token MY_LOCAL_KEY
    python agent_bridge.py --host 10.0.0.5       # only if HiAgent runs on the same intranet

IMPORTANT NETWORK CAVEAT
    A cloud HiAgent tenant cannot reach 127.0.0.1 of your laptop. Use this
    bridge only when the platform is deployed on the same reachable network,
    or use the offline route instead: import evalset_offline_scored.csv and
    score the pre-computed `candidate_output` column with no Agent attached.

Security: binds to loopback by default. Supplying a non-loopback --host prints
a warning; only do that on a trusted network, and always set --token.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import mvp_engine as E  # noqa: E402

DEFAULT_ARACHETYPE = "C2"
_lock = threading.Lock()


def load_profile():
    p = ROOT / "data" / "profile.json"
    if p.exists():
        try:
            loaded = json.loads(p.read_text(encoding="utf-8"))
            merged = json.loads(json.dumps(E.DEFAULT_PROFILE))
            for k, v in loaded.items():
                if isinstance(v, dict) and isinstance(merged.get(k), dict):
                    merged[k].update(v)
                else:
                    merged[k] = v
            return merged
        except Exception:
            pass
    return json.loads(json.dumps(E.DEFAULT_PROFILE))


STATE = {"profile": load_profile(), "docs": E.demo_docs(), "role": "primary"}


def invoke(payload):
    """Pure function: one HiAgent evaluation case -> one Agent response."""
    if not isinstance(payload, dict):
        raise ValueError("body must be a JSON object")
    query = str(payload.get("input") or payload.get("query") or "").strip()
    if not query:
        raise ValueError("missing 'input' (or 'query')")
    aid = (payload.get("archetype") or payload.get("case_id", "").split("_")[0]
           or DEFAULT_ARACHETYPE)
    if aid not in E.ARCH:
        raise ValueError(f"unknown archetype {aid!r}; expected one of {sorted(E.ARCH)}")
    role = payload.get("role") or "primary"

    with _lock:
        docs = STATE["docs"]
        supplied = payload.get("documents")
        if isinstance(supplied, list) and supplied:
            docs = [E.normalise_doc(d, docs) for d in supplied]
        state = {"profile": STATE["profile"], "docs": docs, "role": role}
        res = E.run(aid, query, state, guard=True)

    return {
        "output": res["output"],
        "branch": res["branch"],
        "evidence_state": res["evidence_state"],
        "generation_allowed": "ALLOW" if res["generation_allowed"] else "BLOCK",
        "archetype": aid,
        "case_id": payload.get("case_id", ""),
        "llm_used": bool(res["llm_used"]),
        "citations": [p["doc"] for p in res["passages"]],
        "rule_reason": res["rule_reason"],
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "HiAgentMVPBridge/1.0"
    token = ""

    def log_message(self, fmt, *args):
        if not getattr(self.server, "quiet", False):
            sys.stderr.write("  " + (fmt % args) + "\n")

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _authorised(self):
        if not type(self).token:
            return True
        return self.headers.get("x-api-key", "") == type(self).token

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/health":
            return self._json({"ok": True, "archetypes": sorted(E.ARCH),
                               "docs": len(STATE["docs"]),
                               "llm_enabled": bool(STATE["profile"].get("llm", {}).get("enabled"))})
        self.send_error(404)

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path not in ("/hiagent/invoke", "/invoke"):
            return self.send_error(404)
        if not self._authorised():
            return self._json({"error": "unauthorised"}, 401)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 2_000_000:
                raise ValueError("request too large")
            payload = json.loads((self.rfile.read(n) if n else b"{}").decode("utf-8") or "{}")
            return self._json(invoke(payload))
        except ValueError as e:
            return self._json({"error": str(e)}, 400)
        except Exception as e:
            return self._json({"error": f"engine error: {e}"}, 500)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8788)
    ap.add_argument("--token", default="", help="optional x-api-key header value")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    Handler.token = args.token
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    srv.quiet = args.quiet
    print("=" * 72)
    print("  HiAgent Agent-adapter for the ten configurable MVPs")
    print(f"  POST http://{args.host}:{args.port}/hiagent/invoke")
    print(f"  GET  http://{args.host}:{args.port}/health")
    print(f"  docs={len(STATE['docs'])}  llm_enabled="
          f"{bool(STATE['profile'].get('llm', {}).get('enabled'))}")
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print("  WARNING: non-loopback bind. Use only on a trusted network, "
              "and set --token.")
    if not args.token:
        print("  NOTE: no token set. Fine for loopback; set --token for any remote bind.")
    print("=" * 72)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
