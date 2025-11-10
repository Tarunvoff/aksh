from __future__ import annotations

from typing import Iterable, Sequence, Set

import networkx as nx
import pandas as pd
from pyvis.network import Network

from models import SimulationResult


PALETTE = {
    "background": "#F8F9FC",
    "inactive": "#D1D5DB",
    "active": "#6C63FF",
    "seed": "#FF6B6B",
    "edge": "#CBD5F5",
}


def build_network_html(
    graph: nx.Graph,
    active_nodes: Iterable[str | int] | None = None,
    seed_nodes: Sequence[str | int] | None = None,
    height: str = "520px",
    physics: bool = True,
    show_labels: bool = True,
) -> str:
    """Create a PyVis network visualization."""
    active_set: Set[str | int] = set(active_nodes or [])
    seed_set: Set[str | int] = set(seed_nodes or [])

    net = Network(
        height=height,
        width="100%",
        bgcolor=PALETTE["background"],
        font_color="#2D2F38",
        heading="",
    )
    net.barnes_hut()
    net.toggle_physics(physics)

    for node in graph.nodes():
        color = determine_node_color(node, active_set, seed_set)
        title_lines = [f"<b>Node:</b> {node}", f"<b>Degree:</b> {graph.degree(node)}"]
        if node in seed_set:
            title_lines.append("<b>Seed Node</b>")
        if node in active_set and node not in seed_set:
            title_lines.append("<b>Activated</b>")

        net.add_node(
            node,
            label=str(node) if show_labels else "",
            title="<br>".join(title_lines),
            color=color,
            shape="dot",
            size=18 if node in seed_set else 14,
        )

    for source, target in graph.edges():
        net.add_edge(source, target, color=PALETTE["edge"], width=2)

    return net.generate_html()


def determine_node_color(
    node: str | int,
    active_nodes: Set[str | int],
    seed_nodes: Set[str | int],
) -> str:
    if node in seed_nodes:
        return PALETTE["seed"]
    if node in active_nodes:
        return PALETTE["active"]
    return PALETTE["inactive"]


def build_activation_dataframe(result: SimulationResult) -> pd.DataFrame:
    """Convert simulation steps to a tidy pandas DataFrame."""
    records = []
    for step in result.steps:
        records.append(
            {
                "step": step.step,
                "activated_this_step": len(step.activated),
                "total_active": step.total_active,
            }
        )
    return pd.DataFrame.from_records(records)

