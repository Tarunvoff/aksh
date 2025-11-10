from __future__ import annotations

import io
import random
from dataclasses import dataclass
from typing import Sequence

import networkx as nx
import pandas as pd


@dataclass
class GraphData:
    graph: nx.Graph
    seed_nodes: Sequence[str | int]


def generate_random_graph(
    num_nodes: int,
    edge_probability: float,
    seed_count: int,
    random_state: int | None = None,
    seed_strategy: str = "random",
) -> GraphData:
    """Generate an Erdős–Rényi graph and select seed nodes."""
    if edge_probability <= 0 or edge_probability > 1:
        raise ValueError("edge_probability must be in the range (0, 1].")

    graph = nx.erdos_renyi_graph(num_nodes, edge_probability, seed=random_state)
    if not nx.is_connected(graph):
        # Take the largest connected component to ensure propagation.
        largest_component = max(nx.connected_components(graph), key=len)
        graph = graph.subgraph(largest_component).copy()

    seeds = select_seed_nodes(
        graph,
        seed_count,
        strategy=seed_strategy,
        random_state=random_state,
    )
    return GraphData(graph=graph, seed_nodes=seeds)


def select_seed_nodes(
    graph: nx.Graph,
    seed_count: int,
    strategy: str = "random",
    random_state: int | None = None,
) -> list[str | int]:
    """Select seed nodes for diffusion."""
    if seed_count <= 0:
        return []

    rng = random.Random(random_state)
    nodes = list(graph.nodes())

    if not nodes:
        return []

    if strategy == "degree":
        sorted_nodes = sorted(nodes, key=lambda node: graph.degree(node), reverse=True)
        return sorted_nodes[: min(seed_count, len(sorted_nodes))]

    return rng.sample(nodes, k=min(seed_count, len(nodes)))


def load_graph_from_edge_list(
    file: io.BytesIO | io.StringIO, seed_count: int, seed_strategy: str = "random"
) -> GraphData:
    """Load graph from an uploaded CSV edge list."""
    df = pd.read_csv(file)
    expected_cols = {"source", "target"}
    if not expected_cols.issubset(df.columns):
        raise ValueError(f"Edge list must contain columns: {expected_cols}")

    graph = nx.from_pandas_edgelist(df, source="source", target="target")
    seeds = select_seed_nodes(graph, seed_count, strategy=seed_strategy)
    return GraphData(graph=graph, seed_nodes=seeds)

