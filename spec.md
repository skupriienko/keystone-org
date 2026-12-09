# keystone-org Specification (v1.0.0)

## Overview
`keystone-org` is a zero-runtime-dependency Python + Pure Safe Rust library, CLI, and Stdio JSON-RPC 2.0 MCP server for analyzing organizational and software-system fragility, cross-team brokerage, task delegation, and structural consistency.

## Composed BWI Mechanisms
1. **#37 Paine Ecological Keystone (Trophic-Cascade Simulator):**
   - Implemented in Pure Safe Rust (`#![forbid(unsafe_code)]`) with a 1:1 Python fallback.
   - Removes each node `i` from a directed dependency graph (`source` depends on `target` with `weight > 0`).
   - Iteratively collapses any surviving node whose remaining incoming dependency weight ratio falls strictly below `collapse_threshold` (default `0.5`).
   - Computes `collapse_ratio = total_collapsed / (N - 1)` and `keystone_index = collapse_ratio / max(footprint, 1e-6)`.
2. **#86 Granovetter Weak Ties & Burt Structural Holes:**
   - Computes Burt constraint $C_i = \sum_j (p_{ij} + \sum_q p_{iq} p_{qj})^2$ and structural-hole brokerage score `1 - C_i`.
   - Identifies cross-team weak-tie bridges (`normalized_tie <= weak_tie_cutoff`).
3. **#55 Organizational Gravity:**
   - Computes expected interaction $G_{ij} = \frac{m_i m_j}{d_{ij}^2}$ and `gravity_deficit = max(0, G_ij - actual_strength)`.
4. **#77 Shannon/KL Entropy Delegation Router:**
   - Computes prior entropy $H(T)$, posterior entropy $H(T|A)$, information gain $IG = H(T) - H(T|A)$, and KL divergence $D_{KL}(P_{\text{post}} \parallel P_{\text{prior}})$ divided by coordination cost.
5. **#112 Ricardo Comparative-Advantage Opportunity-Cost Allocator:**
   - Computes each agent's opportunity cost relative to their next-best task and assigns tasks to minimize total opportunity cost.
6. **#19 Axiomatic Constraint Consistency Solver:**
   - Verifies organizational invariants (`AX-01-NO-KEYSTONE-SPOF`, `AX-02-WEAK-TIE-BRIDGES`, `AX-03-GRAVITY-DEFICIT`, `AX-04-OPPORTUNITY-COST-BOUND`, `AX-05-ENTROPY-DELEGATION-FLOOR`) and emits structured remediations.

## Interfaces
- Python SDK: `keystone_org.KeystoneOrgEngine` and functional helpers.
- CLI: `keystone-org {keystone,bridges,delegate,axioms,mcp}`.
- MCP Server: `keystone-org-mcp` (Stdio JSON-RPC 2.0, `MAX_MCP_CHARS=8000`, 6 tools).
