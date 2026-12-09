"""Data models for keystone-org."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class OrgNode:
    """Actor, team, skill, or module in an organizational dependency graph."""

    id: str
    footprint: float = 1.0
    team: str = "default"
    mass: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class DependencyEdge:
    """Directed dependency: `source` depends on `target`."""

    source: str
    target: str
    weight: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class InteractionEdge:
    """Undirected collaboration/communication tie between `u` and `v`."""

    u: str
    v: str
    strength: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class BridgeScore:
    """Granovetter Weak-Tie, Burt Structural-Hole, and Gravity score for an actor/tie."""

    node_id: str
    team: str
    burt_constraint: float
    structural_hole_score: float
    cross_team_edges: int
    weak_tie_bridges: list[str] = field(default_factory=list)
    gravity_deficit: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class DelegationDecision:
    """Shannon/KL information-gain routing decision for a single task."""

    task_id: str
    assigned_agent: str
    task_entropy_bits: float
    conditional_entropy_bits: float
    information_gain_bits: float
    kl_divergence_bits: float
    efficiency_score: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class OpportunityAssignment:
    """Ricardo comparative-advantage task assignment."""

    task_id: str
    assigned_agent: str
    direct_cost: float
    opportunity_cost: float
    comparative_advantage_margin: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class AxiomViolation:
    """Single violated organizational axiom."""

    axiom_id: str
    severity: str
    message: str
    offending_entities: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class AxiomReport:
    """Consistency solver output across all organizational axioms."""

    consistent: bool
    checked_count: int
    violations: list[AxiomViolation] = field(default_factory=list)
    remediations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "consistent": self.consistent,
            "checked_count": self.checked_count,
            "violations": [v.to_dict() for v in self.violations],
            "remediations": list(self.remediations),
        }
