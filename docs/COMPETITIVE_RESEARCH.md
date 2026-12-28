# Competitive Research: keystone-org

**Document Type:** Socio-Technical Graph Analysis & Organizational Fragility Ecosystem  
**Target System:** `keystone-org` — zero-dependency Python (`>=3.11`) + Pure Safe Rust analyzer combining Paine trophic-cascade keystone scanning, Granovetter weak-tie / Burt structural-hole brokerage, Shannon/KL delegation routing, Ricardo opportunity-cost allocation, and axiomatic policy checking.

---

## 1. Executive Summary

Organizational and service-dependency fragility often hides in plain sight: a single low-footprint maintainer or internal library whose removal triggers a disproportionate cascading collapse. General graph libraries and databases—**NetworkX**, **Neo4j**, **`criticalpath`**, and qualitative frameworks like **Team Topologies**—each solve one piece of the puzzle (graph primitives, billion-edge persistence, CPM scheduling, or team archetypes).

`keystone-org` fills the **zero-dependency, domain-specialized fragility & delegation** wedge: unifying ecological trophic-cascade keystone simulation (in Pure Safe Rust), weak-tie brokerage, Ricardo comparative-advantage allocation, and axiomatic policy checks inside a single CLI and 6-tool Stdio MCP server (`MAX_MCP_CHARS=8000`).

---

## 2. Key Research Findings

1. **Robert Paine's keystone-species concept (1966) models disproportionate systemic collapse.** Removing a low-footprint node with high trophic leverage causes far greater downstream disruption than removing a larger, weakly coupled node—the exact metric `trophic_scan()` computes.
   - Source: https://en.wikipedia.org/wiki/Keystone_species
2. **Granovetter's weak ties (1973) and Burt's structural holes (1992) quantify brokerage fragility.** Cross-team links often rest on a small number of weak ties whose loss fragments organizational knowledge flow.
   - Source: https://en.wikipedia.org/wiki/Interpersonal_ties
3. **NetworkX provides general Python graph algorithms including centrality and structural-hole constraint.** It excels as a flexible research toolkit, though it has no built-in Ricardo delegation router, trophic-cascade keystone worker, or Stdio MCP server.
   - Source: https://github.com/networkx/networkx
4. **Neo4j and its Graph Data Science (GDS) library scale to billions of edges.** Best suited for persistent enterprise knowledge graphs, they require a dedicated database server and Cypher engineering overhead.
   - Source: https://github.com/neo4j/neo4j
5. **Ricardo's comparative advantage optimizes team throughput better than absolute-speed routing.** Assigning every task to the fastest senior generalist creates severe queueing bottlenecks (`opportunity.py`).
   - Source: https://en.wikipedia.org/wiki/Comparative_advantage
6. **CPM/PERT packages such as `criticalpath` identify longest-path bottlenecks in DAGs.** They complement `keystone-org` by focusing on task schedule duration rather than node-removal collapse cascades.
   - Source: https://github.com/chrisspen/criticalpath

---

## 3. Competitor Profiles

### 3.1 NetworkX (`networkx/networkx`)

- **Architecture:** Pure-Python general-purpose graph theory library with hundreds of algorithms.
- **Strengths:** Broad academic adoption, clean API, built-in `betweenness_centrality` and Burt constraint.
- **Gaps vs `keystone-org`:** General primitives only; no turnkey trophic-cascade Rust worker, Ricardo delegation router, axiomatic checker, or MCP server.
- **Source:** https://github.com/networkx/networkx

### 3.2 Neo4j (`neo4j/neo4j`)

- **Architecture:** JVM-based property graph database with Cypher query language and GDS algorithm suite.
- **Strengths:** Scales to massive persistent enterprise graphs with ACID transactions and visualization tools.
- **Gaps vs `keystone-org`:** Requires a running server cluster; heavy overhead for local in-memory org/service topology checks.
- **Source:** https://github.com/neo4j/neo4j

### 3.3 `criticalpath` (`chrisspen/criticalpath`)

- **Architecture:** Lightweight Python library for Critical Path Method (CPM) task scheduling.
- **Strengths:** Computes longest-path durations and slack across task DAGs.
- **Gaps vs `keystone-org`:** Schedule-focused only; no keystone removal simulation, weak-tie brokerage, or policy axioms.
- **Source:** https://github.com/chrisspen/criticalpath

### 3.4 Team Topologies Community Materials

- **Architecture:** Qualitative organizational-design templates (stream-aligned, enabling, complicated-subsystem, platform).
- **Strengths:** Widely shared vocabulary for reducing cognitive load and improving fast flow.
- **Gaps vs `keystone-org`:** Qualitative templates rather than an automated graph simulator or MCP tool.
- **Source:** https://github.com/TeamTopologies/Team-Topologies-Community-Materials

---

## 4. Multi-Dimensional Comparison Matrix

| Dimension | `keystone-org` | `NetworkX` | `Neo4j` | `criticalpath` | `Team Topologies` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Trophic-cascade keystone scan** | Yes (Safe Rust) | Custom | Custom Cypher | No | Qualitative |
| **Weak-tie & structural-hole** | Built-in | Constraint | GDS library | No | Qualitative |
| **Ricardo opportunity-cost alloc** | Built-in | No | No | No | No |
| **Axiomatic org policy checks** | Built-in | No | Custom | No | Manual |
| **Billion-edge persistence** | No (in-memory) | No | Built-in | No | No |
| **CPM / task-schedule slack** | No | `dag_longest_path` | Custom | Built-in | No |
| **Stdio MCP server (`8KB`)** | 6 tools | No | No | No | No |
| **Runtime dependencies** | `0` (stdlib) | Pure Python | JVM server | Pure Python | Templates |
| **100% local zero-egress** | Yes | Yes | Self-hosted | Yes | N/A |

---

## 5. When Competitors Are Strictly Superior

- Choose **NetworkX** when building custom exploratory graph algorithms in Python/Jupyter beyond keystone/delegation workflows.
- Choose **Neo4j** when persisting and querying billion-edge enterprise graphs with ACID transactions and Cypher.
- Choose **`criticalpath`** when computing classic CPM project-schedule slack and critical paths over task durations.
- Choose **Team Topologies** when facilitating human leadership workshops on team archetypes and interaction modes.

---

## 6. Hybrid Organizational-Resilience Workflow

1. Export team, maintainer, or service dependency topologies as JSON.
2. Run **`keystone-org`** (`keystone`, `bridges`, `delegate`, `axioms`) locally or via `keystone-org-mcp` to locate single points of failure and bottlenecked senior talent.
3. Combine findings with **Team Topologies** redesign workshops or persist massive graphs in **Neo4j**.

---

## 7. Verification & Benchmark Posture

`keystone-org` publishes no fabricated competitor benchmarks. Local checks verify trophic-cascade collapse ratios, weak-tie brokerage, delegation entropy gain, and Safe Rust parity with pure-Python fallback.

---

## 8. Verified Primary Sources

- https://en.wikipedia.org/wiki/Keystone_species
- https://en.wikipedia.org/wiki/Interpersonal_ties
- https://github.com/networkx/networkx
- https://github.com/neo4j/neo4j
- https://en.wikipedia.org/wiki/Comparative_advantage
- https://github.com/chrisspen/criticalpath
- https://github.com/TeamTopologies/Team-Topologies-Community-Materials

---

## 9. Maintenance & Re-Evaluation Triggers

- Re-evaluate `bridges.py` and `delegate.py` weighting as organizations adopt AI-agent hybrid team topologies.
- Keep honest boundary notes distinguishing `keystone-org` from `code-graph` (AST indexing) and `roster-engine` (shift scheduling).

---

## 10. Quick Subcommand Reference

| Subcommand | Module | Key Output |
| :--- | :--- | :--- |
| `keystone-org keystone` | `engine.py` | Keystone nodes & collapse ratio |
| `keystone-org bridges` | `bridges.py` | Weak-tie & structural-hole risks |
| `keystone-org delegate` | `delegate.py` | Entropy-gain delegation plan |
| `keystone-org axioms` | `axioms.py` | Policy consistency pass/fail |
