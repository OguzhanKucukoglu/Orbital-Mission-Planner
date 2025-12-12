# Interplanetary Mission Planner & Orbit Simulator

A comprehensive Python-based simulation tool for orbital mechanics, interplanetary transfer calculations, and real-time space mission tracking. This tool integrates physics-based numerical methods with real-time API data to visualize complex space maneuvers.

## 🚀 Key Features

* **Advanced Physics Engine:**
    * Simulates **J2 Perturbations** (Earth's oblateness effects).
    * Calculates **Atmospheric Drag** and Solar Radiation Pressure.
    * Uses numerical integration for precise trajectory prediction.
* **Mission Planning:**
    * Calculates Delta-V requirements for **Hohmann** and **Bi-Elliptic** transfers.
    * Supports Gravity Assist maneuver calculations.
    * Includes a multi-stage rocket configuration optimizer.
* **Real-Time Data Integration:**
    * Fetches live space weather data (Solar Wind, X-Ray Flux) via NASA/NOAA APIs.
    * Tracks active missions (ISS, James Webb Space Telescope) in real-time.
* **Interactive Visualization:**
    * 2D plotting of planetary orbits and transfer trajectories using Matplotlib.
    * Detailed planetary data dashboard.

## 🛠️ Technologies Used

* **Core:** Python 3.x
* **Scientific Computing:** NumPy
* **Visualization:** Matplotlib
* **GUI:** Tkinter, ttkthemes
* **Data & APIs:** Requests (REST API integration)

## 📦 Installation

1.  Clone the repository:
    ```bash
    git clone [https://github.com/OguzhanKucukoglu/Orbital-Mission-Planner.git](https://github.com/OguzhanKucukoglu/Orbital-Mission-Planner.git)
    cd Orbital-Mission-Planner
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  Run the simulation:
    ```bash
    python orbital_sim.py
    ```

## 🔬 Scientific Background

This project moves beyond simple Keplerian orbits by implementing a custom `OrbitalPerturbations` class. It accounts for environmental forces that affect satellites in Low Earth Orbit (LEO) and calculates fuel efficiency using the Tsiolkovsky Rocket Equation.
