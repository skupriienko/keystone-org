"""Mutation-killing boundary tests for thresholds, sorting, and axiom checks."""

from __future__ import annotations

from keystone_org.axioms import check_axioms
from keystone_org.rust_core.fallback import simulate_trophic_cascade_py


def test_collapse_threshold_boundary_strict_lt() -> None:
    # Remaining weight ratio == 0.5 should NOT collapse when collapse_threshold == 0.5
    nodes = [
        {"id": "p1", "footprint": 1.0},
        {"id": "p2", "footprint": 1.0},
        {"id": "child", "footprint": 1.0},
    ]
    edges = [
        {"source": "child", "target": "p1", "weight": 1.0},
        {"source": "child", "target": "p2", "weight": 1.0},
    ]
    impacts = {
        i["node_id"]: i for i in simulate_trophic_cascade_py(nodes, edges, collapse_threshold=0.5)
    }
    assert impacts["p1"]["total_collapsed"] == 0

    # At collapse_threshold == 0.51, remaining 0.5 < 0.51 triggers collapse
    impacts_strict = {
        i["node_id"]: i for i in simulate_trophic_cascade_py(nodes, edges, collapse_threshold=0.51)
    }
    assert impacts_strict["p1"]["total_collapsed"] == 1


def test_axiom_thresholds_exact_boundaries() -> None:
    # Exact equality should pass (> max_keystone_index, < min_bridge_count)
    report = check_axioms(
        trophic_impacts=[{"node_id": "n1", "keystone_index": 0.75}],
        bridge_report={
            "actors": [{"id": "a", "team": "t1"}, {"id": "b", "team": "t2"}],
            "summary": {"actor_count": 2, "bridge_count": 1, "mean_gravity_deficit": 2.5},
        },
        opportunity_report={"assignments": [{"task_id": "x", "opportunity_cost": 5.0}]},
        delegation_report={"decisions": [{"task_id": "x"}], "total_information_gain_bits": 0.0},
    )
    assert report.consistent is True
    assert report.checked_count == 5
