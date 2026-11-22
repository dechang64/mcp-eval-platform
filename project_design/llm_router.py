# -*- coding: utf-8 -*-
"""Single model gateway for the whole package: AMAX Token Router.

Everything that needs a model goes through here - the ten MVPs' grounded
answers, evaluator A (per-case judge) and evaluator B (design guidance).
No other file opens a model URL directly.

AMAX Router is an OpenAI-compatible gateway:
    base  https://ai.amaxsmp.com/v1      (+ /chat/completions)
    model amax-router                    (automatic routing)
    auth  Authorization: Bearer <AMAX_API_KEY>

Configuration priority (never written to disk, never logged):
    1. environment variables AMAX_BASE_URL / AMAX_MODEL / AMAX_API_KEY
    2. Streamlit secrets (st.secrets) with the same names
    3. a session-only value supplied in the UI

This module deliberately has NO hard dependency on streamlit so that the
verification script can import it from plain Python.

Host-repository mode
--------------------
When the main app of the surrounding repository imports this package it calls
`use_repo_gateway()`. All model traffic then delegates to that repository's
single gateway (`core/llm_client.py`) and this module adds only a thin audit
wrapper - there is no second key source and no second provider request.
Standalone runs (package used on its own, offline checks, selftests) keep the
built-in OpenAI-compatible adapter below. The switch defaults to OFF, so no
existing verification changes behaviour.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://ai.amaxsmp.com/v1"
DEFAULT_MODEL = "amax-router"
DEFAULT_TIMEOUT = 60

# Set only by an explicit call from the host application. None = standalone mode.
_REPO_CLIENT = None


class RouterError(Exception):
    pass


def use_repo_gateway(enabled=True):
    """Delegate model calls to the host repository's single LLM gateway.

    Returns True when delegation is active, False when the host module is not
    importable (standalone package) or the switch is turned off. Never raises:
    a missing host gateway must not break offline usage.
    """
    global _REPO_CLIENT
    if not enabled:
        _REPO_CLIENT = None
        return False
    try:
        from core import llm_client  # type: ignore[import-not-found]
    except Exception:
        _REPO_CLIENT = None
        return False
    _REPO_CLIENT = llm_client
    return True


def repo_gateway_active():
    return _REPO_CLIENT is not None


def _streamlit_secrets():
    try:
        import streamlit as st
        return st.secrets  # type: ignore[attr-defined]
    except Exception:
        return {}


def resolve(overrides=None):
    """Return a config dict. The API key is never included in repr output."""
    overrides = overrides or {}
    sec = _streamlit_secrets()

    def pick(name, default=""):
        if overrides.get(name):
            return str(overrides[name]).strip()
        if os.environ.get(name):
            return os.environ[name].strip()
        try:
            v = sec.get(name)
            if v:
                return str(v).strip()
        except Exception:
            pass
        return default

    cfg = {
        "base_url": pick("AMAX_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
        "model": pick("AMAX_MODEL", DEFAULT_MODEL),
        "api_key": pick("AMAX_API_KEY", ""),
        "timeout": int(overrides.get("timeout") or DEFAULT_TIMEOUT),
    }
    if _REPO_CLIENT is not None:
        # Single source of truth: the host gateway reads the same environment
        # variables / Streamlit secrets, plus its own optional timeout setting.
        try:
            host = _REPO_CLIENT.config()
            cfg["base_url"] = host["base_url"]
            cfg["model"] = host["model"]
            cfg["api_key"] = host["api_key"]
        except Exception:
            pass
    return cfg


def configured(cfg):
    return bool(cfg.get("api_key") and cfg.get("base_url") and cfg.get("model"))


def masked(cfg):
    """Safe-to-display key hint."""
    k = cfg.get("api_key") or ""
    return (k[:4] + "…" + k[-4:]) if len(k) > 10 else ("set" if k else "not set")


def endpoint(cfg):
    base = (cfg.get("base_url") or DEFAULT_BASE_URL).rstrip("/")
    return base if base.endswith("/chat/completions") else base + "/chat/completions"


def chat(system, user, cfg, *, temperature=0.0, max_tokens=1200, log=None):
    """One OpenAI-compatible chat completion. Returns text; optionally appends
    an audit record (no key, no prompt content) to `log`."""
    if _REPO_CLIENT is not None:
        # Host mode: one gateway, one key source. This module only adds the
        # audit record; it does not build a provider request of its own.
        t0 = time.time()
        try:
            text = _REPO_CLIENT.chat(
                user, system=system,
                timeout=int(cfg.get("timeout") or DEFAULT_TIMEOUT))
            if log is not None:
                log.append({"model": cfg["model"], "ok": True,
                            "latency_ms": round((time.time() - t0) * 1000),
                            "prompt_tokens": None, "completion_tokens": None,
                            "total_tokens": None, "routed_model": cfg["model"],
                            "via": "core.llm_client"})
            return (text or "").strip()
        except Exception as exc:
            # Normalise any host error to RouterError so bind_engine() can turn
            # it into the engine's LLMError and fall back to an extractive reply.
            err = RouterError(str(exc))
            if log is not None:
                log.append({"model": cfg["model"], "ok": False,
                            "latency_ms": round((time.time() - t0) * 1000),
                            "error": str(err), "via": "core.llm_client"})
            raise err

    if not configured(cfg):
        raise RouterError("AMAX Router is not configured (missing API key).")
    payload = {
        "model": cfg["model"],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
    }
    req = urllib.request.Request(
        endpoint(cfg), data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + cfg["api_key"]},
        method="POST",
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=int(cfg.get("timeout") or DEFAULT_TIMEOUT)) as r:
            obj = json.loads(r.read().decode("utf-8"))
        text = ((obj.get("choices") or [{}])[0].get("message") or {}).get("content", "").strip()
        usage = obj.get("usage") or {}
        record = {"model": cfg["model"], "ok": True,
                  "latency_ms": round((time.time() - t0) * 1000),
                  "prompt_tokens": usage.get("prompt_tokens"),
                  "completion_tokens": usage.get("completion_tokens"),
                  "total_tokens": usage.get("total_tokens"),
                  "routed_model": (obj.get("model") or cfg["model"])}
        if log is not None:
            log.append(record)
        return text
    except urllib.error.HTTPError as e:
        body = e.read()[:300].decode("utf-8", "replace")
        err = RouterError(f"HTTP {e.code}: {body}")
        if log is not None:
            log.append({"model": cfg["model"], "ok": False,
                        "latency_ms": round((time.time() - t0) * 1000),
                        "error": str(err)})
        raise err
    except Exception as e:
        if log is not None:
            log.append({"model": cfg["model"], "ok": False,
                        "latency_ms": round((time.time() - t0) * 1000),
                        "error": str(e)})
        raise RouterError(str(e)) from e


def _strip_fences(s):
    s = (s or "").strip()
    s = re.sub(r"^```(?:json|JSON)?\s*", "", s)
    s = re.sub(r"\s*```$", "", s)
    return s.strip()


def chat_json(system, user, cfg, *, log=None, retries=1):
    """Chat with a strict JSON contract. Retries once with a correction hint."""
    last = ""
    for i in range(retries + 1):
        suffix = "" if i == 0 else (
            "\n\nYour previous reply was not valid JSON. Reply with the JSON object ONLY, "
            "no explanation and no Markdown fences.")
        text = chat(system, user + suffix, cfg, temperature=0.0, log=log)
        try:
            obj = json.loads(_strip_fences(text))
            if isinstance(obj, dict):
                return obj
            last = "top-level JSON is not an object"
        except Exception as e:
            last = str(e)
    raise RouterError("model did not return valid JSON: " + last)


def test_connection(cfg, log=None):
    """Tiny explicit call. Never invoked automatically."""
    try:
        text = chat("Reply with exactly: OK", "connectivity check", cfg,
                    max_tokens=16, log=log)
        return True, "connected · " + (text[:40] or "(empty reply)")
    except RouterError as e:
        return False, str(e)


def bind_engine(engine_module, cfg, enabled, log):
    """Runtime injection: force mvp_engine to use THIS gateway, without editing
    mvp_engine.py (so its own selftest stays untouched).

    Returns a callable with the exact signature of engine.llm_complete.
    """
    def _llm_complete(system, user, _cfg):
        if not enabled:
            raise engine_module.LLMError("model gateway is disabled")
        try:
            return chat(system, user, cfg, log=log)
        except RouterError as e:
            raise engine_module.LLMError(str(e)) from e

    engine_module.llm_complete = _llm_complete
    return _llm_complete
