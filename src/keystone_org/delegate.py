"""Shannon/KL Information-Gain Entropy Delegation Router (#77)."""

from __future__ import annotations

import math
from typing import Any

from .models import DelegationDecision


def _normalize_dist(raw: list[float] | dict[str, float], keys: list[str]) -> list[float]:
    eps = 1e-9
    if isinstance(raw, dict):
        vals = [max(eps, float(raw.get(k, eps))) for k in keys]
    else:
        vals = [max(eps, float(v)) for v in raw]
        if len(vals) < len(keys):
            vals.extend([eps] * (len(keys) - len(vals)))
        vals = vals[: len(keys)]
    total = sum(vals)
    if total <= 0.0 or not math.isfinite(total):
        n = max(1, len(vals))
        return [1.0 / n] * n
    return [v / total for v in vals]


def shannon_entropy(probs: list[float]) -> float:
    """Compute Shannon entropy in bits."""
    total = 0.0
    for p in probs:
        if p > 0.0:
            total -= p * math.log2(p)
    return max(0.0, total)


def kl_divergence(p: list[float], q: list[float]) -> float:
    """Compute Kullback-Leibler divergence `D_KL(P || Q)` in bits."""
    eps = 1e-9
    total = 0.0
    for pi, qi in zip(p, q, strict=False):
        p_safe = max(eps, pi)
        q_safe = max(eps, qi)
        total += p_safe * math.log2(p_safe / q_safe)
    return max(0.0, total)


def route_delegations(
    tasks: list[dict[str, Any]],
    agents: list[dict[str, Any]],
) -> dict[str, Any]:
    """Route tasks to agents maximizing information gain per coordination cost.

    Each task has `id`, `prior_uncertainty` (distribution over outcomes/domains),
    and optional `complexity` (float > 0).
    Each agent has `id`, `capability_profile` (posterior reliability distribution),
    and optional `coordination_cost` (float > 0).
    """
    if not tasks or not agents:
        return {"decisions": [], "total_information_gain_bits": 0.0}

    # Collect union of outcome/domain keys if dicts are used
    domain_keys: list[str] = []
    key_set: set[str] = set()
    max_len = 2
    for t in tasks:
        prior = t.get("prior_uncertainty", [0.5, 0.5])
        if isinstance(prior, dict):
            for k in prior:
                if k not in key_set:
                    key_set.add(str(k))
                    domain_keys.append(str(k))
        elif isinstance(prior, list):
            max_len = max(max_len, len(prior))
    for a in agents:
        cap = a.get("capability_profile", [0.5, 0.5])
        if isinstance(cap, dict):
            for k in cap:
                if k not in key_set:
                    key_set.add(str(k))
                    domain_keys.append(str(k))
        elif isinstance(cap, list):
            max_len = max(max_len, len(cap))

    if not domain_keys:
        domain_keys = [f"d{i}" for i in range(max_len)]

    decisions: list[DelegationDecision] = []
    total_ig = 0.0

    for task in sorted(tasks, key=lambda x: str(x.get("id", ""))):
        tid = str(task.get("id", ""))
        if not tid:
            continue
        prior_raw = task.get("prior_uncertainty", [0.5, 0.5])
        prior = _normalize_dist(prior_raw, domain_keys)
        h_prior = shannon_entropy(prior)

        best_decision: DelegationDecision | None = None
        for agent in sorted(agents, key=lambda x: str(x.get("id", ""))):
            aid = str(agent.get("id", ""))
            if not aid:
                continue
            cap_raw = agent.get("capability_profile", [0.5, 0.5])
            cap = _normalize_dist(cap_raw, domain_keys)
            coord_cost = max(0.1, float(agent.get("coordination_cost", 1.0)))

            # Posterior uncertainty after conditioning on agent capability alignment
            combined = [p * c for p, c in zip(prior, cap, strict=False)]
            c_sum = sum(combined)
            posterior = [x / c_sum for x in combined] if c_sum > 0.0 else list(prior)

            h_post = shannon_entropy(posterior)
            ig = max(0.0, h_prior - h_post)
            kl = kl_divergence(posterior, prior)
            efficiency = (ig + 0.5 * kl) / coord_cost

            cand = DelegationDecision(
                task_id=tid,
                assigned_agent=aid,
                task_entropy_bits=round(h_prior, 6),
                conditional_entropy_bits=round(h_post, 6),
                information_gain_bits=round(ig, 6),
                kl_divergence_bits=round(kl, 6),
                efficiency_score=round(efficiency, 6),
            )
            if best_decision is None or (
                cand.efficiency_score,
                cand.information_gain_bits,
                cand.assigned_agent,
            ) > (
                best_decision.efficiency_score,
                best_decision.information_gain_bits,
                best_decision.assigned_agent,
            ):
                best_decision = cand

        if best_decision is not None:
            decisions.append(best_decision)
            total_ig += best_decision.information_gain_bits

    return {
        "decisions": [d.to_dict() for d in decisions],
        "total_information_gain_bits": round(total_ig, 6),
    }
