# Usage and Examples

## Python SDK

```python
from keystone_org import KeystoneOrgEngine

engine = KeystoneOrgEngine()
trophic = engine.trophic_scan(
    nodes=[
        {"id": "auth-core", "footprint": 1.0},
        {"id": "billing", "footprint": 3.0},
        {"id": "portal", "footprint": 4.0},
    ],
    edges=[
        {"source": "billing", "target": "auth-core", "weight": 1.0},
        {"source": "portal", "target": "billing", "weight": 1.0},
    ],
)
print(trophic["keystones"])
```

## CLI Commands

```bash
keystone-org keystone org.json
keystone-org bridges org.json
keystone-org delegate org.json
keystone-org axioms org.json
keystone-org mcp
```

## Runnable Examples
Run any script in `examples/` directly:

```bash
python examples/01_trophic_cascade_scan.py
python examples/02_bridges_and_gravity.py
python examples/03_delegation_opportunity_axioms.py
```
