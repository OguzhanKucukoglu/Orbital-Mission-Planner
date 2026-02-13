# Interplanetary Mission Planner & Orbit Simulator

A comprehensive Python-based simulation tool for orbital mechanics, interplanetary transfer calculations, and real-time space mission tracking. Integrates physics-based numerical methods with real-time API data to visualize complex space maneuvers.

## 🚀 Key Features

* **Advanced Physics Engine:**
    * Simulates **J2 Perturbations** (Earth's oblateness effects).
    * Calculates **Atmospheric Drag** and Solar Radiation Pressure.
    * Uses numerical integration for precise trajectory prediction.
* **Mission Planning:**
    * Calculates Delta-V requirements for **Hohmann** and **Bi-Elliptic** transfers.
    * Supports **Gravity Assist** maneuver calculations.
    * Includes a multi-stage rocket configuration optimizer.
    * Multi-phase mission planner with cost/success probability estimation.
* **Real-Time Data Integration:**
    * Fetches live space weather data (Solar Wind, X-Ray Flux) via NASA/NOAA APIs.
    * Tracks active missions (ISS, James Webb Space Telescope) in real-time.
    * Rate-limited API calls with graceful fallbacks.
* **Interactive Visualization:**
    * 2D and 3D plotting of planetary orbits and transfer trajectories.
    * Animated transfer orbit visualizations.
    * Detailed planetary data dashboard.

## 📂 Project Structure

```
Orbital-Mission-Planner/
├── main.py              # Entry point — run this to start the app
├── constants.py         # Physical constants, planet/rocket data, styles
├── physics.py           # Transfer calculations, fuel/cost, perturbations
├── api.py               # SpaceDataAPI with rate limiting & error handling
├── simulation.py        # Mission simulation & multi-phase planner
├── visualization.py     # OrbitVisualizer3D for 3D orbit rendering
├── gui.py               # Tkinter GUI — all panels and controls
├── orbital_sim.py       # Backward-compatible wrapper
├── requirements.txt     # Python dependencies
├── .env.example         # API key template
├── .gitignore           # Git ignore rules
└── tests/
    ├── __init__.py
    └── test_physics.py  # 25 unit tests for physics calculations
```

## 🛠️ Technologies

| Category | Tools |
|----------|-------|
| Core | Python 3.10+ |
| Scientific Computing | NumPy |
| Visualization | Matplotlib |
| GUI | Tkinter, ttkthemes |
| APIs | Requests, python-dotenv |

## 📦 Installation

1. Clone the repository:
    ```bash
    git clone https://github.com/OguzhanKucukoglu/Orbital-Mission-Planner.git
    cd Orbital-Mission-Planner
    ```

2. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3. *(Optional)* Configure API keys for live space weather data:
    ```bash
    cp .env.example .env
    # Edit .env and add your NASA_API_KEY and N2YO_API_KEY
    ```

4. Run the application:
    ```bash
    python main.py
    ```

## 🧪 Running Tests

```bash
python -m unittest tests.test_physics -v
```

Tests validate Hohmann/bi-elliptic/gravity assist transfer calculations, fuel requirements, stage optimization, input validation, and perturbation models.

## 🔬 Scientific Background

This project moves beyond simple Keplerian orbits by implementing an `OrbitalPerturbations` class that accounts for:

- **J2 Perturbation** — Earth's oblateness causing orbital precession
- **Atmospheric Drag** — Three-layer exponential density model (sea level → 200 km+)
- **Solar Radiation Pressure** — Photon momentum transfer on spacecraft surfaces
- **Third-Body Effects** — Gravitational influence from nearby celestial bodies

Fuel efficiency is calculated using the **Tsiolkovsky Rocket Equation** with real engine data (Merlin 1D, RS-25, BE-4, RD-180).

## 📡 API Sources

| Data | Provider | Rate Limit |
|------|----------|------------|
| Solar Wind / Magnetic Field | NOAA SWPC | 1 req/sec |
| X-Ray Flux | NOAA GOES | 1 req/sec |
| ISS Position | Open Notify | 1 req/sec |
| General Space Data | NASA API | DEMO_KEY or personal key |

> **Note:** The app works without API keys — it falls back to default values when keys are missing or APIs are unreachable.

## 📄 License

This project is for educational purposes.
