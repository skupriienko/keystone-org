"""Stdio JSON-RPC 2.0 MCP server for keystone-org (`MAX_MCP_CHARS = 8000`)."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import KeystoneOrgEngine

MAX_MCP_CHARS = 8000
PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "keystone_trophic_scan",
        "description": "Simulate Paine ecological keystone trophic cascades on a dependency graph.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "nodes": {"type": "array", "items": {"type": "object"}},
                "edges": {"type": "array", "items": {"type": "object"}},
                "collapse_threshold": {"type": "number", "default": 0.5},
                "keystone_threshold": {"type": "number", "default": 0.2},
            },
            "required": ["nodes", "edges"],
        },
    },
    {
        "name": "keystone_weak_ties",
        "description": (
            "Find Granovetter weak-tie bridges, Burt structural holes, and gravity deficits."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "nodes": {"type": "array", "items": {"type": "object"}},
                "interactions": {"type": "array", "items": {"type": "object"}},
                "weak_tie_cutoff": {"type": "number", "default": 0.4},
                "cross_team_distance": {"type": "number", "default": 2.0},
            },
            "required": ["nodes", "interactions"],
        },
    },
    {
        "name": "keystone_delegate_tasks",
        "description": "Route tasks to agents using Shannon/KL information-gain entropy.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tasks": {"type": "array", "items": {"type": "object"}},
                "agents": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["tasks", "agents"],
        },
    },
    {
        "name": "keystone_opportunity_cost",
        "description": "Allocate tasks minimizing Ricardo comparative-advantage opportunity cost.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tasks": {"type": "array", "items": {"type": "string"}},
                "costs": {"type": "object"},
                "max_tasks_per_agent": {"type": "integer"},
            },
            "required": ["tasks", "costs"],
        },
    },
    {
        "name": "keystone_check_axioms",
        "description": "Check organizational topology and allocations against structural axioms.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "trophic_impacts": {"type": "array", "items": {"type": "object"}},
                "bridge_report": {"type": "object"},
                "opportunity_report": {"type": "object"},
                "delegation_report": {"type": "object"},
            },
            "required": ["trophic_impacts", "bridge_report"],
        },
    },
    {
        "name": "keystone_report",
        "description": "Run full end-to-end keystone-org analysis from a unified specification.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "spec": {"type": "object"},
            },
            "required": ["spec"],
        },
    },
]


def _truncate_text(text: str, limit: int = MAX_MCP_CHARS) -> str:
    if len(text) <= limit:
        return text
    suffix = "...[truncated]"
    return text[: max(0, limit - len(suffix))] + suffix


def dispatch_tool(
    name: str,
    arguments: dict[str, Any],
    engine: KeystoneOrgEngine | None = None,
) -> dict[str, Any]:
    """Execute one named MCP tool and return structured JSON result."""
    eng = engine or KeystoneOrgEngine()
    if name == "keystone_trophic_scan":
        return eng.trophic_scan(
            nodes=list(arguments.get("nodes", [])),
            edges=list(arguments.get("edges", [])),
            collapse_threshold=float(arguments.get("collapse_threshold", 0.5)),
            keystone_threshold=float(arguments.get("keystone_threshold", 0.2)),
        )
    if name == "keystone_weak_ties":
        return eng.weak_ties(
            nodes=list(arguments.get("nodes", [])),
            interactions=list(arguments.get("interactions", [])),
            weak_tie_cutoff=float(arguments.get("weak_tie_cutoff", 0.4)),
            cross_team_distance=float(arguments.get("cross_team_distance", 2.0)),
        )
    if name == "keystone_delegate_tasks":
        return eng.delegate_tasks(
            tasks=list(arguments.get("tasks", [])),
            agents=list(arguments.get("agents", [])),
        )
    if name == "keystone_opportunity_cost":
        max_t = arguments.get("max_tasks_per_agent")
        return eng.allocate_tasks(
            tasks=[str(t) for t in arguments.get("tasks", [])],
            costs=dict(arguments.get("costs", {})),
            max_tasks_per_agent=int(max_t) if max_t is not None else None,
        )
    if name == "keystone_check_axioms":
        return eng.check_axioms(
            trophic_impacts=list(arguments.get("trophic_impacts", [])),
            bridge_report=dict(arguments.get("bridge_report", {})),
            opportunity_report=arguments.get("opportunity_report"),
            delegation_report=arguments.get("delegation_report"),
        )
    if name == "keystone_report":
        spec = arguments.get("spec", arguments)
        return eng.full_report(dict(spec))
    raise ValueError(f"Unknown tool: {name}")


def handle_jsonrpc_message(
    request: dict[str, Any],
    engine: KeystoneOrgEngine | None = None,
) -> dict[str, Any] | None:
    """Process one JSON-RPC 2.0 request dictionary."""
    req_id = request.get("id")
    method = request.get("method", "")
    params = request.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "keystone-org-mcp", "version": "1.0.0"},
            },
        }

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": TOOLS},
        }

    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        arguments = params.get("arguments") or {}
        try:
            payload = dispatch_tool(tool_name, dict(arguments), engine=engine)
            text = _truncate_text(json.dumps(payload, indent=2, ensure_ascii=False))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": text}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": _truncate_text(str(exc))}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
) -> int:
    """Run blocking Stdio JSON-RPC 2.0 MCP loop."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    engine = KeystoneOrgEngine()

    for line in in_stream:
        stripped = line.strip()
        if not stripped:
            continue
        try:
            req = json.loads(stripped)
        except json.JSONDecodeError as exc:
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            out_stream.write(json.dumps(err_resp) + "\n")
            out_stream.flush()
            continue

        if not isinstance(req, dict):
            continue
        resp = handle_jsonrpc_message(req, engine=engine)
        if resp is not None:
            out_stream.write(json.dumps(resp, ensure_ascii=False) + "\n")
            out_stream.flush()
    return 0


def main() -> int:
    """Entrypoint for `keystone-org-mcp`."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
