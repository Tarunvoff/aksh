from __future__ import annotations

import random
from typing import Dict, Sequence, Set

import networkx as nx

from .base import SimulationResult, SimulationStep


def run_linear_threshold(
    graph: nx.Graph,
    seed_nodes: Sequence[str | int],
    thresholds: Dict[str | int, float] | None = None,
    randomize_thresholds: bool = True,
    default_threshold: float = 0.5,
    max_steps: int = 50,
    weight_attribute: str = "weight",
    random_state: int | None = None,
) -> SimulationResult:
    """Simulate the Linear Threshold model."""
    if default_threshold <= 0 or default_threshold > 1:
        raise ValueError("default_threshold must be in the range (0, 1].")

    rng = random.Random(random_state)

    # Prepare thresholds for each node.
    node_thresholds: Dict[str | int, float] = {}
    for node in graph.nodes():
        if thresholds and node in thresholds:
            node_thresholds[node] = thresholds[node]
        elif randomize_thresholds:
            node_thresholds[node] = rng.uniform(0.1, 1.0)
        else:
            node_thresholds[node] = default_threshold

    # Normalize incoming weights for each node if missing.
    weights: Dict[tuple[str | int, str | int], float] = {}
    for node in graph.nodes():
        neighbors = list(graph.neighbors(node))
        if not neighbors:
            continue
        total = 0.0
        for neighbor in neighbors:
            value = graph.get_edge_data(node, neighbor, {}).get(weight_attribute)
            if value is None:
                value = 1.0 / max(len(neighbors), 1)
            weights[(neighbor, node)] = value
            total += value

        if total > 1:
            # Renormalize so that incoming weights sum to 1.
            for neighbor in neighbors:
                key = (neighbor, node)
                weights[key] = weights[key] / total

    activated: Set[str | int] = set(seed_nodes)
    newly_activated: Set[str | int] = set(seed_nodes)

    result = SimulationResult(model_name="Linear Threshold", seed_nodes=seed_nodes)
    result.steps.append(
        SimulationStep(
            step=0,
            activated=list(newly_activated),
            total_active=len(activated),
        )
    )

    step = 1
    while newly_activated and step <= max_steps:
        next_activated: Set[str | int] = set()
        inactive_nodes = set(graph.nodes()) - activated

        for node in inactive_nodes:
            influence = 0.0
            for neighbor in graph.neighbors(node):
                if neighbor in activated:
                    influence += weights.get((neighbor, node), 0.0)
            if influence >= node_thresholds[node]:
                next_activated.add(node)

        if not next_activated:
            break

        activated.update(next_activated)
        newly_activated = next_activated
        result.steps.append(
            SimulationStep(
                step=step,
                activated=list(next_activated),
                total_active=len(activated),
            )
        )
        step += 1

    return result

