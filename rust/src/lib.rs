#![forbid(unsafe_code)]
//! Deterministic Paine Ecological Keystone trophic-cascade simulator.
//!
//! Zero external dependencies, pure safe Rust. Implements exact 1:1 parity
//! with the Python fallback in `keystone_org.rust_core.fallback`.

use std::collections::{BTreeMap, BTreeSet};

/// A node in the organizational or dependency graph.
#[derive(Debug, Clone, PartialEq)]
pub struct NodeSpec {
    pub id: String,
    pub footprint: f64,
}

/// A directed dependency edge: `source` depends on `target`.
#[derive(Debug, Clone, PartialEq)]
pub struct EdgeSpec {
    pub source: String,
    pub target: String,
    pub weight: f64,
}

/// Trophic-cascade impact result for removing a single node.
#[derive(Debug, Clone, PartialEq)]
pub struct TrophicImpact {
    pub node_id: String,
    pub footprint: f64,
    pub direct_dependents: usize,
    pub total_collapsed: usize,
    pub collapse_ratio: f64,
    pub keystone_index: f64,
    pub is_keystone: bool,
    pub collapsed_nodes: Vec<String>,
}

/// Deterministic Paine trophic-cascade simulation across all nodes.
///
/// Edge semantics: `source` depends on `target` with `weight > 0`.
/// When `target` is removed, any surviving node `u` that originally had positive
/// total incoming dependency weight `W_orig(u) > 0` collapses if its remaining
/// dependency weight ratio `W_rem(u) / W_orig(u)` falls strictly below
/// `collapse_threshold` (clamped to `[0.0, 1.0]`, default `0.5`).
/// If `collapse_threshold == 0.0`, a node collapses only when `W_rem(u) <= 0.0`.
pub fn simulate_trophic_cascade(
    nodes: &[NodeSpec],
    edges: &[EdgeSpec],
    collapse_threshold: f64,
    keystone_threshold: f64,
) -> Vec<TrophicImpact> {
    let thresh = collapse_threshold.clamp(0.0, 1.0);
    let mut node_map: BTreeMap<String, f64> = BTreeMap::new();
    for n in nodes {
        let fp = if n.footprint.is_finite() && n.footprint > 0.0 {
            n.footprint
        } else {
            1.0
        };
        node_map.insert(n.id.clone(), fp);
    }

    if node_map.is_empty() {
        return Vec::new();
    }

    // Build adjacency: source -> list of (target, weight)
    // Only consider edges where both endpoints exist, source != target, and weight > 0.
    let mut deps_of: BTreeMap<String, Vec<(String, f64)>> = BTreeMap::new();
    let mut direct_rev: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    let mut orig_weight: BTreeMap<String, f64> = BTreeMap::new();

    for id in node_map.keys() {
        deps_of.insert(id.clone(), Vec::new());
        direct_rev.insert(id.clone(), BTreeSet::new());
        orig_weight.insert(id.clone(), 0.0);
    }

    for e in edges {
        if e.source == e.target || !e.weight.is_finite() || e.weight <= 0.0 {
            continue;
        }
        if node_map.contains_key(&e.source) && node_map.contains_key(&e.target) {
            if let Some(list) = deps_of.get_mut(&e.source) {
                list.push((e.target.clone(), e.weight));
            }
            if let Some(rev) = direct_rev.get_mut(&e.target) {
                rev.insert(e.source.clone());
            }
            if let Some(w) = orig_weight.get_mut(&e.source) {
                *w += e.weight;
            }
        }
    }

    let total_nodes = node_map.len();
    let other_nodes = if total_nodes > 1 {
        (total_nodes - 1) as f64
    } else {
        1.0
    };

    let mut results = Vec::with_capacity(total_nodes);
    for (removed_id, &footprint) in &node_map {
        let mut collapsed: BTreeSet<String> = BTreeSet::new();
        // Track failed set = {removed_id} U collapsed
        loop {
            let mut newly_collapsed: Vec<String> = Vec::new();
            for candidate in node_map.keys() {
                if candidate == removed_id || collapsed.contains(candidate) {
                    continue;
                }
                let w_orig = orig_weight.get(candidate).copied().unwrap_or(0.0);
                if w_orig <= 0.0 {
                    continue;
                }
                let mut w_rem = 0.0;
                if let Some(deps) = deps_of.get(candidate) {
                    for (target, w) in deps {
                        if target != removed_id && !collapsed.contains(target) {
                            w_rem += *w;
                        }
                    }
                }
                let ratio = w_rem / w_orig;
                let fails = if thresh == 0.0 {
                    w_rem <= 0.0
                } else {
                    ratio < thresh || w_rem <= 0.0
                };
                if fails {
                    newly_collapsed.push(candidate.clone());
                }
            }
            if newly_collapsed.is_empty() {
                break;
            }
            for c in newly_collapsed {
                collapsed.insert(c);
            }
        }

        let direct_dependents = direct_rev.get(removed_id).map_or(0, |s| s.len());
        let total_collapsed = collapsed.len();
        let collapse_ratio = if total_nodes > 1 {
            (total_collapsed as f64) / other_nodes
        } else {
            0.0
        };
        let denom = if footprint > 1e-6 { footprint } else { 1e-6 };
        let keystone_index = collapse_ratio / denom;
        let is_keystone = keystone_index >= keystone_threshold;
        let collapsed_nodes: Vec<String> = collapsed.into_iter().collect();

        results.push(TrophicImpact {
            node_id: removed_id.clone(),
            footprint,
            direct_dependents,
            total_collapsed,
            collapse_ratio,
            keystone_index,
            is_keystone,
            collapsed_nodes,
        });
    }

    // Sort descending by keystone_index, then total_collapsed, then ascending node_id
    results.sort_by(|a, b| {
        b.keystone_index
            .partial_cmp(&a.keystone_index)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| b.total_collapsed.cmp(&a.total_collapsed))
            .then_with(|| a.node_id.cmp(&b.node_id))
    });

    results
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn empty_graph_returns_empty() {
        let res = simulate_trophic_cascade(&[], &[], 0.5, 0.2);
        assert!(res.is_empty());
    }

    #[test]
    fn chain_cascade_identifies_root_keystone() {
        let nodes = vec![
            NodeSpec { id: "db".into(), footprint: 1.0 },
            NodeSpec { id: "api".into(), footprint: 2.0 },
            NodeSpec { id: "ui".into(), footprint: 2.0 },
        ];
        let edges = vec![
            EdgeSpec { source: "api".into(), target: "db".into(), weight: 1.0 },
            EdgeSpec { source: "ui".into(), target: "api".into(), weight: 1.0 },
        ];
        let res = simulate_trophic_cascade(&nodes, &edges, 0.5, 0.2);
        assert_eq!(res[0].node_id, "db");
        assert_eq!(res[0].total_collapsed, 2);
        assert!((res[0].collapse_ratio - 1.0).abs() < 1e-9);
        assert!(res[0].is_keystone);
        assert_eq!(res[0].collapsed_nodes, vec!["api".to_string(), "ui".to_string()]);
    }

    #[test]
    fn redundant_dependencies_prevent_collapse() {
        let nodes = vec![
            NodeSpec { id: "a".into(), footprint: 1.0 },
            NodeSpec { id: "b".into(), footprint: 1.0 },
            NodeSpec { id: "c".into(), footprint: 1.0 },
        ];
        let edges = vec![
            EdgeSpec { source: "c".into(), target: "a".into(), weight: 1.0 },
            EdgeSpec { source: "c".into(), target: "b".into(), weight: 1.0 },
        ];
        let res = simulate_trophic_cascade(&nodes, &edges, 0.5, 0.2);
        for item in res {
            assert_eq!(item.total_collapsed, 0);
        }
    }
}
