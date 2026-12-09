"""Example 3: Entropy delegation, Ricardo opportunity cost, and axiomatic checks."""

from __future__ import annotations

import json

from keystone_org import KeystoneOrgEngine


def main() -> None:
    """Run full organizational analysis including delegation, allocation, and axioms."""
    engine = KeystoneOrgEngine()
    spec = {
        "nodes": [
            {"id": "lead-arch", "footprint": 2.0, "team": "core", "mass": 3.0},
            {"id": "sec-eng", "footprint": 1.5, "team": "security", "mass": 2.5},
            {"id": "app-dev", "footprint": 2.0, "team": "product", "mass": 2.0},
        ],
        "edges": [
            {"source": "app-dev", "target": "lead-arch", "weight": 0.6},
            {"source": "app-dev", "target": "sec-eng", "weight": 0.6},
        ],
        "interactions": [
            {"u": "lead-arch", "v": "sec-eng", "strength": 1.0},
            {"u": "sec-eng", "v": "app-dev", "strength": 0.4},
        ],
        "tasks": [
            {"id": "threat-model", "prior_uncertainty": {"sec": 0.5, "ops": 0.5}},
            {"id": "api-schema", "prior_uncertainty": {"arch": 0.6, "ui": 0.4}},
        ],
        "agents": [
            {
                "id": "sec-eng",
                "capability_profile": {"sec": 0.9, "ops": 0.1},
                "coordination_cost": 1.0,
            },
            {
                "id": "lead-arch",
                "capability_profile": {"arch": 0.85, "ui": 0.15},
                "coordination_cost": 1.0,
            },
        ],
        "opportunity_tasks": ["threat-model", "api-schema"],
        "costs": {
            "lead-arch": {"threat-model": 3.0, "api-schema": 1.0},
            "sec-eng": {"threat-model": 1.5, "api-schema": 4.0},
        },
    }
    report = engine.full_report(spec)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
