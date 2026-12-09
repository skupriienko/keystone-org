# Architecture and Rationale

## Design Goals
1. **Zero-Dependency Portability:** Pure Python 3.11+ standard library for the orchestration, graph-theory, information-theory, and economic layers, paired with a standalone zero-crate Safe Rust binary for trophic-cascade simulation.
2. **Process-Isolated Rust Acceleration:** Instead of FFI (`ctypes`, `pyo3`, or `cdylib`), `keystone-org` invokes `keystone-org-worker --worker` over hex-framed single-line stdin/stdout JSON, eliminating memory-safety and ABI-coupling risks while preserving 1:1 parity via `keystone_org.rust_core.fallback`.
3. **Deterministic & Auditable:** All node/edge iterations, tie-breaking, and sort orders are deterministic so CI gates, property tests, and MCP tool calls produce reproducible outputs.

## Module Map
- `rust/src/lib.rs`, `rust/src/main.rs`: Pure Safe Rust trophic-cascade core and hex-framed worker.
- `src/keystone_org/rust_core/`: Worker locator, hex framing, and 1:1 Python fallback.
- `src/keystone_org/bridges.py`: Granovetter weak-tie, Burt structural-hole, and Organizational Gravity analyzer.
- `src/keystone_org/delegate.py`: Shannon/KL information-gain delegation router.
- `src/keystone_org/opportunity.py`: Ricardo comparative-advantage opportunity-cost allocator.
- `src/keystone_org/axioms.py`: Axiomatic consistency solver.
- `src/keystone_org/engine.py`: Unified `KeystoneOrgEngine`.
- `src/keystone_org/cli.py`: `keystone-org` CLI.
- `src/keystone_org/mcp_server.py`: `keystone-org-mcp` Stdio JSON-RPC 2.0 server.
