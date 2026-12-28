# Architecture: keystone-org

This document specifies the internal architecture, Paine trophic-cascade keystone simulator, Granovetter weak-tie / Burt structural-hole brokerage analyzer, entropy-based task delegation router, Ricardo opportunity-cost allocator, axiomatic policy checker, dual-plane Python/Rust core, MCP server (`keystone-org-mcp`), and AIAG-VDA FMEA for `keystone-org` (`v1.0.1`).

---

## 1. Architectural Overview

`keystone-org` is a **zero-runtime-dependency Python (`>=3.11`) and Pure Safe Rust organizational and dependency-graph fragility analyzer** (`dependencies = []` in `pyproject.toml`). It detects low-footprint single points of failure whose removal triggers cascading collapse, surfaces fragile cross-team bridges, routes tasks via Ricardo comparative advantage and Shannon/KL information gain, and checks org policies deterministically.

---

## 2. End-to-End Fragility & Delegation Pipeline

```text
  +----------------------------+     +----------------------------+
  | Org / Service Topology     | --> | cli.py (keystone-org) /    |
  | (nodes, footprints, edges) |     | mcp_server.py (6 tools)    |
  +----------------------------+     +----------------------------+
                                                  |
          +-------------------+-------------------+-------------------+
          v                   v                   v                   v
  +---------------+   +---------------+   +---------------+   +---------------+
  | engine.py     |   | bridges.py    |   | delegate.py + |   | axioms.py     |
  | Trophic-      |   | Weak-tie &    |   | opportunity.py|   | Policy &      |
  | cascade       |   | structural-   |   | Entropy &     |   | consistency   |
  | keystone scan |   | hole brokerage|   | Ricardo alloc |   | CI gates      |
  +-------+-------+   +-------+-------+   +-------+-------+   +-------+-------+
          |                   |                   |                   |
          +-------------------+-------------------+-------------------+
                                                  |
                          +-----------------------+-----------------------+
                          v                                               v
          +-------------------------------+               +-------------------------------+
          | Safe Rust Worker (rust/)      |               | rust_core/ (Pure-Python)      |
          | #![forbid(unsafe_code)]       |               | Exact Fallback Parity         |
          +-------------------------------+               +-------------------------------+
```

---

## 3. Core Module Responsibilities (`src/keystone_org/`)

| Module | Key Symbols / Responsibility |
| :--- | :--- |
| `src/keystone_org/engine.py` | `KeystoneOrgEngine`, `trophic_scan()` — Paine trophic-cascade simulator quantifying downstream collapse ratio relative to node footprint. |
| `src/keystone_org/bridges.py` | Granovetter weak-tie detection, Burt structural-hole constraint, and organizational gravity deficit scoring. |
| `src/keystone_org/delegate.py` | Shannon/KL information-gain task delegation router preventing senior generalist bottlenecks. |
| `src/keystone_org/opportunity.py` | Ricardo comparative-advantage opportunity-cost allocation across team capacity. |
| `src/keystone_org/axioms.py` | Deterministic axiomatic consistency checker turning staffing/architectural rules into CI/MCP gates. |
| `src/keystone_org/models.py` | Typed domain models for nodes, edges, scans, bridges, and delegation plans. |
| `src/keystone_org/cli.py` | `keystone-org` CLI entrypoint (`keystone`, `bridges`, `delegate`, `axioms`, `mcp`). |
| `src/keystone_org/mcp_server.py` | `keystone-org-mcp` Stdio JSON-RPC 2.0 server (`MAX_MCP_CHARS=8000`) exposing 6 tools. |
| `src/keystone_org/rust_core/` | Bridge to the Pure Safe Rust (`#![forbid(unsafe_code)]`) trophic-cascade worker with exact Python fallback. |

---

## 4. Analytical & Safety Invariants

1. **Impact-to-Footprint Ratio:** Keystone nodes are ranked by downstream cascade collapse relative to footprint rather than raw headcount or line count.
2. **Bounded MCP Output (`MAX_MCP_CHARS=8000`):** Prevents harness truncation during agent orchestration calls.
3. **100% Local Zero-Egress:** Sensitive org charts and service topologies remain strictly in-memory on local hardware.
4. **Dual-Plane Parity:** Safe Rust worker and pure-Python fallback produce identical keystone rankings on shared fixtures.

---

## 5. AIAG-VDA Failure Mode & Effects Analysis (FMEA)

| Failure Mode | Potential Effect | Root Cause | Severity | Mitigation | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hidden keystone SPOF | Cascading org/service collapse | Headcount-only metrics | Critical | `trophic_scan()` in `engine.py` | Cascade unit tests |
| Siloed team bridge loss | Cross-team isolation | Unmonitored weak ties | High | `bridges.py` Burt/Granovetter | Bridge fixture tests |
| Senior bottlenecking | Stalled team throughput | Naive greedy routing | High | `delegate.py` + `opportunity.py` | Allocation tests |
| Policy inconsistency | Conflicting staffing rules | Manual org charts | Medium | `axioms.py` deterministic check | Axiom unit tests |
| Rust/Python parity drift | Divergent keystone list | Single-plane edit | High | Shared golden fixtures | CI parity gate |
| Missing Rust worker | Higher latency | Release crate unbuilt | Low | Automatic Python fallback | Fallback test |

---

## 6. Exit Codes & Integration

| Exit Code | Meaning | Action |
| :--- | :--- | :--- |
| `0` | Analysis completed cleanly | Consume JSON report |
| `1` | Axiom violation or invalid topology payload | Inspect diagnostics JSON |
| `2` | Invalid CLI flag or unreadable file | Run `keystone-org --help` |

---

## 7. Related Documentation

- [README](../README.md) — overview, quickstart, CLI/SDK/MCP, and competitive matrix
- [Competitive Research](COMPETITIVE_RESEARCH.md) — comparison vs `NetworkX`, `Neo4j`, `Team Topologies`, and `criticalpath`

## 8. Operational Constraints

- Not a static AST/symbol indexer for source-code call graphs (use `code-graph`).
- Not an HR shift scheduler or payroll roster (use `roster-engine`).
- Designed for fast in-memory org/service topologies, not billion-edge distributed graph databases.
- Licensed under **Apache-2.0** (`LICENSE`, `NOTICE`).

## 9. Verification Summary

- Run `pytest -q` and `mypy src/keystone_org` to verify trophic scans, bridges, delegation, axioms, and strict typing.
- Run `keystone-org keystone org.json`, `bridges`, `delegate`, and `axioms` as quick smoke checks.

## 10. MCP Tool Surface (`MAX_MCP_CHARS=8000`)

- `keystone_trophic_scan`, `keystone_weak_ties`, `keystone_delegate_tasks`
- `keystone_opportunity_cost`, `keystone_check_axioms`, `keystone_report`
