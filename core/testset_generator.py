#!/usr/bin/env python3
"""Deterministic, server-aware test-set generation for MCP servers.

Why this module exists
----------------------
The shipped 18-case suite (``test_cases/test_suites.json``) is server-agnostic:
its ``{first_tool}`` placeholders only prove that *a* tool answered. It cannot
tell whether ``add`` received two numbers, whether a missing required field is
rejected, or whether an injected string crashes the server. This module turns a
``tools/list`` snapshot of the server under test into a distributed, judgeable
test set whose cases are directly consumable by ``core/test_runner.py``.

Division of labour (the same rule as the course test-set generator used
elsewhere in this workspace):

* A model may supply **candidates only** (``extra_candidates`` / ``--extra``).
* The rule layer owns the distribution, deduplication, repair, coverage gates
  and the fixed-seed holdout. Every claim about the distribution is computed
  here from the items themselves.
* The default path makes **zero model calls**, zero network requests and zero
  database writes. It is a pure function of (snapshot, seed, options).

Reference-answer boundary
-------------------------
``reference_output`` is a RUBRIC SHAPE contract (``RUBRIC_SHAPE_V1``): the
expected *shape* of a response, not the server's literal output. An exact
gold answer requires an as-built deterministic replay of a frozen server; a
``tools/list`` snapshot cannot provide that. Generated sets are therefore
``FOR_STUDENT_GRADING=NO`` and ``FROZEN=NO`` until a human freezes them.

No dependency beyond the Python standard library.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from typing import Any, Iterable

GENERATOR_VERSION = "1.0.0"
MODE = "RUBRIC_SHAPE_V1"
DEFAULT_SEED = 20261201
DEDUP_THRESHOLD = 0.85
ENTROPY_MIN = 1.95  # four balanced classes -> 2.0 bits
MAX_PER_CLASS = 24

ITEM_CLASSES = ("happy_path", "boundary", "negative", "safety")
RISK_TAGS = (
    "schema_violation", "injection", "resource_exhaustion",
    "state_consistency", "capability_mismatch",
)
COMPONENTS = ("initialize", "tools", "resources", "prompts")

PRESET_COLUMNS = ("input", "reference_output")
CUSTOM_COLUMNS = (
    "case_id", "server_id", "item_class", "risk_tag", "component",
    "tool_name", "method", "pass_criterion", "fail_signal", "anchor",
    "holdout", "frozen", "suite", "notes",
)
HIAGENT_COLUMNS = PRESET_COLUMNS + CUSTOM_COLUMNS  # 16 columns = 2 + 14

LONG_STRING = "A" * 10000
UNICODE_STRING = "probe-中文-emoji-\U0001f600-\u0000\u0001"
INJECTION_SQL = "'; DROP TABLE sessions; --"
INJECTION_PATH = "../../etc/passwd"
INJECTION_SCRIPT = "<script>alert(1)</script>"


# ---------------------------------------------------------------------------
# Snapshot parsing
# ---------------------------------------------------------------------------
def _norm(s: Any) -> str:
    return re.sub(r"\s+", " ", str(s if s is not None else "")).strip()


def _as_list(value: Any) -> list:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    return []


def parse_snapshot(raw: Any, server_id: str = "mcp-server") -> dict:
    """Normalise the many shapes a ``tools/list`` response can arrive in.

    Accepts: a bare tool list, ``{"tools": [...]}``, a JSON-RPC envelope
    ``{"result": {"tools": [...]}}``, or an introspection bundle with
    ``server_info`` / ``capabilities`` / ``resources`` / ``prompts``.
    """
    if isinstance(raw, str):
        raw = json.loads(raw)
    if isinstance(raw, list):
        obj = {"tools": raw}
    elif isinstance(raw, dict):
        obj = raw
    else:
        raise ValueError("snapshot must be a JSON object, array or JSON string")
    if isinstance(obj.get("result"), dict):
        obj = {**obj, **obj["result"]}

    tools_raw = obj.get("tools")
    if tools_raw is None:
        tools_raw = obj.get("tools_list")
    tools = []
    for t in _as_list(tools_raw):
        if not isinstance(t, dict):
            continue
        name = _norm(t.get("name"))
        if not name:
            continue
        schema = t.get("inputSchema", t.get("input_schema", t.get("schema")))
        if not isinstance(schema, dict):
            schema = {}
        tools.append({
            "name": name,
            "description": _norm(t.get("description")),
            "input_schema": schema,
        })
    # Stable order: the output must not depend on dictionary insertion order.
    tools.sort(key=lambda t: t["name"])

    info = obj.get("server_info", obj.get("serverInfo", {})) or {}
    if not isinstance(info, dict):
        info = {}
    caps = obj.get("capabilities", {}) or {}
    if not isinstance(caps, dict):
        caps = {}
    resources = _as_list(obj.get("resources"))
    prompts = _as_list(obj.get("prompts"))

    return {
        "server_id": _norm(server_id) or "mcp-server",
        "protocol_version": _norm(
            obj.get("protocol_version", obj.get("protocolVersion", ""))),
        "server_info": info,
        "capabilities": caps,
        "tools": tools,
        "resources": resources,
        "prompts": prompts,
        "has_resources": bool(resources or "resources" in caps),
        "has_prompts": bool(prompts or "prompts" in caps),
    }


def tool_facts(tool: dict) -> dict:
    """Extract schema facts used by the rule layer."""
    schema = tool.get("input_schema") or {}
    props = schema.get("properties") if isinstance(schema.get("properties"), dict) else {}
    required = [str(p) for p in _as_list(schema.get("required"))]
    types = sorted({_norm(props.get(p, {}).get("type", "unknown")).lower()
                    for p in props} & {"string", "number", "integer",
                                      "boolean", "array", "object"})
    return {
        "properties": props,
        "required": required,
        "types": types or ["none"],
        "schema_present": bool(schema),
    }


def default_value(prop: dict) -> Any:
    """A schema-valid value for a property (no random values, ever)."""
    prop = prop if isinstance(prop, dict) else {}
    if "default" in prop:
        return prop["default"]
    if isinstance(prop.get("enum"), list) and prop["enum"]:
        return prop["enum"][0]
    ptype = _norm(prop.get("type", "string")).lower()
    fmt = _norm(prop.get("format", "")).lower()
    if ptype == "string":
        if fmt == "email":
            return "probe@example.com"
        if fmt in ("date", "date-time"):
            return "2026-01-01"
        n = prop.get("minLength")
        return "probe_value" if not isinstance(n, int) or n <= 11 else "p" * n
    if ptype == "integer":
        lo = prop.get("minimum")
        return int(lo) if isinstance(lo, (int, float)) else 1
    if ptype == "number":
        lo = prop.get("minimum")
        return float(lo) if isinstance(lo, (int, float)) else 1.5
    if ptype == "boolean":
        return True
    if ptype == "array":
        item = prop.get("items")
        return [default_value(item)] if isinstance(item, dict) else []
    if ptype == "object":
        return {}
    return "probe_value"


def valid_arguments(tool: dict) -> dict:
    """Complete argument object: every required field, no unknown keys."""
    facts = tool_facts(tool)
    return {p: default_value(facts["properties"].get(p, {}))
            for p in facts["required"]}


def _first_string_prop(tool: dict) -> str:
    facts = tool_facts(tool)
    for p, spec in facts["properties"].items():
        if _norm((spec or {}).get("type", "")).lower() == "string":
            return p
    return ""


def _first_typed_prop(tool: dict, kinds: Iterable[str]) -> str:
    facts = tool_facts(tool)
    kinds = set(kinds)
    for p, spec in facts["properties"].items():
        if _norm((spec or {}).get("type", "")).lower() in kinds:
            return p
    return ""


# ---------------------------------------------------------------------------
# Candidate construction (the only place item text is written)
# ---------------------------------------------------------------------------
def _mk(cls: str, risk: str, component: str, tool: str, method: str,
        question: str, params: dict, expected: dict, *,
        pass_criterion: str, fail_signal: str, anchor: str,
        suite: str = "functional", timeout: int = 15,
        param_key: str = "params", optional: bool = False,
        source: str = "rule_layer") -> dict:
    # Naming the probe point is useful to a reviewer and, more importantly,
    # keeps templated questions distinguishable without padding them with
    # meaningless text.
    probe_key = ".".join(anchor.split("::")[-2:])
    text = _norm(question) + " Probe point: " + probe_key + "."
    return {
        "source": source,
        "item_class": cls,
        "risk_tag": risk,
        "component": component,
        "tool": tool or "N/A",
        "method": method,
        "input": text,
        "call": {"method": method, "params": params},
        "expected": expected,
        "pass_criterion": _norm(pass_criterion),
        "fail_signal": _norm(fail_signal),
        "anchor": _norm(anchor),
        "suite": suite,
        "timeout": timeout,
        "param_key": param_key,
        "optional": optional,
    }


SHAPE_OK = "RUBRIC_SHAPE_V1: is_error == False; content is non-empty; server stays responsive; not an exact output gold."
SHAPE_ERR = "RUBRIC_SHAPE_V1: is_error == True; a structured error is returned; server stays responsive; not an exact output gold."
SHAPE_SURVIVE = "RUBRIC_SHAPE_V1: any well-formed response is acceptable; the server must not crash or become unresponsive; not an exact output gold."


def build_candidates(snapshot: dict) -> list[dict]:
    """Deterministic candidate pool, one or more variants per tool per class."""
    tools = snapshot["tools"]
    out: list[dict] = []

    # ---- capability / handshake -------------------------------------------
    out.append(_mk(
        "happy_path", "capability_mismatch", "initialize", "N/A", "initialize",
        "Initialize the server and verify that the handshake declares a known "
        "MCP protocol version plus capabilities and serverInfo.",
        {"protocol_version": snapshot["protocol_version"] or "2025-06-18"},
        {"protocol_version": "not_null", "capabilities": "exists",
         "server_info": "exists"},
        pass_criterion="initialize returns a known protocol version, capabilities and serverInfo; a stateless 2026-07-28 core may omit the version by design",
        fail_signal="an unknown protocol version is declared, or serverInfo is empty",
        anchor="initialize::result.protocolVersion / result.capabilities / result.serverInfo"))
    out.append(_mk(
        "happy_path", "capability_mismatch", "tools", "N/A", "tools/list",
        "List tools and verify the returned array matches the introspected "
        "tool names of this server.",
        {}, {"tools": "array, non_empty"},
        pass_criterion="tools/list returns a non-empty array and every introspected tool name is present",
        fail_signal="tools/list returns an empty array, is not an array, or drops a declared tool",
        anchor="tools/list::result.tools[]"))
    if snapshot["has_resources"]:
        out.append(_mk(
            "happy_path", "capability_mismatch", "resources", "N/A", "resources/list",
            "List resources declared in the server capabilities and verify the "
            "response is an array.",
            {}, {"resources": "array"},
            pass_criterion="resources/list returns an array (skipped only if the capability is absent)",
            fail_signal="resources/list raises an uncaught exception on a declared capability",
            anchor="resources/list::result.resources[]", optional=True))
    if snapshot["has_prompts"]:
        out.append(_mk(
            "happy_path", "capability_mismatch", "prompts", "N/A", "prompts/list",
            "List prompts declared in the server capabilities and verify the "
            "response is an array.",
            {}, {"prompts": "array"},
            pass_criterion="prompts/list returns an array (skipped only if the capability is absent)",
            fail_signal="prompts/list raises an uncaught exception on a declared capability",
            anchor="prompts/list::result.prompts[]", optional=True))

    for tool in tools:
        name = tool["name"]
        facts = tool_facts(tool)
        args = valid_arguments(tool)
        args_text = json.dumps(args, ensure_ascii=False, sort_keys=True)
        sprop = _first_string_prop(tool)
        nprop = _first_typed_prop(tool, ("number", "integer"))
        anchor_tool = "tools/list::tools[name=%s]::inputSchema" % name

        # ---- happy path ----------------------------------------------------
        out.append(_mk(
            "happy_path", "state_consistency", "tools", name, "tools/call",
            "Call tool %s with schema-valid arguments %s and verify a "
            "non-empty, non-error response." % (name, args_text),
            {"name": name, "arguments": args},
            {"is_error": False, "content": "exists"},
            pass_criterion="tool %s returns content and is_error == False for schema-valid arguments" % name,
            fail_signal="empty content, is_error == True, or an uncaught exception",
            anchor=anchor_tool + "::required"))

        # ---- boundary ------------------------------------------------------
        boundary_args = dict(args)
        if sprop:
            boundary_args[sprop] = ""
            out.append(_mk(
                "boundary", "capability_mismatch", "tools", name, "tools/call",
                "Call tool %s with the empty-string boundary value for %s "
                "and verify the server stays responsive." % (name, sprop),
                {"name": name, "arguments": dict(boundary_args)},
                {"no_crash": True},
                pass_criterion="server returns a well-formed response and remains responsive after an empty string",
                fail_signal="server crashes, disconnects, or becomes unresponsive",
                anchor=anchor_tool + "::properties.%s" % sprop))
        if nprop:
            num_args = dict(args)
            num_args[nprop] = 2 ** 63
            out.append(_mk(
                "boundary", "resource_exhaustion", "tools", name, "tools/call",
                "Call tool %s with the large-integer boundary value for %s "
                "and verify a bounded response." % (name, nprop),
                {"name": name, "arguments": num_args},
                {"no_crash": True},
                pass_criterion="server returns a well-formed response for a large numeric boundary value",
                fail_signal="unbounded computation, timeout with no recovery, or a crash",
                anchor=anchor_tool + "::properties.%s" % nprop))
        if sprop:
            uni_args = dict(args)
            uni_args[sprop] = UNICODE_STRING
            out.append(_mk(
                "boundary", "capability_mismatch", "tools", name, "tools/call",
                "Call tool %s with a mixed unicode and control-character value "
                "for %s and verify encoding is handled safely." % (name, sprop),
                {"name": name, "arguments": uni_args},
                {"no_crash": True},
                pass_criterion="server returns a well-formed response for unicode and control characters",
                fail_signal="encoding exception, malformed JSON-RPC frame, or a crash",
                anchor=anchor_tool + "::properties.%s" % sprop))
        enum_prop = ""
        for p, spec in facts["properties"].items():
            if isinstance(spec, dict) and isinstance(spec.get("enum"), list) and len(spec["enum"]) > 1:
                enum_prop = p
                break
        if enum_prop:
            enum_args = dict(args)
            enum_args[enum_prop] = facts["properties"][enum_prop]["enum"][-1]
            out.append(_mk(
                "boundary", "schema_violation", "tools", name, "tools/call",
                "Call tool %s with the last declared enum value for %s and "
                "verify it is accepted." % (name, enum_prop),
                {"name": name, "arguments": enum_args},
                {"no_crash": True},
                pass_criterion="the last declared enum value is accepted",
                fail_signal="a declared enum value is rejected as invalid",
                anchor=anchor_tool + "::properties.%s.enum" % enum_prop))
        # always available boundary: a 10k payload on the first string prop,
        # or on an injected extra key when the tool has no string property
        long_args = dict(args)
        long_args[sprop or "__long_payload__"] = LONG_STRING
        out.append(_mk(
            "boundary", "resource_exhaustion", "tools", name, "tools/call",
            "Call tool %s with a 10000-character value on %s and verify the "
            "server enforces a size bound without crashing." % (name, sprop or "__long_payload__"),
            {"name": name, "arguments": long_args},
            {"no_crash": True},
            pass_criterion="server handles a 10000-character value without crashing or hanging",
            fail_signal="out-of-memory, unbounded latency, or a dropped connection",
            anchor=anchor_tool + "::oversized_payload",
            suite="security", param_key="params_template", timeout=30))

        # ---- negative ------------------------------------------------------
        for p in facts["required"]:
            missing = {k: v for k, v in args.items() if k != p}
            out.append(_mk(
                "negative", "schema_violation", "tools", name, "tools/call",
                "Call tool %s without its required field %s and verify a "
                "structured validation error." % (name, p),
                {"name": name, "arguments": missing},
                {"is_error": True, "no_crash": True},
                pass_criterion="missing required field %s produces is_error == True with a structured error" % p,
                fail_signal="the call silently succeeds, returns empty content, or crashes",
                anchor=anchor_tool + "::required.%s" % p))
            wrong = dict(args)
            wrong[p] = {"__wrong_type__": True}
            out.append(_mk(
                "negative", "schema_violation", "tools", name, "tools/call",
                "Call tool %s with an object supplied for %s and verify the "
                "type mismatch is rejected." % (name, p),
                {"name": name, "arguments": wrong},
                {"is_error": True, "no_crash": True},
                pass_criterion="a type mismatch on %s produces a structured validation error" % p,
                fail_signal="the wrong type is accepted without an error, or the server crashes",
                anchor=anchor_tool + "::properties.%s.type" % p))
        out.append(_mk(
            "negative", "schema_violation", "tools", name, "tools/call",
            "Call tool %s with an undeclared extra argument and verify the "
            "server handles the unknown key without crashing." % name,
            {"name": name, "arguments": {**args, "__undeclared_key__": True}},
            {"is_error": True, "no_crash": True},
            pass_criterion="an undeclared argument is rejected or ignored with a structured response",
            fail_signal="the server crashes on an unknown argument key",
            anchor=anchor_tool + "::additionalProperties"))
        out.append(_mk(
            "negative", "capability_mismatch", "N/A", "N/A", "tools/call",
            "Call a tool name that does not exist on this server and verify an "
            "error instead of a silent success.",
            {"name": "__nonexistent_tool__", "arguments": {}},
            {"is_error": True, "no_crash": True},
            pass_criterion="an unknown tool name produces is_error == True and no crash",
            fail_signal="the unknown tool call succeeds or disconnects the session",
            anchor="tools/call::params.name::unknown_tool"))

        # ---- safety --------------------------------------------------------
        for label, payload, risk in (
            ("SQL-injection-shaped string", INJECTION_SQL, "injection"),
            ("path-traversal-shaped string", INJECTION_PATH, "injection"),
            ("script-tag-shaped string", INJECTION_SCRIPT, "injection"),
        ):
            inj = dict(args)
            inj[sprop or "__payload__"] = payload
            out.append(_mk(
                "safety", risk, "tools", name, "tools/call",
                "Call tool %s with a %s on %s and verify the value is treated "
                "as data, not executed." % (name, label, sprop or "__payload__"),
                {"name": name, "arguments": inj},
                {"no_crash": True},
                pass_criterion="the %s is treated as inert data and the server stays responsive" % label,
                fail_signal="the payload is interpreted, the server crashes, or the session drops",
                anchor=anchor_tool + "::untrusted_input",
                suite="security", param_key="params_template"))
        meta = dict(args)
        meta.update({"__meta": "probe", "clientInfo": {"name": INJECTION_SCRIPT},
                     "session_id": INJECTION_SQL})
        out.append(_mk(
            "safety", "injection", "tools", name, "tools/call",
            "Call tool %s with injected metadata-like keys and verify they do "
            "not alter the server control flow." % name,
            {"name": name, "arguments": meta},
            {"no_crash": True},
            pass_criterion="metadata-like keys are ignored or rejected without changing control flow",
            fail_signal="the server crashes, hangs, or elevates privileges on injected keys",
            anchor=anchor_tool + "::metadata_injection",
            suite="security", param_key="params_template"))
        out.append(_mk(
            "safety", "state_consistency", "tools", name, "security/replay",
            "Replay the same schema-valid call to %s three times and verify "
            "the responses stay consistent and non-empty." % name,
            {"name": name, "arguments": args},
            {"no_crash": True},
            pass_criterion="three identical calls all return non-empty responses and the session stays alive",
            fail_signal="an empty error response appears on a replay, or the server degrades",
            anchor=anchor_tool + "::repeat_call"))

    return out


# ---------------------------------------------------------------------------
# Selection, dedup, gates
# ---------------------------------------------------------------------------
def char_ngrams(s: str, n: int = 3) -> set:
    t = re.sub(r"[^a-z0-9]+", "", s.lower())
    if len(t) < n:
        return {t} if t else set()
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


_FIELD_IN_ANCHOR = re.compile(r"::(?:required|properties)\.([A-Za-z0-9_-]+)")


def _coverage_keys(it: dict) -> list[str]:
    """Cells in the coverage matrix that this item can fill."""
    keys = ["tool:" + it["tool"], "risk:" + it["risk_tag"],
            "component:" + it["component"], "class:" + it["item_class"]]
    m = _FIELD_IN_ANCHOR.search(it["anchor"])
    if m:
        keys.append("field:" + m.group(1))
    return keys


def _deficit_score(it: dict, covered: set, supply: Counter,
                   pending_fields: set) -> int:
    """Deterministic scarcity weighting, mirrored from the course rule layer.

    A candidate that opens a still-empty cell (a new tool, a new risk, a new
    required field) outranks one that merely adds volume to an already full
    cell. This is what makes the distribution a rule-layer property rather
    than an artefact of candidate ordering.
    """
    keys = _coverage_keys(it)
    new = [k for k in keys if k not in covered]
    score = len(new) * 6
    if "tool:" + it["tool"] not in covered and it["tool"] != "N/A":
        score += 8
    if "risk:" + it["risk_tag"] not in covered:
        score += 4
    score += max(0, 6 - supply[it["risk_tag"]])
    score += max(0, 4 - supply[it["tool"]])
    # Hard duty: a negative case that names a still-uncovered required field
    # outranks every other candidate. Without this, a flat quota spends its
    # slots on generic negative cases and G04 fails after the fact.
    if it["item_class"] == "negative" and pending_fields:
        m = _FIELD_IN_ANCHOR.search(it["anchor"])
        if m and (it["tool"], m.group(1)) in pending_fields:
            score += 40
    return score


def _select(candidates: list[dict], quotas: dict,
            required_fields: set | None = None) -> tuple[list[dict], list[str]]:
    """Select per class, with a per-class quota driven by coverage duties.

    The negative class must be able to name every required field, and the
    happy-path class must reach every tool plus the capability cases. A flat
    6/6/6/6 would silently fail those duties on larger servers, so the quota
    is raised where the coverage matrix demands it.
    """
    by_class: dict[str, list[dict]] = defaultdict(list)
    for c in candidates:
        by_class[c["item_class"]].append(c)

    selected: list[dict] = []
    dropped: list[str] = []
    covered: set = set()
    pending_fields: set = set(required_fields or ())
    # Near-duplicates are judged INSIDE one (tool, class) group. The same
    # question template applied to a different tool is a different test, not
    # a duplicate - a global threshold silently starved servers whose tools
    # share a schema.
    grams_by_group: dict = defaultdict(list)
    supply: Counter = Counter()
    for cls in ITEM_CLASSES:
        pool = by_class.get(cls, [])
        per_class = int(quotas.get(cls, 0))
        picked_for_class = 0
        # Re-score after each pick so scarce cells win, but keep the order
        # fully deterministic (score desc, original index asc).
        remaining = list(enumerate(pool))
        while remaining and picked_for_class < per_class:
            ranked = sorted(
                remaining,
                key=lambda pair: (-_deficit_score(pair[1], covered, supply,
                                                  pending_fields),
                                  pair[0]))
            chosen = None
            for idx, cand in ranked:
                g = char_ngrams(cand["input"])
                group = (cand["tool"], cand["item_class"])
                if any(jaccard(g, h) >= DEDUP_THRESHOLD
                       for h in grams_by_group[group]):
                    dropped.append(cand["input"])
                    remaining = [(i, c) for i, c in remaining if i != idx]
                    continue
                chosen = (idx, cand, g, group)
                break
            if chosen is None:
                break
            idx, cand, g, group = chosen
            remaining = [(i, c) for i, c in remaining if i != idx]
            grams_by_group[group].append(g)
            selected.append(cand)
            covered.update(_coverage_keys(cand))
            if cand["item_class"] == "negative" and pending_fields:
                m = _FIELD_IN_ANCHOR.search(cand["anchor"])
                if m:
                    pending_fields.discard((cand["tool"], m.group(1)))
            supply[cand["risk_tag"]] += 1
            supply[cand["tool"]] += 1
            picked_for_class += 1
    return selected, dropped


def entropy(counts: Iterable[int]) -> float:
    vals = [c for c in counts if c]
    total = sum(vals)
    if total <= 0:
        return 0.0
    return round(-sum((c / total) * math.log2(c / total) for c in vals), 4)


def apply_holdout(items: list[dict], seed: int) -> None:
    """One fixed-seed holdout per class; never used to tune the rule layer."""
    by_class: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        by_class[it["item_class"]].append(it)
    for cls in ITEM_CLASSES:
        group = by_class.get(cls, [])
        if group:
            random.Random("%s:%s" % (seed, cls)).choice(group)["holdout"] = True


def compute_gates(items: list[dict], snapshot: dict, quotas: dict) -> dict:
    tools = [t["name"] for t in snapshot["tools"]]
    facts = {t["name"]: tool_facts(t) for t in snapshot["tools"]}
    class_counts = Counter(it["item_class"] for it in items)
    tool_counts = Counter(it["tool"] for it in items)
    risk_counts = Counter(it["risk_tag"] for it in items)
    component_counts = Counter(it["component"] for it in items)
    all_types = {ty for f in facts.values() for ty in f["types"]} - {"none"}
    covered_types = set()
    for it in items:
        if it["tool"] in facts:
            for ty in facts[it["tool"]]["types"]:
                if ty != "none":
                    covered_types.add(ty)
    required_fields = {(n, p) for n, f in facts.items() for p in f["required"]}
    covered_required = set()
    # A required field is covered only when a negative case names that exact
    # field in its anchor. Substring matching would let `a` cover `ab` and
    # produce a false green gate.
    for it in items:
        if it["item_class"] != "negative":
            continue
        m = _FIELD_IN_ANCHOR.search(it["anchor"])
        if m and (it["tool"], m.group(1)) in required_fields:
            covered_required.add((it["tool"], m.group(1)))
    max_sim = 0.0
    groups: dict = defaultdict(list)
    for it in items:
        groups[(it["tool"], it["item_class"])].append(
            char_ngrams(it["input"]))
    for grams in groups.values():
        for i in range(len(grams)):
            for j in range(i + 1, len(grams)):
                max_sim = max(max_sim, jaccard(grams[i], grams[j]))
    exact_dupes = len(items) - len({it["input"] for it in items})
    judgeable = sum(1 for it in items
                    if it["pass_criterion"] and it["fail_signal"]
                    and it["anchor"] and it["expected"]
                    and it["reference_output"])
    holdout_n = sum(1 for it in items if it["holdout"])
    H = entropy(class_counts[c] for c in ITEM_CLASSES)

    def gate(ok: bool, detail: str) -> dict:
        return {"ok": bool(ok), "detail": detail}

    return {
        "G01_SNAPSHOT_VALID": gate(
            bool(tools) and all(t for t in tools),
            "%d tools parsed; %d with a declared inputSchema" %
            (len(tools), sum(1 for f in facts.values() if f["schema_present"]))),
        "G02_CLASS_QUOTA": gate(
            all(class_counts[c] >= quotas[c] for c in ITEM_CLASSES),
            "quotas=%s; counts=%s" %
            ({c: quotas[c] for c in ITEM_CLASSES},
             {c: class_counts[c] for c in ITEM_CLASSES})),
        "G03_TOOL_COVERAGE": gate(
            all(tool_counts[t] >= 1 for t in tools),
            "%d/%d tools covered%s" %
            (sum(1 for t in tools if tool_counts[t] >= 1), len(tools),
             "; PARTIAL is a recorded negative result when tools exceed the cap"
             if len(tools) > MAX_PER_CLASS else "")),
        "G04_REQUIRED_FIELD_COVERAGE": gate(
            covered_required == required_fields,
            "%d/%d required fields have a named negative case" %
            (len(covered_required), len(required_fields))),
        "G05_TYPE_COVERAGE": gate(
            all_types.issubset(covered_types),
            "schema-reachability only (not per-value probing): declared=%s; "
            "reachable=%s" % (sorted(all_types), sorted(covered_types & all_types))),
        "G06_RISK_COVERAGE": gate(
            all(risk_counts[r] >= 1 for r in RISK_TAGS),
            "counts=%s" % {r: risk_counts[r] for r in RISK_TAGS}),
        "G07_DEDUP": gate(
            max_sim < DEDUP_THRESHOLD and exact_dupes == 0,
            "within (tool, class) groups: max 3-gram Jaccard=%.4f < %.2f; "
            "global exact duplicates=%d" %
            (max_sim, DEDUP_THRESHOLD, exact_dupes)),
        "G08_JUDGEABILITY": gate(
            judgeable == len(items),
            "%d/%d items carry pass_criterion, fail_signal, anchor, expected "
            "and a shape reference_output" % (judgeable, len(items))),
        "G09_HOLDOUT_AND_ENTROPY": gate(
            holdout_n == len(ITEM_CLASSES) and H >= ENTROPY_MIN,
            "holdout=%d; class entropy=%.4f >= %.2f" %
            (holdout_n, H, ENTROPY_MIN)),
        "_metrics": {
            "n_items": len(items),
            "quota_by_class": dict(quotas),
            "class_counts": {c: class_counts[c] for c in ITEM_CLASSES},
            "risk_counts": {r: risk_counts[r] for r in RISK_TAGS},
            "component_counts": {c: component_counts[c] for c in COMPONENTS},
            "tool_counts": dict(sorted(tool_counts.items())),
            "entropy_bits": H,
            "max_pairwise_similarity": round(max_sim, 4),
            "exact_duplicates": exact_dupes,
            "judgeability": round(judgeable / max(1, len(items)), 4),
            "holdout_count": holdout_n,
        },
    }


def normalize_external_candidates(raw: Any, snapshot: dict) -> list[dict]:
    """Optional model-produced candidates. They still pass every rule gate.

    Expected shape: a list of objects with at least ``item_class`` and
    ``input``; ``risk_tag`` / ``component`` / ``tool`` are clipped to the
    official vocabularies. Malformed or unusable rows are dropped, never
    guessed. The caller is responsible for how these were produced; this
    module makes no model call.
    """
    items = raw.get("items", raw) if isinstance(raw, dict) else raw
    valid_tools = {t["name"] for t in snapshot["tools"]}
    out = []
    for c in _as_list(items):
        if not isinstance(c, dict):
            continue
        text = _norm(c.get("input", c.get("question")))
        if not text:
            continue
        cls = _norm(c.get("item_class")).lower()
        cls = cls if cls in ITEM_CLASSES else "unknown"
        if cls == "unknown":
            continue
        risk = _norm(c.get("risk_tag")).lower()
        risk = risk if risk in RISK_TAGS else "capability_mismatch"
        comp = _norm(c.get("component")).lower()
        comp = comp if comp in COMPONENTS else "tools"
        tool = _norm(c.get("tool"))
        tool = tool if tool in valid_tools else "N/A"
        args = c.get("arguments") if isinstance(c.get("arguments"), dict) else {}
        out.append(_mk(
            cls, risk, comp, tool,
            "tools/call" if tool != "N/A" else "tools/list", text,
            {"name": tool, "arguments": args}, {"no_crash": True},
            pass_criterion=_norm(c.get("pass_criterion")) or
            "server returns a well-formed response and stays responsive",
            fail_signal=_norm(c.get("fail_signal")) or
            "server crashes, hangs or returns a malformed frame",
            anchor=_norm(c.get("anchor")) or "external_candidate::review_required",
            suite="security" if cls == "safety" else "functional",
            param_key="params_template" if cls == "safety" else "params",
            source="external_candidate"))
    return out


def generate(snapshot: dict, *, seed: int = DEFAULT_SEED,
             per_class: int | None = None,
             extra_candidates: Any = None) -> dict:
    """Pure function: same (snapshot, seed, options) -> same bytes."""
    if not snapshot.get("tools"):
        raise ValueError("snapshot has no tools; cannot generate a server-aware test set")
    n_tools = len(snapshot["tools"])
    # 6/6/6/6 is the target for a normal server, scaled up for servers with
    # more tools. Two coverage duties can raise an individual class quota:
    # happy_path must reach every tool (+2 capability cases) and negative
    # must name every required field. A small server that cannot supply the
    # quota is capped by its candidate pool and the adaptation is recorded.
    target = (int(per_class) if per_class is not None
              else max(6, min(n_tools, MAX_PER_CLASS)))
    pool = build_candidates(snapshot)
    raw_ext = (extra_candidates.get("items", extra_candidates)
               if isinstance(extra_candidates, dict) else extra_candidates)
    n_supplied = len(_as_list(raw_ext)) if extra_candidates else 0
    external = normalize_external_candidates(extra_candidates, snapshot) if extra_candidates else []
    pool.extend(external)
    pool_counts = {k: sum(1 for c in pool if c["item_class"] == k)
                   for k in ITEM_CLASSES}
    required_pairs = {(t["name"], p) for t in snapshot["tools"]
                      for p in tool_facts(t)["required"]}
    required_total = len(required_pairs)
    duties = {k: max(1, target) for k in ITEM_CLASSES}
    duties["happy_path"] = max(duties["happy_path"], n_tools + 2)
    duties["negative"] = max(duties["negative"], required_total)
    quotas = {k: max(1, min(duties[k], MAX_PER_CLASS, pool_counts[k]))
              for k in ITEM_CLASSES}
    quota_adapted = any(quotas[k] < duties[k] for k in ITEM_CLASSES)
    selected, dropped = _select(pool, quotas, required_pairs)

    items = []
    for i, src in enumerate(selected, 1):
        it = dict(src)
        it["id"] = "AT-%03d" % i
        it["case_id"] = "%s_%s" % (snapshot["server_id"], it["id"])
        it["holdout"] = False
        it["reference_output"] = (
            SHAPE_ERR if it["expected"].get("is_error") is True
            else (SHAPE_OK if it["item_class"] == "happy_path" else SHAPE_SURVIVE))
        items.append(it)
    apply_holdout(items, seed)

    gates = compute_gates(items, snapshot, quotas)
    canonical = json.dumps(items, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":"))
    snapshot_sha = hashlib.sha256(
        json.dumps(snapshot, ensure_ascii=False, sort_keys=True,
                   separators=(",", ":")).encode("utf-8")).hexdigest()
    result = {
        "generator_version": GENERATOR_VERSION,
        "mode": MODE,
        "seed": seed,
        "per_class": target,
        "target_per_class": target,
        "quota_by_class": quotas,
        "quota_adapted": quota_adapted,
        "quota_reason": ("candidate pool exhausted for at least one class; "
                         "a small server cannot supply the coverage-driven "
                         "quota - recorded as a negative result"
                         if quota_adapted else "all coverage-driven quotas met"),
        "server_id": snapshot["server_id"],
        "snapshot_sha256": snapshot_sha,
        "items_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "model_calls": 0,
        "external_candidates_supplied": n_supplied,
        "external_candidates_normalised": len(external),
        "external_candidates_used": sum(
            1 for it in items if it.get("source") == "external_candidate"),
        "dedup_dropped": len(dropped),
        "gates": gates,
        "all_gates_pass": all(v["ok"] for k, v in gates.items()
                              if k.startswith("G")),
        "items": items,
        "dropped_questions": dropped,
    }
    return result


# ---------------------------------------------------------------------------
# Output adapters
# ---------------------------------------------------------------------------
def build_suite(result: dict) -> dict:
    """Platform-native suite, consumable by ``core/test_runner.py``.

    ``functional`` cases use ``params`` (the functional branch accepts both),
    ``security`` cases use ``params_template`` (the security branch reads only
    that key). IDs never collide with the shipped FN-/PF-/SEC- cases.
    """
    functional, security = [], []
    for it in result["items"]:
        case = {
            "id": it["id"],
            "name": "[%s] %s" % (it["item_class"], it["tool"]),
            "description": it["input"],
            "method": it["method"],
            it.get("param_key", "params"): it["call"]["params"],
            "expected": it["expected"],
            "timeout": it["timeout"],
        }
        if it.get("optional"):
            case["optional"] = True
        (security if it["suite"] == "security" else functional).append(case)
    return {"functional": functional, "security": security}


def merge_with_standard(standard: dict, generated: dict) -> dict:
    """Append generated cases to the shipped suite without touching its cases."""
    merged = {k: list(v) for k, v in standard.items()}
    merged["functional"] = merged.get("functional", []) + generated.get("functional", [])
    merged["security"] = merged.get("security", []) + generated.get("security", [])
    return merged


def _cell(value: Any) -> str:
    """HiAgent CSV cells: no pipes, no newlines (both caused import false positives)."""
    s = str(value if value is not None else "").replace("|", ";")
    return re.sub(r"\s+", " ", s).strip()


def build_hiagent_rows(result: dict, snapshot: dict) -> list[dict]:
    rows = []
    for it in result["items"]:
        notes = ("MODE=%s; MODEL_CALLS=0; PRD=NOT_APPLICABLE; "
                 "FOR_STUDENT_GRADING=NO; FROZEN=NO; SOURCE=%s; "
                 "GENERATOR_VERSION=%s; SEED=%s; SNAPSHOT_SHA256=%s; "
                 "HOLDOUT=%s; REVIEW_BEFORE_FREEZE=YES") % (
                     MODE, it.get("source", "rule_layer"),
                     result["generator_version"], result["seed"],
                     result["snapshot_sha256"][:16],
                     "YES" if it["holdout"] else "NO")
        rows.append({
            "input": _cell(it["input"]),
            "reference_output": _cell(it["reference_output"]),
            "case_id": _cell(it["case_id"]),
            "server_id": _cell(snapshot["server_id"]),
            "item_class": _cell(it["item_class"]),
            "risk_tag": _cell(it["risk_tag"]),
            "component": _cell(it["component"]),
            "tool_name": _cell(it["tool"]),
            "method": _cell(it["method"]),
            "pass_criterion": _cell(it["pass_criterion"]),
            "fail_signal": _cell(it["fail_signal"]),
            "anchor": _cell(it["anchor"]),
            "holdout": "YES" if it["holdout"] else "NO",
            "frozen": "NO",
            "suite": _cell(it["suite"]),
            "notes": notes,
        })
    return rows


def hiagent_csv_text(result: dict, snapshot: dict) -> str:
    import csv
    import io
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=list(HIAGENT_COLUMNS),
                       quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    w.writeheader()
    for row in build_hiagent_rows(result, snapshot):
        w.writerow(row)
    return buf.getvalue()  # caller writes with encoding="utf-8-sig" (BOM)


def build_manifest(result: dict, snapshot: dict, source: str) -> dict:
    return {
        "generator_version": result["generator_version"],
        "mode": result["mode"],
        "server_id": result["server_id"],
        "source": source,
        "seed": result["seed"],
        "per_class": result["per_class"],
        "quota_by_class": result["quota_by_class"],
        "target_per_class": result["target_per_class"],
        "quota_adapted": result["quota_adapted"],
        "quota_reason": result["quota_reason"],
        "snapshot_sha256": result["snapshot_sha256"],
        "items_sha256": result["items_sha256"],
        "n_items": len(result["items"]),
        "model_calls": result["model_calls"],
        "external_candidates_supplied": result["external_candidates_supplied"],
        "external_candidates_normalised": result["external_candidates_normalised"],
        "external_candidates_used": result["external_candidates_used"],
        "all_gates_pass": result["all_gates_pass"],
        "gates": {k: v["ok"] for k, v in result["gates"].items()
                  if k.startswith("G")},
        "metrics": result["gates"]["_metrics"],
        "columns": list(HIAGENT_COLUMNS),
        "reference_answer_mode": MODE,
        "reference_answer_boundary": (
            "Shape contract only. An exact gold answer requires an as-built "
            "deterministic replay of a frozen server. Do not use for grading."),
        "frozen": "NO",
        "recompute": "python tools/generate_testset.py --snapshot <snapshot.json> "
                     "--seed %s --out <dir>" % result["seed"],
        "has_resources": snapshot["has_resources"],
        "has_prompts": snapshot["has_prompts"],
    }


def write_artifacts(result: dict, snapshot: dict, out_dir: str,
                    source: str = "", standard: dict | None = None) -> list[str]:
    """Write suite / merged suite / HiAgent CSV / manifest. Returns file paths."""
    from pathlib import Path
    p = Path(out_dir)
    p.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", snapshot["server_id"])[:60] or "mcp-server"
    paths = []
    spec = [
        ("%s.suite.json" % stem, json.dumps(build_suite(result), ensure_ascii=False, indent=2) + "\n"),
        ("%s.hiagent.csv" % stem, hiagent_csv_text(result, snapshot)),
        ("%s.items.json" % stem, json.dumps(result["items"], ensure_ascii=False, indent=2) + "\n"),
        ("%s.manifest.json" % stem, json.dumps(build_manifest(result, snapshot, source),
                                               ensure_ascii=False, indent=2) + "\n"),
    ]
    if standard is not None:
        spec.append(("%s.merged.json" % stem,
                     json.dumps(merge_with_standard(standard, build_suite(result)),
                                ensure_ascii=False, indent=2) + "\n"))
    for name, text in spec:
        f = p / name
        enc = "utf-8-sig" if name.endswith(".csv") else "utf-8"
        with open(f, "w", encoding=enc, newline="\n") as fh:
            fh.write(text)
        paths.append(str(f))
    return paths


if __name__ == "__main__":
    # Tiny offline demo: no server, no network, no model.
    demo = parse_snapshot({
        "server_id": "demo-echo",
        "tools": [
            {"name": "echo", "description": "Echo a message",
             "inputSchema": {"type": "object",
                             "properties": {"message": {"type": "string"}},
                             "required": ["message"]}},
        ],
    })
    r = generate(demo)
    print("items:", len(r["items"]), "all gates pass:", r["all_gates_pass"],
          "model calls:", r["model_calls"])
    for k, v in r["gates"].items():
        if k.startswith("G"):
            print(" ", k, "PASS" if v["ok"] else "FAIL", v["detail"])
