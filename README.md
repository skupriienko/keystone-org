# keystone-org

`keystone-org` detects hidden organizational and dependency-graph fragility before a single person, service, or skill becomes a catastrophic bottleneck. It pairs a Pure Safe Rust trophic-cascade simulator with zero-dependency Python analyzers for weak-tie brokerage, organizational gravity, entropy-based task delegation, Ricardo opportunity-cost allocation, and axiomatic consistency checking.

## The Problem Hidden Org & Dependency Fragility

- **Hidden Single Points of Failure:** Conventional headcount or line-count metrics miss low-footprint maintainers and core services whose removal triggers cascading collapse. Paine trophic-cascade simulation quantifies downstream collapse ratio relative to footprint.
- **Siloed Teams & Missed Weak Ties:** Strong intra-team bonds hide cross-team isolation. Burt structural-hole constraint and Granovetter weak-tie detection surface fragile bridges alongside Organizational Gravity deficits.
- **Bottlenecked Senior Talent:** Routing every task to the fastest generalist destroys throughput. Ricardo comparative-advantage allocation and Shannon/KL information-gain routing delegate work to maximize uncertainty reduction and minimize opportunity cost.
- **Unverified Org Policies:** Axiomatic consistency checks turn architectural and staffing rules into deterministic CI and MCP gates.

## Installation

```bash
pip install keystone-org
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

Run `keystone-org` via the Python SDK, CLI, or MCP server.

### Python SDK

```python
from keystone_org import KeystoneOrgEngine

engine = KeystoneOrgEngine()
scan = engine.trophic_scan(
    nodes=[{"id": "core", "footprint": 1.0}, {"id": "api", "footprint": 2.0}],
    edges=[{"source": "api", "target": "core", "weight": 1.0}],
)
print(scan["keystones"])
```

### CLI

```bash
keystone-org keystone org.json
keystone-org bridges org.json
keystone-org delegate org.json
keystone-org axioms org.json
keystone-org mcp
```

### MCP Server (`keystone-org-mcp`)

Run `keystone-org-mcp` over Stdio JSON-RPC 2.0 (`MAX_MCP_CHARS=8000`) to expose 6 tools:
`keystone_trophic_scan`, `keystone_weak_ties`, `keystone_delegate_tasks`, `keystone_opportunity_cost`, `keystone_check_axioms`, and `keystone_report`.

## Competitive Comparison Matrix

| Capability | `keystone-org` | `NetworkX` | `Neo4j` | `Team Topologies` | `criticalpath` |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Trophic-cascade keystone scan | Yes (Pure Safe Rust) | Custom | Custom Cypher | Qualitative | No |
| Weak-tie & structural-hole brokerage | Yes (`bridges.py`) | Built-in constraint | GDS library | Qualitative | No |
| Ricardo opportunity-cost delegation | Yes (`opportunity.py`) | No | No | No | No |
| Axiomatic org policy checks | Yes (`axioms.py`) | No | Custom | Manual | No |
| Zero-dependency in-memory MCP | Yes (`keystone-org-mcp`) | Library only | Server required | Templates | Library only |

See [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## When NOT to Use

- **Do not use `keystone-org` as a static AST/symbol indexer** for source-code call graphs or symbol definitions; use `code-graph` for language-level syntax and AST indexing.
- **Do not use `keystone-org` as an HR shift scheduler or payroll roster** for calendar availability, PTO, or shift rotations; use `roster-engine` for operational scheduling.
- **Do not use `keystone-org` when you need distributed graph databases** over billions of edges; `keystone-org` is designed for fast, deterministic, in-memory organizational and service topology analysis.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
