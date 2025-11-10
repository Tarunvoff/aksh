# 🌐 Influence Propagation Simulator

A beautiful, interactive web application built with Streamlit to visualize and simulate how influence, ideas, and trends spread through networks using classic diffusion models.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50.0-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [Usage Guide](#usage-guide)
- [Diffusion Models](#diffusion-models)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This simulator allows you to:
- Generate random networks or upload your own edge lists
- Select seed nodes using different strategies
- Watch influence propagate step-by-step through the network
- Compare different diffusion models (Independent Cascade, Linear Threshold, Weighted Cascade)
- Download simulation results for further analysis

## ✨ Features

- **Interactive Network Visualization**: Real-time animated graph visualization using PyVis
- **Multiple Diffusion Models**: Independent Cascade, Linear Threshold, and Weighted Cascade
- **Customizable Parameters**: Control network size, edge probability, activation thresholds, and more
- **Seed Selection Strategies**: Random or high-degree node selection
- **Time-Series Analysis**: Track activation spread over time with interactive charts
- **Data Export**: Download simulation results as CSV files
- **Beautiful UI**: Modern, gradient-based design with smooth animations

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project

```bash
cd c:\aksh\influence_app
```

### Step 2: Install Dependencies

Install all required packages using pip:

```bash
pip install -r requirements.txt
```

The required packages are:
- `streamlit` - Web application framework
- `networkx` - Network graph creation and analysis
- `pyvis` - Interactive network visualization
- `plotly` - Interactive plotting library
- `matplotlib` - Additional plotting capabilities
- `numpy` - Numerical computing
- `pandas` - Data manipulation and analysis

## 🎮 How to Run

### Method 1: Using Python Module (Recommended)

```bash
python -m streamlit run app.py
```

### Method 2: Using Streamlit Command (if in PATH)

```bash
streamlit run app.py
```

### What Happens Next

1. Streamlit will start a local web server
2. Your default web browser will automatically open
3. The app will be available at `http://localhost:8501`
4. If the browser doesn't open automatically, navigate to the URL shown in the terminal

### Stopping the Application

Press `Ctrl + C` in the terminal to stop the server.

## 📖 Usage Guide

### 1. Configure Network Settings (Sidebar)

**Upload Custom Network (Optional)**
- Click "Upload Edge List (CSV)" to upload your own network
- CSV must contain columns: `source`, `target`
- Example format:
  ```csv
  source,target
  1,2
  2,3
  1,3
  ```

**Or Generate Random Network**
- **Number of Nodes**: Set network size (10-200 nodes)
- **Edge Probability**: Control network density (0.1-1.0)

**Seed Configuration**
- **Seed Count**: Number of initial activated nodes (1-10)
- **Seed Selection Strategy**: 
  - *Random*: Randomly select seed nodes
  - *High Degree*: Select nodes with most connections

### 2. Choose Diffusion Model

Select from three classic models:
- **Independent Cascade**: Each activated node has one chance to activate neighbors
- **Linear Threshold**: Nodes activate when enough neighbors are active
- **Weighted Cascade**: Cascade with edge weights based on node degrees

### 3. Adjust Model Parameters

**For Independent Cascade:**
- **Activation Probability**: Likelihood of influence spread (0.1-1.0)

**For Linear Threshold:**
- **Randomize Thresholds**: Enable random thresholds per node
- **Default Threshold**: Fixed threshold when randomization is off (0.1-1.0)

**General Settings:**
- **Animation Speed**: Control playback speed (0.1-1.5 seconds per step)
- **Random Seed**: Set for reproducible results (0-10,000)

### 4. Run Simulation

1. Click **🚀 Run Simulation** to start
2. Watch the network animate as influence spreads
3. View real-time statistics and metrics

### 5. Analyze Results

**Network Visualization:**
- 🔴 Red nodes = Seed nodes (initial influencers)
- 🟣 Purple nodes = Activated nodes
- ⚪ Gray nodes = Inactive nodes

**Metrics Display:**
- Model name
- Total activated nodes
- Spread duration (number of steps)
- Activation coverage percentage

**Time-Series Chart:**
- Line graph showing cumulative active nodes
- Bar chart showing new activations per step

### 6. Replay or Download

- Click **🔁 Replay Simulation** to watch the animation again
- Click **⬇️ Download Simulation Data** to export results as CSV

## 🧠 Diffusion Models

### Independent Cascade (IC)

Each newly activated node gets **one chance** to activate each inactive neighbor with probability `p`.

**Use Case**: Viral marketing, disease spread with single exposure

**Parameters:**
- `activation_prob`: Probability of successful influence (default: 0.3)

### Linear Threshold (LT)

A node activates when the **fraction of active neighbors** exceeds its threshold.

**Use Case**: Social movements, technology adoption requiring peer pressure

**Parameters:**
- `randomize_thresholds`: Random threshold per node (default: True)
- `default_threshold`: Fixed threshold when randomization is off (default: 0.5)

### Weighted Cascade (WC)

Similar to IC but edge weights are **inversely proportional to in-degree**.

**Use Case**: Influence spread where high-degree nodes are harder to influence

**Parameters:**
- Automatically calculates edge weights based on network structure

## 📁 Project Structure

```
influence_app/
│
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── models/                     # Diffusion model implementations
│   ├── __init__.py
│   ├── base.py                # Base classes (SimulationResult, SimulationStep)
│   ├── independent_cascade.py # IC model implementation
│   ├── linear_threshold.py    # LT model implementation
│   └── weighted_cascade.py    # WC model implementation
│
└── utils/                      # Utility functions
    ├── __init__.py
    ├── graph_generator.py     # Network generation and seed selection
    └── visualizer.py          # Network visualization and data export
```

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| streamlit | Latest | Web application framework |
| networkx | Latest | Graph creation and algorithms |
| pyvis | Latest | Interactive network visualization |
| plotly | Latest | Interactive charts |
| matplotlib | Latest | Additional plotting |
| numpy | Latest | Numerical operations |
| pandas | Latest | Data manipulation |

## 🔧 Troubleshooting

### Issue: "streamlit: command not found"

**Solution**: Use the Python module method:
```bash
python -m streamlit run app.py
```

### Issue: "ModuleNotFoundError: No module named 'streamlit'"

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Issue: Port 8501 already in use

**Solution**: Specify a different port:
```bash
python -m streamlit run app.py --server.port 8502
```

### Issue: Browser doesn't open automatically

**Solution**: Manually navigate to the URL shown in the terminal (usually `http://localhost:8501`)

### Issue: Import errors with influence_app module

**Solution**: Make sure you're running the app from within the `influence_app` directory:
```bash
cd c:\aksh\influence_app
python -m streamlit run app.py
```

## 💡 Tips for Best Results

1. **Start Small**: Begin with 20-40 nodes to understand the models
2. **Adjust Edge Probability**: Higher values (0.3-0.5) create more connected networks
3. **Compare Models**: Run the same network with different models to see variations
4. **Use High Degree Seeds**: For maximum spread, select high-degree seed strategy
5. **Slow Animation**: Set animation speed to 1.0+ seconds for better visualization
6. **Reproducibility**: Use the same random seed to reproduce exact results

## 🎓 Educational Use

This simulator is perfect for:
- Understanding network diffusion dynamics
- Teaching social network analysis
- Demonstrating viral marketing concepts
- Research on information propagation
- Comparing influence maximization strategies

## 📝 Example Workflow

1. Set **Number of Nodes** to 50
2. Set **Edge Probability** to 0.2
3. Set **Seed Count** to 3
4. Choose **High Degree** seed strategy
5. Select **Independent Cascade** model
6. Set **Activation Probability** to 0.3
7. Click **🚀 Run Simulation**
8. Watch the cascade spread through the network
9. Download the results for analysis

## 🤝 Contributing

Feel free to enhance this project by:
- Adding new diffusion models
- Improving visualization options
- Adding more network generation algorithms
- Implementing influence maximization algorithms

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

Built with:
- [Streamlit](https://streamlit.io/) - Amazing web framework
- [NetworkX](https://networkx.org/) - Powerful graph library
- [PyVis](https://pyvis.readthedocs.io/) - Beautiful network visualizations
- [Plotly](https://plotly.com/) - Interactive plotting

---

**Enjoy exploring influence propagation! 🚀**

For questions or issues, please check the troubleshooting section or review the code comments.
