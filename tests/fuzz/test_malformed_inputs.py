"""Fuzz tests for malformed, degenerate, and boundary inputs."""

from __future__ import annotations

import contextlib
import io
import math

from hypothesis import given, settings
from hypothesis import strategies as st

from keystone_org.bridges import analyze_weak_ties_and_gravity
from keystone_org.delegate import route_delegations
from keystone_org.mcp_server import handle_jsonrpc_message, serve_stdio
from keystone_org.rust_core.fallback import simulate_trophic_cascade_py
from keystone_org.rust_core.worker import decode_hex_frame


@given(
    bad_float=st.one_of(
        st.just(float("nan")),
        st.just(float("inf")),
        st.just(float("-inf")),
        st.floats(min_value=-100.0, max_value=100.0),
    )
)
@settings(max_examples=25)
def test_fuzz_non_finite_weights_and_footprints(bad_float: float) -> None:
    nodes = [{"id": "a", "footprint": bad_float}, {"id": "b", "footprint": 1.0}]
    edges = [
        {"source": "b", "target": "a", "weight": bad_float},
        {"source": "a", "target": "a", "weight": 1.0},
    ]
    out = simulate_trophic_cascade_py(nodes, edges)
    assert len(out) == 2
    for row in out:
        assert math.isfinite(row["footprint"])
        assert math.isfinite(row["keystone_index"])

    br = analyze_weak_ties_and_gravity(nodes, [{"u": "a", "v": "b", "strength": bad_float}])
    assert br["summary"]["actor_count"] == 2


@given(garbage=st.text(max_size=64))
@settings(max_examples=25)
def test_fuzz_mcp_and_hex_decoder(garbage: str) -> None:
    buf = io.StringIO(garbage + "\n")
    out = io.StringIO()
    assert serve_stdio(stdin=buf, stdout=out) == 0

    resp = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 1, "method": garbage})
    assert resp is not None

    with contextlib.suppress(ValueError):
        decode_hex_frame(garbage)

    assert route_delegations([], [])["decisions"] == []
