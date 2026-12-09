"""Ricardo Comparative-Advantage Opportunity-Cost Task Allocator (#112)."""

from __future__ import annotations

import math
from typing import Any

from .models import OpportunityAssignment


def allocate_opportunity_cost(
    tasks: list[str],
    costs: dict[str, dict[str, float]],
    *,
    max_tasks_per_agent: int | None = None,
) -> dict[str, Any]:
    """Allocate tasks minimizing Ricardo comparative-advantage opportunity cost.

    `costs[agent_id][task_id]` is the direct effort/cost for `agent_id` to complete `task_id`.
    For each `(agent, task)`, the agent's opportunity cost is:
    `cost(agent, task) - min_{other_task != task} cost(agent, other_task)` (or `0.0` if 1 task).
    """
    clean_tasks = sorted({str(t) for t in tasks if str(t)})
    clean_agents = sorted(costs.keys())
    if not clean_tasks or not clean_agents:
        return {
            "assignments": [],
            "total_direct_cost": 0.0,
            "total_opportunity_cost": 0.0,
        }

    cap = max_tasks_per_agent
    if cap is None:
        cap = max(1, math.ceil(len(clean_tasks) / len(clean_agents)))

    # Compute per-agent opportunity cost for each task
    opp_matrix: dict[str, dict[str, float]] = {}
    for agent in clean_agents:
        agent_costs = costs[agent]
        opp_matrix[agent] = {}
        for t in clean_tasks:
            c_t = float(agent_costs.get(t, 1e6))
            others = [float(agent_costs.get(o, 1e6)) for o in clean_tasks if o != t]
            best_alt = min(others) if others else c_t
            opp_matrix[agent][t] = c_t - best_alt

    # Rank candidate (agent, task) pairs by lowest opportunity cost, then lowest direct cost
    remaining_tasks = set(clean_tasks)
    agent_load: dict[str, int] = {a: 0 for a in clean_agents}
    assignments: list[OpportunityAssignment] = []

    while remaining_tasks:
        best_choice: tuple[float, float, str, str] | None = None
        for t in sorted(remaining_tasks):
            for a in clean_agents:
                if agent_load[a] >= cap:
                    continue
                direct = float(costs[a].get(t, 1e6))
                opp = opp_matrix[a][t]
                cand = (opp, direct, a, t)
                if best_choice is None or cand < best_choice:
                    best_choice = cand

        if best_choice is None:
            # Relax capacity if tasks exceed total capacity
            cap += 1
            continue

        opp, direct, chosen_agent, chosen_task = best_choice
        # Comparative advantage margin vs second-best available agent on this task
        peer_opps = sorted(
            opp_matrix[a][chosen_task] for a in clean_agents if a != chosen_agent
        )
        margin = (peer_opps[0] - opp) if peer_opps else 0.0

        assignments.append(
            OpportunityAssignment(
                task_id=chosen_task,
                assigned_agent=chosen_agent,
                direct_cost=round(direct, 6),
                opportunity_cost=round(opp, 6),
                comparative_advantage_margin=round(margin, 6),
            )
        )
        remaining_tasks.remove(chosen_task)
        agent_load[chosen_agent] += 1

    assignments.sort(key=lambda a: a.task_id)
    total_direct = sum(a.direct_cost for a in assignments)
    total_opp = sum(a.opportunity_cost for a in assignments)

    return {
        "assignments": [a.to_dict() for a in assignments],
        "total_direct_cost": round(total_direct, 6),
        "total_opportunity_cost": round(total_opp, 6),
    }
