# keystone-org Technical Specification

See the root [spec.md](../spec.md) for the canonical v1.0.0 specification.

## Rust-Python Parity Contract
- Binary: `keystone-org-worker --worker`
- Framing: Hex-encoded UTF-8 JSON, one line per request/response on stdin/stdout.
- Safety: `#![forbid(unsafe_code)]`, zero external crates, zero FFI (`ctypes`/`cdylib`/`pyo3` prohibited).
- Parity: Given identical `nodes`, `edges`, `collapse_threshold`, and `keystone_threshold`, Rust and Python produce identical `node_id`, `direct_dependents`, `total_collapsed`, `collapsed_nodes`, `is_keystone`, and floating-point `collapse_ratio` / `keystone_index` within `1e-9`.
