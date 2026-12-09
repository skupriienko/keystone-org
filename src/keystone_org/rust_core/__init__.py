"""Safe Rust core bridge with automatic 1:1 Python fallback."""

from __future__ import annotations

from typing import Any

from .fallback import simulate_trophic_cascade_py
from .worker import find_worker_binary, run_rust_worker

__all__ = [
    "find_worker_binary",
    "simulate_trophic_cascade",
    "simulate_trophic_cascade_py",
]


def simulate_trophic_cascade(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    collapse_threshold: float = 0.5,
    keystone_threshold: float = 0.2,
    prefer_rust: bool = True,
) -> tuple[list[dict[str, Any]], str]:
    """Run Paine trophic-cascade simulation via Rust worker or Python fallback.

    Returns `(impacts, backend_used)` where `backend_used` is `"rust"` or `"python"`.
    """
    if prefer_rust:
        rust_out = run_rust_worker(
            nodes=nodes,
            edges=edges,
            collapse_threshold=collapse_threshold,
            keystone_threshold=keystone_threshold,
        )
        if rust_out is not None:
            return rust_out, "rust"

    py_out = simulate_trophic_cascade_py(
        nodes=nodes,
        edges=edges,
        collapse_threshold=collapse_threshold,
        keystone_threshold=keystone_threshold,
    )
    return py_out, "python"
