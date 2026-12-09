"""Example 1: Paine ecological keystone trophic-cascade simulation."""

from __future__ import annotations

import json

from keystone_org import KeystoneOrgEngine


def main() -> None:
    """Run trophic-cascade scan on a sample service/team dependency graph."""
    engine = KeystoneOrgEngine()
    nodes = [
        {"id": "identity-core", "footprint": 1.0},
        {"id": "billing-api", "footprint": 2.5},
        {"id": "checkout-ui", "footprint": 3.0},
        {"id": "analytics-worker", "footprint": 2.0},
    ]
    edges = [
        {"source": "billing-api", "target": "identity-core", "weight": 1.0},
        {"source": "checkout-ui", "target": "billing-api", "weight": 1.0},
        {"source": "analytics-worker", "target": "identity-core", "weight": 1.0},
    ]
    report = engine.trophic_scan(nodes=nodes, edges=edges)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
