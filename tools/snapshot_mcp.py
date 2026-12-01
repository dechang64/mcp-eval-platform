#!/usr/bin/env python3
"""Capture a real MCP server's tools/list introspection into a JSON snapshot.

This is the only step that connects to the server under test. The generator
itself (tools/generate_testset.py) never connects to anything.

Example
-------
  python tools/snapshot_mcp.py --name test-echo --command python \
      --args test_server.py --out test_cases/generated/test-echo.snapshot.json
  python tools/generate_testset.py \
      --snapshot test_cases/generated/test-echo.snapshot.json --merge

If the server cannot be reached, this script exits non-zero and writes nothing.
It never fabricates a snapshot. Requires the `mcp` package (requirements.txt).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


async def capture(cfg) -> dict:
    from core.mcp_client import McpClient

    client = McpClient(cfg)
    try:
        info = await client.connect()
        if not isinstance(info, dict) or info.get("error"):
            raise RuntimeError("connect failed: %s" %
                               (info.get("error") if isinstance(info, dict) else info))
        tools = await client.list_tools()
        if not tools:
            raise RuntimeError("server returned no tools; refusing to write an empty snapshot")
        resources = await client.list_resources()
        prompts = await client.list_prompts()

        def plain(x):
            if x is None:
                return []
            return [getattr(o, "model_dump", lambda: {"name": str(o)})()
                    if hasattr(o, "model_dump") else {"name": str(o)}
                    for o in x]

        return {
            "server_id": cfg.name,
            "protocol_version": info.get("protocol_version", ""),
            "server_info": {k: v for k, v in info.items() if k != "capabilities"},
            "capabilities": info.get("capabilities", {}),
            "tools": [
                {"name": t.name, "description": t.description or "",
                 "inputSchema": t.input_schema or {}}
                for t in tools
            ],
            "resources": plain(resources),
            "prompts": plain(prompts),
        }
    finally:
        await client.close()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help="logical server id for the generated set")
    ap.add_argument("--transport", choices=("stdio", "sse"), default="stdio")
    ap.add_argument("--command", default="", help="stdio command, e.g. python / npx")
    ap.add_argument("--args", nargs="*", default=[], help="stdio command arguments")
    ap.add_argument("--url", default="", help="SSE endpoint URL")
    ap.add_argument("--out", required=True, help="output snapshot JSON path")
    args = ap.parse_args(argv)

    from core.mcp_client import McpServerConfig
    cfg = McpServerConfig(name=args.name, transport=args.transport,
                          command=args.command, args=args.args, url=args.url)
    if cfg.transport == "stdio" and not cfg.command:
        ap.error("--command is required for stdio transport")
    if cfg.transport == "sse" and not cfg.url:
        ap.error("--url is required for sse transport")

    try:
        data = asyncio.run(capture(cfg))
    except Exception as e:
        print("SNAPSHOT FAILED:", e, file=sys.stderr)
        print("No file was written. Fix the connection and retry; do not "
              "hand-edit a snapshot to make generation succeed.", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        f.write("\n")
    print("snapshot written:", out)
    print("tools:", len(data["tools"]),
          "| resources:", len(data["resources"]),
          "| prompts:", len(data["prompts"]),
          "| protocol:", data["protocol_version"] or "not declared")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
