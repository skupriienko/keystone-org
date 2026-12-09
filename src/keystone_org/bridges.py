"""Granovetter Weak-Tie, Burt Structural-Hole, and Organizational Gravity analyzer (#55, #86)."""

from __future__ import annotations

import math
from typing import Any

from .models import BridgeScore


def _safe_pos(value: Any, default: float = 1.0) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(num) or num <= 0.0:
        return default
    return num


def analyze_weak_ties_and_gravity(
    nodes: list[dict[str, Any]],
    interactions: list[dict[str, Any]],
    *,
    weak_tie_cutoff: float = 0.4,
    cross_team_distance: float = 2.0,
) -> dict[str, Any]:
    """Compute Burt structural holes, Granovetter weak-tie bridges, and gravity deficits.

    - Organizational Gravity (#55): `G_ij = (mass_i * mass_j) / d_ij^2` where `d_ij = 1.0`
      within the same team and `cross_team_distance` across different teams.
    - Burt Constraint (#86): `C_i = sum_j (p_ij + sum_q p_iq * p_qj)^2`, where `p_ij` is
      normalized tie strength `w_ij / sum_k w_ik`. Structural-hole score is `max(0.0, 1.0 - C_i)`.
    """
    node_info: dict[str, tuple[str, float]] = {}
    for raw in nodes:
        nid = str(raw.get("id", ""))
        if not nid:
            continue
        team = str(raw.get("team", "default"))
        mass = _safe_pos(raw.get("mass", raw.get("footprint", 1.0)), 1.0)
        node_info[nid] = (team, mass)

    if not node_info:
        return {
            "actors": [],
            "weak_tie_bridges": [],
            "gravity_pairs": [],
            "summary": {"actor_count": 0, "bridge_count": 0, "mean_gravity_deficit": 0.0},
        }

    sorted_ids = sorted(node_info.keys())
    adj: dict[str, dict[str, float]] = {nid: {} for nid in sorted_ids}

    for edge in interactions:
        u = str(edge.get("u", edge.get("source", "")))
        v = str(edge.get("v", edge.get("target", "")))
        w = _safe_pos(edge.get("strength", edge.get("weight", 1.0)), 0.0)
        if not u or not v or u == v or w <= 0.0:
            continue
        if u in adj and v in adj:
            adj[u][v] = adj[u].get(v, 0.0) + w
            adj[v][u] = adj[v].get(u, 0.0) + w

    # Proportional tie strengths p_ij
    props: dict[str, dict[str, float]] = {}
    for nid in sorted_ids:
        total_w = sum(adj[nid].values())
        if total_w > 0.0:
            props[nid] = {nbr: w / total_w for nbr, w in adj[nid].items()}
        else:
            props[nid] = {}

    # Organizational Gravity pairs
    d_cross = _safe_pos(cross_team_distance, 2.0)
    gravity_pairs: list[dict[str, Any]] = []
    actor_deficits: dict[str, list[float]] = {nid: [] for nid in sorted_ids}

    for idx, u in enumerate(sorted_ids):
        team_u, mass_u = node_info[u]
        for v in sorted_ids[idx + 1 :]:
            team_v, mass_v = node_info[v]
            dist = 1.0 if team_u == team_v else d_cross
            expected_gravity = (mass_u * mass_v) / (dist * dist)
            actual = adj[u].get(v, 0.0)
            deficit = max(0.0, expected_gravity - actual)
            actor_deficits[u].append(deficit)
            actor_deficits[v].append(deficit)
            gravity_pairs.append(
                {
                    "u": u,
                    "v": v,
                    "same_team": team_u == team_v,
                    "expected_gravity": round(expected_gravity, 6),
                    "actual_strength": round(actual, 6),
                    "gravity_deficit": round(deficit, 6),
                }
            )

    gravity_pairs.sort(key=lambda item: (-float(item["gravity_deficit"]), item["u"], item["v"]))

    weak_tie_bridges: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()
    actor_scores: list[BridgeScore] = []

    for nid in sorted_ids:
        team_i, _ = node_info[nid]
        p_i = props[nid]
        burt_c = 0.0
        for j, p_ij in p_i.items():
            indirect = sum(
                p_iq * props[q].get(j, 0.0) for q, p_iq in p_i.items() if q != j
            )
            term = p_ij + indirect
            burt_c += term * term

        if not p_i:
            burt_c = 1.0
        hole_score = max(0.0, 1.0 - min(1.0, burt_c))

        cross_edges = 0
        bridges_for_node: list[str] = []
        for nbr, p_ij in sorted(p_i.items()):
            team_j, _ = node_info[nbr]
            if team_j != team_i:
                cross_edges += 1
                if p_ij <= weak_tie_cutoff:
                    bridges_for_node.append(nbr)
                    pair = (min(nid, nbr), max(nid, nbr))
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        weak_tie_bridges.append(
                            {
                                "u": pair[0],
                                "v": pair[1],
                                "strength": round(adj[nid][nbr], 6),
                                "normalized_tie": round(p_ij, 6),
                                "teams": [node_info[pair[0]][0], node_info[pair[1]][0]],
                            }
                        )

        deficits = actor_deficits[nid]
        mean_def = sum(deficits) / len(deficits) if deficits else 0.0
        actor_scores.append(
            BridgeScore(
                node_id=nid,
                team=team_i,
                burt_constraint=round(burt_c, 6),
                structural_hole_score=round(hole_score, 6),
                cross_team_edges=cross_edges,
                weak_tie_bridges=bridges_for_node,
                gravity_deficit=round(mean_def, 6),
            )
        )

    actor_scores.sort(
        key=lambda a: (-a.structural_hole_score, -a.cross_team_edges, a.node_id)
    )
    weak_tie_bridges.sort(key=lambda b: (float(b["normalized_tie"]), b["u"], b["v"]))
    all_deficits = [float(p["gravity_deficit"]) for p in gravity_pairs]
    mean_total_deficit = sum(all_deficits) / len(all_deficits) if all_deficits else 0.0

    return {
        "actors": [a.to_dict() for a in actor_scores],
        "weak_tie_bridges": weak_tie_bridges,
        "gravity_pairs": gravity_pairs,
        "summary": {
            "actor_count": len(sorted_ids),
            "bridge_count": len(weak_tie_bridges),
            "mean_gravity_deficit": round(mean_total_deficit, 6),
        },
    }
