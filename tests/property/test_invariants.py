"""Hypothesis property-based tests for Rust/Python parity and invariants."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from keystone_org.bridges import analyze_weak_ties_and_gravity
from keystone_org.delegate import kl_divergence, shannon_entropy
from keystone_org.opportunity import allocate_opportunity_cost
from keystone_org.rust_core import simulate_trophic_cascade


@given(
    n_nodes=st.integers(min_value=1, max_value=8),
    edge_pairs=st.lists(
        st.tuples(
            st.integers(0, 7),
            st.integers(0, 7),
            st.floats(min_value=0.1, max_value=5.0, allow_nan=False, allow_infinity=False),
        ),
        max_size=16,
    ),
    threshold=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=25, deadline=None)
def test_rust_python_parity_property(
    n_nodes: int,
    edge_pairs: list[tuple[int, int, float]],
    threshold: float,
) -> None:
    nodes = [{"id": f"n{i}", "footprint": float(i + 1)} for i in range(n_nodes)]
    edges = [
        {"source": f"n{u % n_nodes}", "target": f"n{v % n_nodes}", "weight": w}
        for u, v, w in edge_pairs
    ]
    rust_out, r_back = simulate_trophic_cascade(
        nodes, edges, collapse_threshold=threshold, prefer_rust=True
    )
    py_out, p_back = simulate_trophic_cascade(
        nodes, edges, collapse_threshold=threshold, prefer_rust=False
    )
    assert r_back == "rust"
    assert p_back == "python"
    assert len(rust_out) == len(py_out) == n_nodes
    for r_row, p_row in zip(rust_out, py_out, strict=True):
        assert r_row["node_id"] == p_row["node_id"]
        assert r_row["total_collapsed"] == p_row["total_collapsed"]
        assert r_row["collapsed_nodes"] == p_row["collapsed_nodes"]
        assert abs(r_row["collapse_ratio"] - p_row["collapse_ratio"]) < 1e-8
        assert abs(r_row["keystone_index"] - p_row["keystone_index"]) < 1e-8


@given(
    weights=st.lists(
        st.floats(min_value=0.01, max_value=10.0, allow_nan=False, allow_infinity=False),
        min_size=2,
        max_size=6,
    )
)
@settings(max_examples=25)
def test_entropy_and_kl_non_negative(weights: list[float]) -> None:
    total = sum(weights)
    probs = [w / total for w in weights]
    uniform = [1.0 / len(probs)] * len(probs)
    assert shannon_entropy(probs) >= 0.0
    assert kl_divergence(probs, uniform) >= 0.0


@given(
    c11=st.floats(min_value=0.5, max_value=10.0, allow_nan=False, allow_infinity=False),
    c12=st.floats(min_value=0.5, max_value=10.0, allow_nan=False, allow_infinity=False),
    c21=st.floats(min_value=0.5, max_value=10.0, allow_nan=False, allow_infinity=False),
    c22=st.floats(min_value=0.5, max_value=10.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=25)
def test_opportunity_allocation_assigns_all_tasks(
    c11: float, c12: float, c21: float, c22: float
) -> None:
    res = allocate_opportunity_cost(
        tasks=["t1", "t2"],
        costs={"a1": {"t1": c11, "t2": c12}, "a2": {"t1": c21, "t2": c22}},
    )
    assert {a["task_id"] for a in res["assignments"]} == {"t1", "t2"}
    br = analyze_weak_ties_and_gravity([{"id": "a1"}], [])
    assert br["summary"]["mean_gravity_deficit"] >= 0.0
