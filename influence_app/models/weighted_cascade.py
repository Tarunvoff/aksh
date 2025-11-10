from __future__ import annotations

import random
from typing import Sequence, Set

import networkx as nx

from .base import SimulationResult, SimulationStep


def run_weighted_cascade(
    graph: nx.Graph,
    seed_nodes: Sequence[str | int],
    max_steps: int = 50,
    random_state: int | None = None,
) -> SimulationResult:
    """Simulate the Weighted Cascade diffusion model."""
    rng = random.Random(random_state)
    activated: Set[str | int] = set(seed_nodes)
    frontier: Set[str | int] = set(seed_nodes)

    result = SimulationResult(model_name="Weighted Cascade", seed_nodes=seed_nodes)
    result.steps.append(
        SimulationStep(step=0, activated=list(frontier), total_active=len(activated))
    )

    step = 1
    while frontier and step <= max_steps:
        new_activations: Set[str | int] = set()
        for node in frontier:
            for neighbor in graph.neighbors(node):
                if neighbor in activated:
                    continue
                degree = graph.degree(neighbor)
                if degree == 0:
                    continue
                activation_prob = 1 / degree
                if rng.random() <= activation_prob:
                    new_activations.add(neighbor)

        if not new_activations:
            break

        activated.update(new_activations)
        frontier = new_activations
        result.steps.append(
            SimulationStep(
                step=step,
                activated=list(new_activations),
                total_active=len(activated),
            )
        )
        step += 1

    return result

