"""Unit tests for keystone_org core modules."""

from __future__ import annotations

from keystone_org.axioms import check_axioms
from keystone_org.bridges import analyze_weak_ties_and_gravity
from keystone_org.delegate import kl_divergence, route_delegations, shannon_entropy
from keystone_org.models import DependencyEdge, InteractionEdge, OrgNode
from keystone_org.opportunity import allocate_opportunity_cost
from keystone_org.rust_core.fallback import simulate_trophic_cascade_py


def test_models_serialize() -> None:
    node = OrgNode(id="a", footprint=1.5, team="core", mass=2.0)
    edge = DependencyEdge(source="b", target="a", weight=1.0)
    inter = InteractionEdge(u="a", v="b", strength=0.5)
    assert node.to_dict()["id"] == "a"
    assert edge.to_dict()["target"] == "a"
    assert inter.to_dict()["strength"] == 0.5


def test_trophic_cascade_chain() -> None:
    nodes = [
        {"id": "db", "footprint": 1.0},
        {"id": "api", "footprint": 2.0},
        {"id": "ui", "footprint": 2.0},
    ]
    edges = [
        {"source": "api", "target": "db", "weight": 1.0},
        {"source": "ui", "target": "api", "weight": 1.0},
    ]
    impacts = simulate_trophic_cascade_py(
        nodes, edges, collapse_threshold=0.5, keystone_threshold=0.2
    )
    assert impacts[0]["node_id"] == "db"
    assert impacts[0]["total_collapsed"] == 2
    assert impacts[0]["collapse_ratio"] == 1.0
    assert impacts[0]["is_keystone"] is True
    assert impacts[0]["collapsed_nodes"] == ["api", "ui"]


def test_bridges_and_gravity() -> None:
    nodes = [
        {"id": "a1", "team": "alpha", "mass": 3.0},
        {"id": "a2", "team": "alpha", "mass": 2.0},
        {"id": "b1", "team": "beta", "mass": 3.0},
    ]
    interactions = [
        {"u": "a1", "v": "a2", "strength": 4.0},
        {"u": "a2", "v": "b1", "strength": 0.5},
    ]
    res = analyze_weak_ties_and_gravity(nodes, interactions, weak_tie_cutoff=0.4)
    assert res["summary"]["actor_count"] == 3
    assert res["summary"]["bridge_count"] >= 1
    assert res["weak_tie_bridges"][0]["u"] == "a2"
    assert res["weak_tie_bridges"][0]["v"] == "b1"


def test_entropy_and_delegation() -> None:
    h = shannon_entropy([0.5, 0.5])
    assert abs(h - 1.0) < 1e-9
    kl = kl_divergence([0.9, 0.1], [0.5, 0.5])
    assert kl > 0.0

    routed = route_delegations(
        tasks=[{"id": "t1", "prior_uncertainty": {"sec": 0.5, "ops": 0.5}}],
        agents=[
            {
                "id": "sec-bot",
                "capability_profile": {"sec": 0.95, "ops": 0.05},
                "coordination_cost": 1.0,
            },
            {
                "id": "gen-bot",
                "capability_profile": {"sec": 0.5, "ops": 0.5},
                "coordination_cost": 1.0,
            },
        ],
    )
    assert routed["decisions"][0]["assigned_agent"] == "sec-bot"
    assert routed["total_information_gain_bits"] > 0.0


def test_ricardo_opportunity_cost() -> None:
    # Alice is faster at both, but has comparative advantage in t1
    res = allocate_opportunity_cost(
        tasks=["t1", "t2"],
        costs={
            "alice": {"t1": 1.0, "t2": 4.0},
            "bob": {"t1": 5.0, "t2": 5.0},
        },
    )
    mapping = {a["task_id"]: a["assigned_agent"] for a in res["assignments"]}
    assert mapping["t1"] == "alice"
    assert mapping["t2"] == "bob"


def test_axioms_detect_spof_and_missing_bridges() -> None:
    report = check_axioms(
        trophic_impacts=[{"node_id": "core", "keystone_index": 0.95}],
        bridge_report={
            "actors": [{"id": "a", "team": "t1"}, {"id": "b", "team": "t2"}],
            "summary": {"actor_count": 2, "bridge_count": 0, "mean_gravity_deficit": 3.0},
        },
    )
    assert report.consistent is False
    ids = {v.axiom_id for v in report.violations}
    assert "AX-01-NO-KEYSTONE-SPOF" in ids
    assert "AX-02-WEAK-TIE-BRIDGES" in ids
    assert "AX-03-GRAVITY-DEFICIT" in ids
