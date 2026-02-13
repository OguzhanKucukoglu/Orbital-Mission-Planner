"""
Orbital Mission Planner — Backward-Compatible Wrapper

This file preserves backward compatibility so that ``python orbital_sim.py``
continues to work. All functionality has been refactored into dedicated modules:

- constants.py   — Physical constants, data, styles
- type_defs.py   — Shared TypedDict definitions
- physics.py     — Transfer calculations, fuel/cost, perturbations
- api.py         — SpaceDataAPI with rate limiting, caching, retry
- simulation.py  — EnhancedMissionSimulation, MissionPlanner
- visualization.py — OrbitVisualizer3D
- gui_panels.py  — DetailedPlanetInfo, RealTimeSpaceData panels
- gui.py         — HohmannTransferGUI main window
- logging_config.py — Centralized logging setup
- main.py        — Entry point
"""

# Re-export everything for backward compatibility
from constants import *  # noqa: F401, F403
from physics import *    # noqa: F401, F403
from api import *        # noqa: F401, F403
from simulation import * # noqa: F401, F403
from visualization import *  # noqa: F401, F403
from gui import *        # noqa: F401, F403

if __name__ == "__main__":
    from main import main
    main()