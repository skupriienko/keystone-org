"""Hex-framed subprocess bridge to the Pure Safe Rust `keystone-org-worker` binary."""

from __future__ import annotations

import json
import os
import shutil
import subprocess  # nosec B404
from pathlib import Path
from typing import Any


def find_worker_binary() -> Path | None:
    """Locate compiled `keystone-org-worker` binary if available."""
    env_bin = os.environ.get("KEYSTONE_ORG_WORKER_BIN")
    if env_bin:
        p = Path(env_bin)
        if p.is_file():
            return p

    repo_root = Path(__file__).resolve().parents[3]
    for profile in ("release", "debug"):
        candidate = repo_root / "rust" / "target" / profile / "keystone-org-worker"
        if candidate.is_file():
            return candidate

    which_bin = shutil.which("keystone-org-worker")
    if which_bin:
        return Path(which_bin)
    return None


def encode_hex_frame(payload: dict[str, Any]) -> str:
    """Encode a JSON-serializable payload as a single-line hex frame."""
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    return raw.encode("utf-8").hex()


def decode_hex_frame(line: str) -> dict[str, Any]:
    """Decode a single-line hex frame into a JSON dictionary."""
    raw = bytes.fromhex(line.strip()).decode("utf-8")
    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError("Worker response must be a JSON object")
    return parsed


def run_rust_worker(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    collapse_threshold: float = 0.5,
    keystone_threshold: float = 0.2,
    timeout_seconds: float = 10.0,
) -> list[dict[str, Any]] | None:
    """Run trophic cascade via the Rust worker binary; returns None if unavailable."""
    worker_bin = find_worker_binary()
    if worker_bin is None:
        return None

    frame = encode_hex_frame(
        {
            "collapse_threshold": float(collapse_threshold),
            "keystone_threshold": float(keystone_threshold),
            "nodes": nodes,
            "edges": edges,
        }
    )

    proc = subprocess.run(  # nosec B603
        [str(worker_bin), "--worker"],
        input=frame + "\n",
        text=True,
        capture_output=True,
        timeout=timeout_seconds,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return None

    first_line = proc.stdout.strip().splitlines()[0]
    resp = decode_hex_frame(first_line)
    if not resp.get("ok"):
        raise RuntimeError(f"Rust worker error: {resp.get('error', 'unknown')}")
    impacts = resp.get("impacts")
    if not isinstance(impacts, list):
        raise ValueError("Rust worker returned malformed impacts")
    return impacts
