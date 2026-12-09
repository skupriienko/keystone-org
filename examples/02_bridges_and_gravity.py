"""Example 2: Granovetter weak-tie bridges, Burt structural holes, and Organizational Gravity."""

from __future__ import annotations

import json

from keystone_org import KeystoneOrgEngine


def main() -> None:
    """Analyze cross-team weak ties and communication gravity deficits."""
    engine = KeystoneOrgEngine()
    nodes = [
        {"id": "alice", "team": "platform", "mass": 3.0},
        {"id": "bob", "team": "platform", "mass": 2.0},
        {"id": "carol", "team": "product", "mass": 3.0},
        {"id": "dave", "team": "product", "mass": 2.0},
    ]
    interactions = [
        {"u": "alice", "v": "bob", "strength": 5.0},
        {"u": "carol", "v": "dave", "strength": 4.0},
        {"u": "bob", "v": "carol", "strength": 0.6},
    ]
    report = engine.weak_ties(nodes=nodes, interactions=interactions)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
