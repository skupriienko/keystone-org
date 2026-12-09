"""Pure-Python 1:1 fallback for the Paine Ecological Keystone trophic-cascade simulator."""

from __future__ import annotations

import math
from typing import Any


def _sanitize_positive(value: Any, default: float = 1.0) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(num) or num <= 0.0:
        return default
    return num


def simulate_trophic_cascade_py(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    collapse_threshold: float = 0.5,
    keystone_threshold: float = 0.2,
) -> list[dict[str, Any]]:
    """Deterministic 1:1 Python implementation matching `rust/src/lib.rs`."""
    thresh = max(0.0, min(1.0, float(collapse_threshold)))
    k_thresh = float(keystone_threshold)

    node_map: dict[str, float] = {}
    for node in nodes:
        nid = str(node.get("id", ""))
        if not nid:
            continue
        node_map[nid] = _sanitize_positive(node.get("footprint", 1.0), 1.0)

    if not node_map:
        return []

    sorted_ids = sorted(node_map.keys())
    deps_of: dict[str, list[tuple[str, float]]] = {nid: [] for nid in sorted_ids}
    direct_rev: dict[str, set[str]] = {nid: set() for nid in sorted_ids}
    orig_weight: dict[str, float] = {nid: 0.0 for nid in sorted_ids}

    for edge in edges:
        src = str(edge.get("source", ""))
        tgt = str(edge.get("target", ""))
        try:
            weight = float(edge.get("weight", 1.0))
        except (TypeError, ValueError):
            continue
        if src == tgt or not math.isfinite(weight) or weight <= 0.0:
            continue
        if src in node_map and tgt in node_map:
            deps_of[src].append((tgt, weight))
            direct_rev[tgt].add(src)
            orig_weight[src] += weight

    total_nodes = len(node_map)
    other_nodes = float(total_nodes - 1) if total_nodes > 1 else 1.0

    results: list[dict[str, Any]] = []
    for removed_id in sorted_ids:
        footprint = node_map[removed_id]
        collapsed: set[str] = set()
        while True:
            newly_collapsed: list[str] = []
            for candidate in sorted_ids:
                if candidate == removed_id or candidate in collapsed:
                    continue
                w_orig = orig_weight[candidate]
                if w_orig <= 0.0:
                    continue
                w_rem = sum(
                    w
                    for target, w in deps_of[candidate]
                    if target != removed_id and target not in collapsed
                )
                ratio = w_rem / w_orig
                fails = w_rem <= 0.0 if thresh == 0.0 else (ratio < thresh or w_rem <= 0.0)
                if fails:
                    newly_collapsed.append(candidate)
            if not newly_collapsed:
                break
            collapsed.update(newly_collapsed)

        direct_dependents = len(direct_rev[removed_id])
        total_collapsed = len(collapsed)
        collapse_ratio = (float(total_collapsed) / other_nodes) if total_nodes > 1 else 0.0
        denom = footprint if footprint > 1e-6 else 1e-6
        keystone_index = collapse_ratio / denom
        is_keystone = keystone_index >= k_thresh
        collapsed_nodes = sorted(collapsed)

        results.append(
            {
                "node_id": removed_id,
                "footprint": footprint,
                "direct_dependents": direct_dependents,
                "total_collapsed": total_collapsed,
                "collapse_ratio": collapse_ratio,
                "keystone_index": keystone_index,
                "is_keystone": is_keystone,
                "collapsed_nodes": collapsed_nodes,
            }
        )

    results.sort(
        key=lambda item: (
            -float(item["keystone_index"]),
            -int(item["total_collapsed"]),
            str(item["node_id"]),
        )
    )
    return results
