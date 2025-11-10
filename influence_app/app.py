from __future__ import annotations

import time
from typing import List

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from models import (
    SimulationResult,
    run_independent_cascade,
    run_linear_threshold,
    run_weighted_cascade,
)
from utils import build_activation_dataframe, build_network_html, generate_random_graph, load_graph_from_edge_list


def inject_custom_styles() -> None:
    st.markdown(
        """
        <style>
            :root {
                --primary-color: #6C63FF;
                --secondary-color: #4ECDC4;
                --accent-color: #FF6B6B;
                --background-color: #F8F9FC;
                --text-color: #2D2F38;
                --card-radius: 28px;
            }
            body, .stApp {
                background: var(--background-color);
                color: var(--text-color);
                font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
            }
            .hero-card {
                background: linear-gradient(135deg, rgba(108, 99, 255, 0.92), rgba(78, 205, 196, 0.9));
                padding: 2.5rem 3rem;
                border-radius: var(--card-radius);
                color: white;
                box-shadow: 0 18px 45px rgba(108, 99, 255, 0.18);
                margin-bottom: 2rem;
            }
            .hero-card h1 {
                font-size: 2.6rem;
                margin-bottom: 0.5rem;
            }
            .hero-card p {
                font-size: 1.1rem;
                opacity: 0.92;
            }
            .metric-card {
                background: white;
                border-radius: var(--card-radius);
                padding: 1.5rem;
                box-shadow: 0 16px 35px rgba(17, 24, 39, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.35);
            }
            .stButton>button {
                background: linear-gradient(135deg, var(--primary-color), var(--accent-color));
                color: white;
                font-weight: 600;
                border-radius: 999px;
                border: none;
                padding: 0.75rem 1.5rem;
                box-shadow: 0 12px 25px rgba(108, 99, 255, 0.28);
            }
            .stButton>button:hover {
                background: linear-gradient(135deg, var(--accent-color), var(--primary-color));
                box-shadow: 0 15px 30px rgba(108, 99, 255, 0.34);
            }
            .sidebar .sidebar-content {
                background: white;
            }
            .css-1d391kg {
                padding: 2rem;
            }
            .stSlider > div > div > div > div {
                background: linear-gradient(90deg, var(--primary-color), var(--accent-color));
            }
            .animation-log {
                font-size: 1rem;
                margin-top: 1rem;
                color: var(--text-color);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Influence Propagation Simulator",
        page_icon="🌐",
        layout="wide",
    )
    inject_custom_styles()

    if "simulation_result" not in st.session_state:
        st.session_state["simulation_result"] = None
    if "graph" not in st.session_state:
        st.session_state["graph"] = None
    if "seed_nodes" not in st.session_state:
        st.session_state["seed_nodes"] = []
    if "should_playback" not in st.session_state:
        st.session_state["should_playback"] = False

    with st.sidebar:
        st.title("📊 Influence Propagation Settings")
        uploaded_file = st.file_uploader(
            "Upload Edge List (CSV)",
            type=["csv"],
            help="CSV must include columns: source, target",
        )

        num_nodes = st.slider("Number of Nodes", 10, 200, 40, step=5)
        edge_prob = st.slider("Edge Probability", 0.1, 1.0, 0.2, step=0.05)
        seed_count = st.slider("Seed Count", 1, 10, 3)

        seed_strategy_label = st.selectbox(
            "Seed Selection Strategy",
            options=["Random", "High Degree"],
            index=0,
        )
        seed_strategy = "degree" if seed_strategy_label == "High Degree" else "random"

        model_choice = st.selectbox(
            "Select Diffusion Model",
            options=[
                "Independent Cascade",
                "Linear Threshold",
                "Weighted Cascade",
            ],
        )

        activation_prob = st.slider(
            "Activation Probability (IC)",
            0.1,
            1.0,
            0.3,
            step=0.05,
            help="Probability an activated node influences a neighbor (Independent Cascade only).",
        )

        threshold_randomness = st.checkbox(
            "Randomize Thresholds (LT)", value=True, help="Applies to Linear Threshold model."
        )
        default_threshold = st.slider(
            "Default Threshold (LT)",
            0.1,
            1.0,
            0.5,
            step=0.05,
            help="Used when threshold randomness is disabled.",
        )
        animation_speed = st.slider(
            "Animation Speed (seconds per step)",
            0.1,
            1.5,
            0.6,
            step=0.1,
        )
        random_seed = st.number_input(
            "Random Seed",
            min_value=0,
            max_value=10_000,
            value=42,
            help="Ensures reproducible simulations.",
        )

        run_button = st.button("🚀 Run Simulation", use_container_width=True)
        replay_button = st.button("🔁 Replay Simulation", use_container_width=True)

    st.markdown(
        """
        <div class="hero-card">
            <h1>🎯 Influence Propagation Simulator</h1>
            <p>Watch ideas, trends, and innovations cascade through networks using classic diffusion models.
               Generate custom graphs, pick your seeds, and play the spread step-by-step.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if run_button:
        try:
            if uploaded_file is not None:
                graph_data = load_graph_from_edge_list(
                    uploaded_file, seed_count, seed_strategy=seed_strategy
                )
            else:
                graph_data = generate_random_graph(
                    num_nodes=num_nodes,
                    edge_probability=edge_prob,
                    seed_count=seed_count,
                    random_state=int(random_seed),
                    seed_strategy=seed_strategy,
                )

            simulation_result = run_model(
                model_choice=model_choice,
                graph=graph_data.graph,
                seed_nodes=graph_data.seed_nodes,
                activation_prob=activation_prob,
                threshold_randomness=threshold_randomness,
                default_threshold=default_threshold,
                random_state=int(random_seed),
            )

            st.session_state["simulation_result"] = simulation_result
            st.session_state["graph"] = graph_data.graph
            st.session_state["seed_nodes"] = graph_data.seed_nodes
            st.session_state["should_playback"] = True

        except Exception as error:  # noqa: BLE001
            st.session_state["should_playback"] = False
            st.error(f"Simulation failed: {error}")

    if replay_button and st.session_state.get("simulation_result"):
        st.session_state["should_playback"] = True

    graph_container = st.container()
    graph_placeholder = graph_container.empty()
    animation_placeholder = st.empty()

    result: SimulationResult | None = st.session_state.get("simulation_result")
    graph: nx.Graph | None = st.session_state.get("graph")
    seeds = st.session_state.get("seed_nodes", [])

    if result and graph:
        if st.session_state.get("should_playback"):
            play_animation(
                graph_placeholder=graph_placeholder,
                animation_placeholder=animation_placeholder,
                graph=graph,
                seeds=seeds,
                result=result,
                animation_speed=animation_speed,
            )
            st.session_state["should_playback"] = False
        else:
            render_static_graph(graph_placeholder, graph, seeds, result)

        render_insights(result, graph.number_of_nodes())
        render_timeseries_chart(result)
        render_download_controls(result)
    else:
        st.info("Configure parameters in the sidebar and run the simulation to begin.")


def run_model(
    model_choice: str,
    graph: nx.Graph,
    seed_nodes: List[str | int],
    activation_prob: float,
    threshold_randomness: bool,
    default_threshold: float,
    random_state: int,
) -> SimulationResult:
    if model_choice == "Independent Cascade":
        return run_independent_cascade(
            graph=graph,
            seed_nodes=seed_nodes,
            activation_prob=activation_prob,
            random_state=random_state,
        )
    if model_choice == "Linear Threshold":
        return run_linear_threshold(
            graph=graph,
            seed_nodes=seed_nodes,
            randomize_thresholds=threshold_randomness,
            default_threshold=default_threshold,
            random_state=random_state,
        )
    if model_choice == "Weighted Cascade":
        return run_weighted_cascade(
            graph=graph,
            seed_nodes=seed_nodes,
            random_state=random_state,
        )
    raise ValueError(f"Unsupported model: {model_choice}")


def play_animation(
    graph_placeholder,
    animation_placeholder,
    graph: nx.Graph,
    seeds: List[str | int],
    result: SimulationResult,
    animation_speed: float,
) -> None:
    active_nodes: set[str | int] = set()
    for step in result.steps:
        active_nodes.update(step.activated)
        html = build_network_html(
            graph=graph,
            active_nodes=active_nodes,
            seed_nodes=seeds,
        )
        with graph_placeholder.container():
            st.components.v1.html(html, height=550, scrolling=True)
        animation_placeholder.markdown(
            f"""
            <div class="metric-card animation-log">
                <strong>Step {step.step}</strong> — Activated {len(step.activated)} node(s). Total active: {step.total_active}
            </div>
            """,
            unsafe_allow_html=True,
        )
        time.sleep(animation_speed)


def render_static_graph(placeholder, graph: nx.Graph, seeds: List[str | int], result: SimulationResult) -> None:
    active_nodes = set()
    for step in result.steps:
        active_nodes.update(step.activated)
    html = build_network_html(
        graph=graph,
        active_nodes=active_nodes,
        seed_nodes=seeds,
    )
    with placeholder.container():
        st.components.v1.html(html, height=550, scrolling=True)


def render_insights(result: SimulationResult, total_nodes: int) -> None:
    total_activated = result.total_activated
    spread_percentage = (total_activated / total_nodes) * 100 if total_nodes else 0
    duration = result.steps[-1].step if result.steps else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Model", result.model_name)
    with col2:
        st.metric("Total Activated", f"{total_activated} / {total_nodes}")
    with col3:
        st.metric("Spread Duration", f"{duration} steps")

    st.markdown(
        f"""
        <div class="metric-card" style="margin-top:1.5rem;">
            <h3>📊 Spread Summary</h3>
            <p><strong>Seed Nodes:</strong> {', '.join(map(str, result.seed_nodes))}</p>
            <p><strong>Activation Coverage:</strong> {spread_percentage:.1f}% of the network</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_timeseries_chart(result: SimulationResult) -> None:
    df = build_activation_dataframe(result)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["step"],
            y=df["total_active"],
            mode="lines+markers",
            line=dict(color="#6C63FF", width=4),
            marker=dict(size=10, color="#FF6B6B"),
            name="Active nodes",
        )
    )
    fig.add_trace(
        go.Bar(
            x=df["step"],
            y=df["activated_this_step"],
            name="Activated this step",
            marker_color="#4ECDC4",
            opacity=0.6,
        )
    )
    fig.update_layout(
        title="📈 Active Nodes vs Time",
        xaxis_title="Time Step",
        yaxis_title="Number of Active Nodes",
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        bargap=0.2,
    )
    st.plotly_chart(fig, use_container_width=True)


def render_download_controls(result: SimulationResult) -> None:
    df = build_activation_dataframe(result)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Simulation Data",
        data=csv,
        file_name="influence_simulation.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()

