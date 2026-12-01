# -*- coding: utf-8 -*-
"""Single model gateway for the test-set generator.

This package does NOT define a second LLM client. It loads the existing
single AMAX Token Router gateway used by the ISA104 / OPC MVP packages:

    ISA104 Project/答疑准备/MVP_Runnable/llm_router.py

so all model traffic in this workspace still goes through one place, with one
key source (AMAX_API_KEY) and one base URL (https://ai.amaxsmp.com/v1).

The router's chat_json() hard-codes max_tokens=1200, which truncates a 24-item
JSON test set. We therefore call chat() directly with a larger token budget and
reuse the router's own fence stripper / audit-log format.
"""
from __future__ import annotations

import importlib.util
import json
import time
from pathlib import Path

ROUTER_PATH = (Path(__file__).resolve().parent.parent
               / "MVP_Runnable" / "llm_router.py")


def load_router():
    spec = importlib.util.spec_from_file_location("isa_llm_router", ROUTER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load single gateway at {ROUTER_PATH}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = load_router()


def config(overrides=None) -> dict:
    return R.resolve(overrides)


def available() -> bool:
    try:
        return R.configured(config())
    except Exception:
        return False


def call_json(system: str, user: str, cfg: dict, *, mode: str = "quota",
              max_tokens: int = 7000, retries: int = 1, log: list | None = None):
    """Return (parsed_dict, meta). Never logs the key or the prompt text."""
    last = ""
    for i in range(retries + 1):
        suffix = "" if i == 0 else (
            "\n\nYour previous reply was not valid JSON, or the JSON was "
            "truncated. Reply with ONE complete JSON object only, no Markdown "
            "fences, no explanation, and make sure the array is closed.")
        t0 = time.time()
        try:
            text = R.chat(system, user + suffix, cfg, temperature=0.0,
                          max_tokens=max_tokens, log=None)
            obj = json.loads(R._strip_fences(text))
            if not isinstance(obj, dict):
                raise ValueError("top-level JSON is not an object")
            meta = {"mode": mode, "attempt": i + 1, "ok": True,
                    "latency_ms": round((time.time() - t0) * 1000),
                    "model": cfg.get("model"), "chars": len(text)}
            if log is not None:
                log.append(meta)
            return obj, meta
        except Exception as e:
            last = str(e)
            meta = {"mode": mode, "attempt": i + 1, "ok": False,
                    "latency_ms": round((time.time() - t0) * 1000),
                    "model": cfg.get("model"), "error": last[:180]}
            if log is not None:
                log.append(meta)
    raise R.RouterError(f"model did not return usable JSON after {retries + 1} "
                        f"attempt(s): {last}")


if __name__ == "__main__":
    cfg = config()
    print("single gateway:", ROUTER_PATH)
    print("configured:", R.configured(cfg),
          "| model:", cfg.get("model"),
          "| key:", R.masked(cfg))
    ok, msg = R.test_connection(cfg)
    print("connectivity:", ok, msg)
