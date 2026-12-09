"""keystone-org: Ecological keystone, weak-tie, entropy delegation, and axiom engine."""

from __future__ import annotations

from .axioms import check_axioms
from .bridges import analyze_weak_ties_and_gravity
from .delegate import kl_divergence, route_delegations, shannon_entropy
from .engine import KeystoneOrgEngine
from .models import (
    AxiomReport,
    AxiomViolation,
    BridgeScore,
    DelegationDecision,
    DependencyEdge,
    InteractionEdge,
    OpportunityAssignment,
    OrgNode,
)
from .opportunity import allocate_opportunity_cost
from .rust_core import find_worker_binary, simulate_trophic_cascade

__version__ = "1.0.0"

__all__ = [
    "AxiomReport",
    "AxiomViolation",
    "BridgeScore",
    "DelegationDecision",
    "DependencyEdge",
    "InteractionEdge",
    "KeystoneOrgEngine",
    "OpportunityAssignment",
    "OrgNode",
    "__version__",
    "allocate_opportunity_cost",
    "analyze_weak_ties_and_gravity",
    "check_axioms",
    "find_worker_binary",
    "kl_divergence",
    "route_delegations",
    "shannon_entropy",
    "simulate_trophic_cascade",
]
