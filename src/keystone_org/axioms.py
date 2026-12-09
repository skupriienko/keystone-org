"""Axiomatic Constraint Consistency Solver (#19)."""

from __future__ import annotations

from typing import Any

from .models import AxiomReport, AxiomViolation


def check_axioms(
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
) -> AxiomReport:
    """Evaluate organizational state against core structural & economic axioms."""
    violations: list[AxiomViolation] = []
    remediations: list[str] = []
    checked = 0

    # Axiom 1: No single point of catastrophic trophic collapse
    checked += 1
    spof = [
        str(item["node_id"])
        for item in trophic_impacts
        if float(item.get("keystone_index", 0.0)) > max_keystone_index
    ]
    if spof:
        violations.append(
            AxiomViolation(
                axiom_id="AX-01-NO-KEYSTONE-SPOF",
                severity="HIGH",
                message=(
                    f"Keystone index exceeds {max_keystone_index:.2f} for {len(spof)} node(s)"
                ),
                offending_entities=sorted(spof),
            )
        )
        remediations.append(
            f"Add redundant providers or split responsibilities for: {', '.join(sorted(spof))}"
        )

    # Axiom 2: Cross-team weak-tie connectivity
    checked += 1
    summary = bridge_report.get("summary", {})
    actor_count = int(summary.get("actor_count", 0))
    bridge_count = int(summary.get("bridge_count", 0))
    teams = {str(a.get("team", "default")) for a in bridge_report.get("actors", [])}
    if actor_count > 1 and len(teams) > 1 and bridge_count < min_bridge_count:
        violations.append(
            AxiomViolation(
                axiom_id="AX-02-WEAK-TIE-BRIDGES",
                severity="MEDIUM",
                message=(
                    f"Cross-team weak-tie bridge count {bridge_count} < required {min_bridge_count}"
                ),
                offending_entities=sorted(teams),
            )
        )
        remediations.append(
            "Establish lightweight cross-team liaisons or shared review rotations."
        )

    # Axiom 3: Organizational Gravity deficit bound
    checked += 1
    mean_deficit = float(summary.get("mean_gravity_deficit", 0.0))
    if mean_deficit > max_gravity_deficit:
        violations.append(
            AxiomViolation(
                axiom_id="AX-03-GRAVITY-DEFICIT",
                severity="MEDIUM",
                message=(
                    f"Mean organizational gravity deficit {mean_deficit:.3f} "
                    f"> {max_gravity_deficit:.3f}"
                ),
                offending_entities=[],
            )
        )
        remediations.append(
            "Increase communication cadence between high-mass teams with gravity deficit."
        )

    # Axiom 4: Comparative-advantage opportunity cost bound (optional)
    if opportunity_report is not None:
        checked += 1
        high_opp = [
            str(a["task_id"])
            for a in opportunity_report.get("assignments", [])
            if float(a.get("opportunity_cost", 0.0)) > max_opportunity_cost
        ]
        if high_opp:
            violations.append(
                AxiomViolation(
                    axiom_id="AX-04-OPPORTUNITY-COST-BOUND",
                    severity="MEDIUM",
                    message=(
                        f"Opportunity cost exceeds {max_opportunity_cost:.2f} "
                        f"on {len(high_opp)} task(s)"
                    ),
                    offending_entities=sorted(high_opp),
                )
            )
            remediations.append(
                "Rebalance comparative-advantage allocation for tasks: "
                f"{', '.join(sorted(high_opp))}"
            )

    # Axiom 5: Information-gain delegation floor (optional)
    if delegation_report is not None:
        checked += 1
        total_ig = float(delegation_report.get("total_information_gain_bits", 0.0))
        if delegation_report.get("decisions") and total_ig < min_information_gain:
            violations.append(
                AxiomViolation(
                    axiom_id="AX-05-ENTROPY-DELEGATION-FLOOR",
                    severity="LOW",
                    message=(
                        f"Total delegation information gain {total_ig:.3f} "
                        f"< {min_information_gain:.3f}"
                    ),
                    offending_entities=[],
                )
            )
            remediations.append(
                "Pair high-uncertainty tasks with higher-alignment capability profiles."
            )

    return AxiomReport(
        consistent=len(violations) == 0,
        checked_count=checked,
        violations=violations,
        remediations=remediations,
    )
