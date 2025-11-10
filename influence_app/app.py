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


def get_model_description(model_name: str) -> str:
    """Return a description of the selected diffusion model."""
    descriptions = {
        "Independent Cascade": "Each activated node gets <strong>one chance</strong> to activate each neighbor with a fixed probability. Models viral marketing and disease spread.",
        "Linear Threshold": "Nodes activate when the <strong>fraction of active neighbors</strong> exceeds their threshold. Models peer pressure and social movements.",
        "Weighted Cascade": "Similar to IC but edge weights are <strong>inversely proportional to in-degree</strong>. Popular nodes are harder to influence.",
    }
    return descriptions.get(model_name, "")


def render_legend() -> None:
    """Render a visual legend explaining node colors."""
    st.markdown(
        """
        <div class="legend-box">
            <h3 style="margin-top: 0; color: #6C63FF; font-size: 1.1rem; font-weight: 600;">🎨 Network Legend</h3>
            <div class="legend-item">
                <div class="legend-color" style="background: #FF6B6B;"></div>
                <span class="legend-label"><strong>Seed Nodes</strong> - Initial influencers (starting points)</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #6C63FF;"></div>
                <span class="legend-label"><strong>Activated Nodes</strong> - Successfully influenced</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #D1D5DB;"></div>
                <span class="legend-label"><strong>Inactive Nodes</strong> - Not yet influenced</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_model_info(model_name: str) -> None:
    """Render information about the selected model."""
    description = get_model_description(model_name)
    if description:
        st.markdown(
            f"""
            <div class="info-card">
                <h3>📚 About {model_name}</h3>
                <p>{description}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def inject_custom_styles() -> None:
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
            
            :root {
                --primary-color: #6C63FF;
                --secondary-color: #4ECDC4;
                --accent-color: #FF6B6B;
                --success-color: #10B981;
                --warning-color: #F59E0B;
                --background-color: #F8F9FC;
                --text-color: #2D2F38;
                --text-muted: #6B7280;
                --card-radius: 20px;
                --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.04);
                --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.08);
                --shadow-lg: 0 16px 48px rgba(0, 0, 0, 0.12);
            }
            
            body, .stApp {
                background: linear-gradient(135deg, #F8F9FC 0%, #E8EAF6 100%);
                color: var(--text-color);
                font-family: 'Inter', 'Segoe UI', sans-serif;
            }
            
            /* Hero Section */
            .hero-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 3rem 3.5rem;
                border-radius: var(--card-radius);
                color: white;
                box-shadow: var(--shadow-lg);
                margin-bottom: 2.5rem;
                position: relative;
                overflow: hidden;
            }
            .hero-card::before {
                content: '';
                position: absolute;
                top: -50%;
                right: -20%;
                width: 400px;
                height: 400px;
                background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
                border-radius: 50%;
            }
            .hero-card h1 {
                font-size: 3rem;
                font-weight: 700;
                margin-bottom: 0.8rem;
                text-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            .hero-card p {
                font-size: 1.15rem;
                opacity: 0.95;
                line-height: 1.6;
                font-weight: 400;
            }
            
            /* Info Cards */
            .info-card {
                background: white;
                border-radius: var(--card-radius);
                padding: 1.8rem;
                box-shadow: var(--shadow-md);
                border-left: 4px solid var(--primary-color);
                margin-bottom: 1.5rem;
                transition: transform 0.2s, box-shadow 0.2s;
            }
            .info-card:hover {
                transform: translateY(-4px);
                box-shadow: var(--shadow-lg);
            }
            .info-card h3 {
                color: var(--primary-color);
                font-size: 1.3rem;
                font-weight: 600;
                margin-bottom: 0.8rem;
            }
            .info-card p {
                color: var(--text-muted);
                font-size: 0.95rem;
                line-height: 1.6;
                margin: 0;
            }
            
            /* Metric Cards */
            .metric-card {
                background: white;
                border-radius: var(--card-radius);
                padding: 2rem;
                box-shadow: var(--shadow-md);
                border: 2px solid transparent;
                transition: all 0.3s ease;
            }
            .metric-card:hover {
                border-color: var(--primary-color);
                transform: translateY(-2px);
            }
            
            /* Enhanced Metrics */
            .stMetric {
                background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
                padding: 1.5rem;
                border-radius: 16px;
                box-shadow: var(--shadow-sm);
                border: 1px solid rgba(108, 99, 255, 0.1);
            }
            .stMetric label {
                color: var(--text-muted) !important;
                font-weight: 600 !important;
                font-size: 0.85rem !important;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            .stMetric [data-testid="stMetricValue"] {
                color: var(--primary-color) !important;
                font-size: 2rem !important;
                font-weight: 700 !important;
            }
            
            /* Buttons */
            .stButton>button {
                background: linear-gradient(135deg, var(--primary-color), var(--accent-color));
                color: white;
                font-weight: 600;
                border-radius: 12px;
                border: none;
                padding: 0.85rem 2rem;
                box-shadow: 0 8px 20px rgba(108, 99, 255, 0.3);
                transition: all 0.3s ease;
                font-size: 1rem;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            .stButton>button:hover {
                background: linear-gradient(135deg, var(--accent-color), var(--primary-color));
                box-shadow: 0 12px 28px rgba(108, 99, 255, 0.4);
                transform: translateY(-2px);
            }
            .stButton>button:active {
                transform: translateY(0);
            }
            
            /* Sidebar Styling */
            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, #ffffff 0%, #f8f9ff 100%);
                border-right: 1px solid rgba(108, 99, 255, 0.1);
            }
            [data-testid="stSidebar"] h1 {
                color: var(--primary-color);
                font-weight: 700;
                font-size: 1.5rem;
            }
            
            /* Sliders */
            .stSlider {
                padding: 1rem 0;
            }
            .stSlider > div > div > div > div {
                background: linear-gradient(90deg, var(--primary-color), var(--accent-color));
            }
            .stSlider label {
                font-weight: 600 !important;
                color: var(--text-color) !important;
                font-size: 0.95rem !important;
            }
            
            /* Animation Log */
            .animation-log {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 1.5rem 2rem;
                border-radius: 16px;
                font-size: 1.1rem;
                font-weight: 500;
                box-shadow: var(--shadow-md);
                margin-top: 1.5rem;
                border-left: 5px solid var(--accent-color);
            }
            .animation-log strong {
                font-weight: 700;
                font-size: 1.2rem;
            }
            
            /* Progress Indicator */
            .progress-bar {
                background: linear-gradient(90deg, var(--primary-color), var(--secondary-color));
                height: 6px;
                border-radius: 10px;
                margin: 1rem 0;
                box-shadow: 0 2px 8px rgba(108, 99, 255, 0.3);
            }
            
            /* Legend Box */
            .legend-box {
                background: white;
                border-radius: 16px;
                padding: 1.5rem;
                box-shadow: var(--shadow-md);
                margin: 1.5rem 0;
                border: 2px solid rgba(108, 99, 255, 0.1);
            }
            .legend-item {
                display: flex;
                align-items: center;
                margin: 0.8rem 0;
                font-size: 0.95rem;
            }
            .legend-color {
                width: 24px;
                height: 24px;
                border-radius: 50%;
                margin-right: 12px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            }
            .legend-label {
                font-weight: 500;
                color: var(--text-color);
            }
            
            /* File Uploader */
            [data-testid="stFileUploader"] {
                background: white;
                border-radius: 12px;
                padding: 1rem;
                border: 2px dashed rgba(108, 99, 255, 0.3);
            }
            
            /* Select Box */
            .stSelectbox label {
                font-weight: 600 !important;
                color: var(--text-color) !important;
            }
            
            /* Download Button */
            .stDownloadButton>button {
                background: linear-gradient(135deg, var(--success-color), var(--secondary-color));
                color: white;
                font-weight: 600;
                border-radius: 12px;
                padding: 0.85rem 2rem;
                box-shadow: 0 8px 20px rgba(16, 185, 129, 0.3);
            }
            .stDownloadButton>button:hover {
                box-shadow: 0 12px 28px rgba(16, 185, 129, 0.4);
                transform: translateY(-2px);
            }
            
            /* Info/Warning Boxes */
            .stInfo, .stWarning, .stSuccess {
                border-radius: 12px;
                border-left-width: 5px;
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
        
        # Network Configuration Section
        st.markdown("### 🌐 Network Configuration")
        uploaded_file = st.file_uploader(
            "📁 Upload Edge List (CSV)",
            type=["csv"],
            help="CSV must include columns: source, target",
        )
        
        st.markdown("---")
        num_nodes = st.slider("🔢 Number of Nodes", 10, 200, 40, step=5)
        edge_prob = st.slider("🔗 Edge Probability", 0.1, 1.0, 0.2, step=0.05)
        
        # Seed Configuration Section
        st.markdown("### 🌱 Seed Configuration")
        seed_count = st.slider("📍 Seed Count", 1, 10, 3)
        seed_strategy_label = st.selectbox(
            "🎯 Seed Selection Strategy",
            options=["Random", "High Degree"],
            index=0,
        )
        seed_strategy = "degree" if seed_strategy_label == "High Degree" else "random"

        # Model Selection Section
        st.markdown("### 🧠 Diffusion Model")
        model_choice = st.selectbox(
            "📊 Select Model",
            options=[
                "Independent Cascade",
                "Linear Threshold",
                "Weighted Cascade",
            ],
        )

        # Model Parameters Section
        st.markdown("### ⚙️ Model Parameters")
        activation_prob = st.slider(
            "💫 Activation Probability (IC)",
            0.1,
            1.0,
            0.3,
            step=0.05,
            help="Probability an activated node influences a neighbor (Independent Cascade only).",
        )

        threshold_randomness = st.checkbox(
            "🎲 Randomize Thresholds (LT)", value=True, help="Applies to Linear Threshold model."
        )
        default_threshold = st.slider(
            "📏 Default Threshold (LT)",
            0.1,
            1.0,
            0.5,
            step=0.05,
            help="Used when threshold randomness is disabled.",
        )
        
        # Simulation Settings Section
        st.markdown("### 🎬 Simulation Settings")
        animation_speed = st.slider(
            "⏱️ Animation Speed (sec/step)",
            0.1,
            1.5,
            0.6,
            step=0.1,
        )
        random_seed = st.number_input(
            "🎲 Random Seed",
            min_value=0,
            max_value=10_000,
            value=42,
            help="Ensures reproducible simulations.",
        )

        st.markdown("---")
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

    result: SimulationResult | None = st.session_state.get("simulation_result")
    graph: nx.Graph | None = st.session_state.get("graph")
    seeds = st.session_state.get("seed_nodes", [])

    if result and graph:
        # Show model information
        render_model_info(result.model_name)
        
        # Create two columns for graph and legend
        col_graph, col_legend = st.columns([3, 1])
        
        with col_graph:
            graph_container = st.container()
            graph_placeholder = graph_container.empty()
            animation_placeholder = st.empty()
            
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
        
        with col_legend:
            render_legend()
            
            # Add network statistics
            st.markdown(
                f"""
                <div class="info-card" style="margin-top: 1.5rem;">
                    <h3 style="margin-top: 0; color: #6C63FF; font-size: 1.1rem; font-weight: 600;">📊 Network Stats</h3>
                    <p style="margin: 0.5rem 0;"><strong>Nodes:</strong> {graph.number_of_nodes()}</p>
                    <p style="margin: 0.5rem 0;"><strong>Edges:</strong> {graph.number_of_edges()}</p>
                    <p style="margin: 0.5rem 0;"><strong>Avg Degree:</strong> {sum(dict(graph.degree()).values()) / graph.number_of_nodes():.2f}</p>
                    <p style="margin: 0.5rem 0;"><strong>Density:</strong> {nx.density(graph):.3f}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        render_insights(result, graph.number_of_nodes())
        render_timeseries_chart(result)
        render_download_controls(result)
    else:
        # Show welcome message with model info
        st.markdown(
            """
            <div class="info-card">
                <h3>👋 Welcome to the Influence Propagation Simulator!</h3>
                <p>Get started by configuring the parameters in the sidebar and clicking <strong>Run Simulation</strong>.</p>
                <p style="margin-top: 1rem;"><strong>Quick Tips:</strong></p>
                <ul style="color: #6B7280; line-height: 1.8;">
                    <li>Start with 30-50 nodes for best visualization</li>
                    <li>Use edge probability 0.15-0.25 for realistic networks</li>
                    <li>Try "High Degree" seed strategy for maximum spread</li>
                    <li>Slow down animation to see the cascade in detail</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        # Show all model descriptions
        st.markdown("<h2 style='color: #6C63FF; margin-top: 2rem;'>📚 Available Diffusion Models</h2>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            render_model_info("Independent Cascade")
        with col2:
            render_model_info("Linear Threshold")
        with col3:
            render_model_info("Weighted Cascade")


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
    
    # Add a visual separator
    st.markdown("<hr style='margin: 2rem 0; border: none; height: 2px; background: linear-gradient(90deg, #6C63FF, #4ECDC4);'>", unsafe_allow_html=True)
    st.markdown("<h2 style='color: #6C63FF; font-weight: 700; margin-bottom: 1.5rem;'>📊 Simulation Results</h2>", unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🎯 Model", result.model_name)
    with col2:
        st.metric("✅ Activated", f"{total_activated} / {total_nodes}", delta=f"{spread_percentage:.1f}%")
    with col3:
        st.metric("⏱️ Duration", f"{duration} steps")
    with col4:
        avg_per_step = total_activated / duration if duration > 0 else 0
        st.metric("📈 Avg/Step", f"{avg_per_step:.1f}")

    # Progress bar visualization
    st.markdown(
        f"""
        <div class="metric-card" style="margin-top:1.5rem;">
            <h3 style="color: #6C63FF; font-size: 1.2rem; margin-bottom: 1rem;">🎯 Spread Coverage</h3>
            <div style="background: #E5E7EB; border-radius: 10px; height: 30px; position: relative; overflow: hidden;">
                <div style="background: linear-gradient(90deg, #6C63FF, #4ECDC4); width: {spread_percentage}%; height: 100%; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: white; font-weight: 600; font-size: 0.9rem;">
                    {spread_percentage:.1f}%
                </div>
            </div>
            <p style="margin-top: 1rem; color: #6B7280;"><strong>Seed Nodes:</strong> {', '.join(map(str, result.seed_nodes))}</p>
            <p style="color: #6B7280;"><strong>Final Coverage:</strong> {total_activated} out of {total_nodes} nodes activated ({spread_percentage:.1f}%)</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_timeseries_chart(result: SimulationResult) -> None:
    st.markdown("<h2 style='color: #6C63FF; font-weight: 700; margin: 2rem 0 1.5rem 0;'>📈 Activation Timeline</h2>", unsafe_allow_html=True)
    
    df = build_activation_dataframe(result)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["step"],
            y=df["total_active"],
            mode="lines+markers",
            line=dict(color="#6C63FF", width=4, shape='spline'),
            marker=dict(size=12, color="#FF6B6B", line=dict(color='white', width=2)),
            name="Cumulative Active Nodes",
            hovertemplate="<b>Step %{x}</b><br>Total Active: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=df["step"],
            y=df["activated_this_step"],
            name="New Activations",
            marker_color="#4ECDC4",
            opacity=0.7,
            hovertemplate="<b>Step %{x}</b><br>New: %{y}<extra></extra>",
        )
    )
    fig.update_layout(
        title={
            'text': "Influence Spread Over Time",
            'font': {'size': 20, 'color': '#2D2F38', 'family': 'Inter'}
        },
        xaxis_title="Time Step",
        yaxis_title="Number of Nodes",
        template="plotly_white",
        legend=dict(
            orientation="h", 
            yanchor="bottom", 
            y=1.02, 
            xanchor="right", 
            x=1,
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="#E5E7EB",
            borderwidth=1
        ),
        bargap=0.2,
        hovermode='x unified',
        plot_bgcolor='rgba(248,249,252,0.5)',
        paper_bgcolor='white',
        font=dict(family='Inter', size=12),
        margin=dict(t=80, b=60, l=60, r=40),
    )
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.05)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.05)')
    
    st.plotly_chart(fig, use_container_width=True)


def render_download_controls(result: SimulationResult) -> None:
    st.markdown("<h2 style='color: #6C63FF; font-weight: 700; margin: 2rem 0 1.5rem 0;'>💾 Export Results</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        df = build_activation_dataframe(result)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Simulation Data (CSV)",
            data=csv,
            file_name="influence_simulation.csv",
            mime="text/csv",
            use_container_width=True,
        )
    
    with col2:
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #f8f9ff 0%, #e8eaf6 100%); 
                        padding: 1rem; border-radius: 12px; border: 2px solid rgba(108, 99, 255, 0.2);">
                <p style="margin: 0; color: #6B7280; font-size: 0.9rem;">
                    <strong>Data includes:</strong><br>
                    • Step-by-step activation counts<br>
                    • Cumulative totals<br>
                    • Timestamped progression
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    # Add footer
    st.markdown(
        """
        <hr style='margin: 3rem 0 1rem 0; border: none; height: 1px; background: rgba(108, 99, 255, 0.2);'>
        <div style='text-align: center; color: #6B7280; padding: 1rem; font-size: 0.9rem;'>
            <p style='margin: 0;'>Built with ❤️ using Streamlit, NetworkX, and PyVis</p>
            <p style='margin: 0.5rem 0 0 0; font-size: 0.85rem;'>
                Influence Propagation Simulator © 2025
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

