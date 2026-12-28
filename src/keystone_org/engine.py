"""Unified Keystone-Org engine composing all 6 core capabilities."""

from __future__ import annotations

from typing import Any

from .axioms import check_axioms
from .bridges import analyze_weak_ties_and_gravity
from .delegate import route_delegations
from .opportunity import allocate_opportunity_cost
from .rust_core import simulate_trophic_cascade


class KeystoneOrgEngine:
    """High-level facade for organizational topology, delegation, and axiom analysis."""

    def __init__(self, *, prefer_rust: bool = True) -> None:
        self.prefer_rust = prefer_rust

    def trophic_scan(
        self,
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
        *,
        collapse_threshold: float = 0.5,
        keystone_threshold: float = 0.2,
    ) -> dict[str, Any]:
        """Run Paine ecological keystone trophic-cascade simulation."""
        impacts, backend = simulate_trophic_cascade(
            nodes=nodes,
            edges=edges,
            collapse_threshold=collapse_threshold,
            keystone_threshold=keystone_threshold,
            prefer_rust=self.prefer_rust,
        )
        keystones = [item["node_id"] for item in impacts if item.get("is_keystone")]
        return {
            "backend": backend,
            "node_count": len(impacts),
            "keystone_count": len(keystones),
            "keystones": keystones,
            "impacts": impacts,
        }

    def weak_ties(
        self,
        nodes: list[dict[str, Any]],
        interactions: list[dict[str, Any]],
        *,
        weak_tie_cutoff: float = 0.4,
        cross_team_distance: float = 2.0,
    ) -> dict[str, Any]:
        """Find Granovetter weak-tie bridges, Burt structural holes, and gravity deficits."""
        return analyze_weak_ties_and_gravity(
            nodes=nodes,
            interactions=interactions,
            weak_tie_cutoff=weak_tie_cutoff,
            cross_team_distance=cross_team_distance,
        )

    def delegate_tasks(
        self,
        tasks: list[dict[str, Any]],
        agents: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Route tasks using Shannon/KL information-gain entropy delegation."""
        return route_delegations(tasks=tasks, agents=agents)

    def allocate_tasks(
        self,
        tasks: list[str],
        costs: dict[str, dict[str, float]],
        *,
        max_tasks_per_agent: int | None = None,
    ) -> dict[str, Any]:
        """Allocate tasks using Ricardo comparative-advantage opportunity cost."""
        return allocate_opportunity_cost(
            tasks=tasks,
            costs=costs,
            max_tasks_per_agent=max_tasks_per_agent,
        )

    def check_axioms(
        self,
        *,
        trophic_impacts: list[dict[str, Any]],
        bridge_report: dict[str, Any],
        opportunity_report: dict[str, Any] | None = None,
        delegation_report: dict[str, Any] | None = None,
        max_keystone_index: float = 0.75,
        min_bridge_count: int = 1,
        max_gravity_deficit: float = 2.5,
        max_opportunity_cost: float = 5.0,
        min_information_gain: float = 0.0,
    ) -> dict[str, Any]:
        """Evaluate organizational state against axiomatic consistency rules."""
        report = check_axioms(
            trophic_impacts=trophic_impacts,
            bridge_report=bridge_report,
            opportunity_report=opportunity_report,
            delegation_report=delegation_report,
            max_keystone_index=max_keystone_index,
            min_bridge_count=min_bridge_count,
            max_gravity_deficit=max_gravity_deficit,
            max_opportunity_cost=max_opportunity_cost,
            min_information_gain=min_information_gain,
        )
        return report.to_dict()

    def full_report(self, spec: dict[str, Any]) -> dict[str, Any]:
        """Run end-to-end analysis across trophic, bridge, delegation, opportunity, and axioms."""
        nodes = list(spec.get("nodes", []))
        edges = list(spec.get("edges", []))
        interactions = list(spec.get("interactions", []))

        trophic = self.trophic_scan(
            nodes,
            edges,
            collapse_threshold=float(spec.get("collapse_threshold", 0.5)),
            keystone_threshold=float(spec.get("keystone_threshold", 0.2)),
        )
        bridges = self.weak_ties(
            nodes,
            interactions,
            weak_tie_cutoff=float(spec.get("weak_tie_cutoff", 0.4)),
            cross_team_distance=float(spec.get("cross_team_distance", 2.0)),
        )

        delegation_report: dict[str, Any] | None = None
        if spec.get("tasks") and spec.get("agents"):
            delegation_report = self.delegate_tasks(
                list(spec["tasks"]),
                list(spec["agents"]),
            )

        opportunity_report: dict[str, Any] | None = None
        if spec.get("opportunity_tasks") and spec.get("costs"):
            opportunity_report = self.allocate_tasks(
                list(spec["opportunity_tasks"]),
                dict(spec["costs"]),
            )

        axioms = self.check_axioms(
            trophic_impacts=trophic["impacts"],
            bridge_report=bridges,
            opportunity_report=opportunity_report,
            delegation_report=delegation_report,
        )
        return {
            "trophic": trophic,
            "bridges": bridges,
            "delegation": delegation_report,
            "opportunity": opportunity_report,
            "axioms": axioms,
        }
