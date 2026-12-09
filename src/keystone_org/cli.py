"""CLI entrypoint for keystone-org (`keystone`, `bridges`, `delegate`, `axioms`, `mcp`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .engine import KeystoneOrgEngine
from .mcp_server import serve_stdio


def _load_json(path: str) -> dict[str, Any]:
    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError("Input JSON must be an object")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    """Construct CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="keystone-org",
        description="Ecological keystone, weak-tie, entropy delegation, and axiom analyzer.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_key = sub.add_parser("keystone", help="Run Paine trophic-cascade keystone scan")
    p_key.add_argument("input", help="JSON file path or '-' for stdin")
    p_key.add_argument("--collapse-threshold", type=float, default=0.5)
    p_key.add_argument("--keystone-threshold", type=float, default=0.2)
    p_key.add_argument("--no-rust", action="store_true")

    p_br = sub.add_parser("bridges", help="Find weak-tie bridges, structural holes & gravity")
    p_br.add_argument("input", help="JSON file path or '-' for stdin")
    p_br.add_argument("--weak-tie-cutoff", type=float, default=0.4)
    p_br.add_argument("--cross-team-distance", type=float, default=2.0)

    p_del = sub.add_parser("delegate", help="Route tasks via Shannon/KL entropy & opportunity cost")
    p_del.add_argument("input", help="JSON file path or '-' for stdin")

    p_ax = sub.add_parser("axioms", help="Run axiomatic consistency solver on full org spec")
    p_ax.add_argument("input", help="JSON file path or '-' for stdin")

    sub.add_parser("mcp", help="Start Stdio JSON-RPC 2.0 MCP server")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI main function."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "mcp":
        return serve_stdio()

    data = _load_json(args.input)
    engine = KeystoneOrgEngine(prefer_rust=not getattr(args, "no_rust", False))

    if args.command == "keystone":
        out = engine.trophic_scan(
            nodes=list(data.get("nodes", [])),
            edges=list(data.get("edges", [])),
            collapse_threshold=args.collapse_threshold,
            keystone_threshold=args.keystone_threshold,
        )
    elif args.command == "bridges":
        out = engine.weak_ties(
            nodes=list(data.get("nodes", [])),
            interactions=list(data.get("interactions", [])),
            weak_tie_cutoff=args.weak_tie_cutoff,
            cross_team_distance=args.cross_team_distance,
        )
    elif args.command == "delegate":
        out = {
            "delegation": engine.delegate_tasks(
                tasks=list(data.get("tasks", [])),
                agents=list(data.get("agents", [])),
            ),
            "opportunity": engine.allocate_tasks(
                tasks=[str(t) for t in data.get("opportunity_tasks", [])],
                costs=dict(data.get("costs", {})),
            )
            if data.get("opportunity_tasks") and data.get("costs")
            else None,
        }
    elif args.command == "axioms":
        out = engine.full_report(data)
    else:
        parser.error(f"Unknown command: {args.command}")

    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
