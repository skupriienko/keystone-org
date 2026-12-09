# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 1.0.x   | Yes       |

## Architecture Security Guarantees

- **Zero unsafe Rust**: `rust/src/lib.rs` and `rust/src/main.rs` enforce `#![forbid(unsafe_code)]`.
- **No FFI / native shared-library loading**: Python communicates with `keystone-org-worker` strictly over hex-framed single-line stdin/stdout JSON.
- **Zero runtime Python dependencies**: Pure Python 3.11+ standard library only.
- **Bounded MCP output**: `keystone-org-mcp` enforces `MAX_MCP_CHARS = 8000` on tool responses.

## Reporting a Vulnerability

Please report security issues privately via GitHub Security Advisories on the repository.
