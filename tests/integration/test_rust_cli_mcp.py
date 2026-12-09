"""Integration tests for Rust worker parity, CLI, and 6-tool MCP server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from keystone_org import KeystoneOrgEngine
from keystone_org.cli import main as cli_main
from keystone_org.mcp_server import MAX_MCP_CHARS, TOOLS, handle_jsonrpc_message, serve_stdio
from keystone_org.rust_core import find_worker_binary, simulate_trophic_cascade


def test_rust_worker_and_python_parity() -> None:
    assert find_worker_binary() is not None
    nodes = [
        {"id": "db", "footprint": 1.0},
        {"id": "auth", "footprint": 1.5},
        {"id": "api", "footprint": 2.0},
        {"id": "web", "footprint": 3.0},
    ]
    edges = [
        {"source": "auth", "target": "db", "weight": 1.0},
        {"source": "api", "target": "auth", "weight": 1.0},
        {"source": "web", "target": "api", "weight": 1.0},
    ]
    rust_res, rust_backend = simulate_trophic_cascade(nodes, edges, prefer_rust=True)
    py_res, py_backend = simulate_trophic_cascade(nodes, edges, prefer_rust=False)
    assert rust_backend == "rust"
    assert py_backend == "python"
    assert len(rust_res) == len(py_res)
    for r_item, p_item in zip(rust_res, py_res, strict=True):
        assert r_item["node_id"] == p_item["node_id"]
        assert r_item["total_collapsed"] == p_item["total_collapsed"]
        assert r_item["collapsed_nodes"] == p_item["collapsed_nodes"]
        assert r_item["is_keystone"] == p_item["is_keystone"]
        assert abs(r_item["keystone_index"] - p_item["keystone_index"]) < 1e-9


def test_cli_subcommands(tmp_path: Path, capsys: object) -> None:
    spec = {
        "nodes": [
            {"id": "core", "footprint": 1.0, "team": "infra", "mass": 2.0},
            {"id": "svc", "footprint": 2.0, "team": "app", "mass": 2.0},
        ],
        "edges": [{"source": "svc", "target": "core", "weight": 1.0}],
        "interactions": [{"u": "core", "v": "svc", "strength": 0.4}],
        "tasks": [{"id": "t1", "prior_uncertainty": [0.5, 0.5]}],
        "agents": [{"id": "core", "capability_profile": [0.9, 0.1]}],
        "opportunity_tasks": ["t1"],
        "costs": {"core": {"t1": 1.0}, "svc": {"t1": 2.0}},
    }
    in_file = tmp_path / "org.json"
    in_file.write_text(json.dumps(spec), encoding="utf-8")

    for cmd in ("keystone", "bridges", "delegate", "axioms"):
        rc = cli_main([cmd, str(in_file)])
        assert rc == 0


def test_mcp_server_all_six_tools() -> None:
    init_resp = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "keystone-org-mcp"

    list_resp = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert list_resp is not None
    tool_names = [t["name"] for t in list_resp["result"]["tools"]]
    assert len(TOOLS) == 6
    assert tool_names == [
        "keystone_trophic_scan",
        "keystone_weak_ties",
        "keystone_delegate_tasks",
        "keystone_opportunity_cost",
        "keystone_check_axioms",
        "keystone_report",
    ]

    sample_nodes = [
        {"id": "a", "footprint": 1.0, "team": "t1"},
        {"id": "b", "footprint": 2.0, "team": "t2"},
    ]
    calls = [
        (
            "keystone_trophic_scan",
            {"nodes": sample_nodes, "edges": [{"source": "b", "target": "a", "weight": 1.0}]},
        ),
        (
            "keystone_weak_ties",
            {"nodes": sample_nodes, "interactions": [{"u": "a", "v": "b", "strength": 0.3}]},
        ),
        (
            "keystone_delegate_tasks",
            {
                "tasks": [{"id": "t1", "prior_uncertainty": [0.5, 0.5]}],
                "agents": [{"id": "a", "capability_profile": [0.9, 0.1]}],
            },
        ),
        (
            "keystone_opportunity_cost",
            {"tasks": ["t1"], "costs": {"a": {"t1": 1.0}, "b": {"t1": 3.0}}},
        ),
        (
            "keystone_check_axioms",
            {
                "trophic_impacts": [{"node_id": "a", "keystone_index": 0.2}],
                "bridge_report": {
                    "actors": sample_nodes,
                    "summary": {"actor_count": 2, "bridge_count": 1},
                },
            },
        ),
        ("keystone_report", {"spec": {"nodes": sample_nodes, "edges": [], "interactions": []}}),
    ]
    for idx, (name, args) in enumerate(calls, start=10):
        resp = handle_jsonrpc_message(
            {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": name, "arguments": args},
            }
        )
        assert resp is not None
        assert resp["result"]["isError"] is False
        text = resp["result"]["content"][0]["text"]
        assert len(text) <= MAX_MCP_CHARS

    # Also exercise serve_stdio loop
    req_lines = json.dumps({"jsonrpc": "2.0", "id": 99, "method": "tools/list"}) + "\n"
    out_buf = io.StringIO()
    assert serve_stdio(stdin=io.StringIO(req_lines), stdout=out_buf) == 0
    assert "keystone_trophic_scan" in out_buf.getvalue()
    assert KeystoneOrgEngine().trophic_scan(sample_nodes, [])["node_count"] == 2
