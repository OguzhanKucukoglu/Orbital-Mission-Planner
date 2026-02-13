"""
Orbital Mission Planner - Simulation Module

Contains the EnhancedMissionSimulation class for numerical trajectory
propagation and the MissionPlanner class for multi-phase mission management.
"""

import logging
from datetime import datetime
from typing import Optional

import numpy as np

from type_defs import SimulationResult, AnalysisResult, MissionRequirements

from constants import (
    MU_EARTH, R_EARTH, SECONDS_PER_YEAR,
    FUEL_COST_PER_KG, OPERATION_COST_PER_DAY,
    G0,
)
from physics import OrbitalPerturbations

logger = logging.getLogger(__name__)

# Simulation defaults
DEFAULT_TIME_STEP: int = 60  # seconds
DEFAULT_MAX_SIMULATION_TIME: int = SECONDS_PER_YEAR  # 1 year
DEFAULT_INITIAL_FUEL: float = 1000.0  # kg
DEFAULT_ENGINE_ISP: float = 300.0  # seconds
DEFAULT_SPACECRAFT_MASS: float = 1000.0  # kg


class EnhancedMissionSimulation:
    """Propagates a spacecraft trajectory with perturbations using Euler integration.

    Attributes:
        perturbations: An OrbitalPerturbations instance for environmental forces.
        time_step: Integration time step in seconds.
        max_simulation_time: Maximum simulation duration in seconds.
        trajectory_data: List of recorded state snapshots.
        events: List of mission events (maneuvers, phase changes).
    """

    def __init__(self, time_step: int = DEFAULT_TIME_STEP) -> None:
        self.perturbations = OrbitalPerturbations()
        self.time_step = time_step
        self.max_simulation_time = DEFAULT_MAX_SIMULATION_TIME
        self.trajectory_data: list[dict] = []
        self.events: list[dict] = []

    def simulate_mission(
        self,
        mission_params: dict,
        spacecraft_params: dict,
        environment_params: dict,
    ) -> SimulationResult:
        """Run a full mission simulation.

        Args:
            mission_params: Must include initial_position (3-vector),
                initial_velocity (3-vector), and optionally phases list.
            spacecraft_params: Should include initial_fuel, engine_isp, mass,
                area, etc.
            environment_params: Perturbation environment (distance_from_sun,
                third_bodies, etc.).

        Returns:
            Dictionary with trajectory, events, final_position, final_velocity,
            remaining_fuel, completed_phases, simulation_time.
        """
        self.trajectory_data = []
        self.events = []

        # --- Validate inputs ---
        for key in ("initial_position", "initial_velocity"):
            if key not in mission_params:
                raise ValueError(f"mission_params must include '{key}'.")
            vec = np.asarray(mission_params[key], dtype=float)
            if vec.shape != (3,):
                raise ValueError(
                    f"mission_params['{key}'] must be a 3-element vector, "
                    f"got shape {vec.shape}."
                )

        mass = spacecraft_params.get("mass", DEFAULT_SPACECRAFT_MASS)
        if mass <= 0:
            raise ValueError(f"Spacecraft mass must be positive, got {mass}.")

        current_time: float = 0
        current_position = np.array(mission_params["initial_position"], dtype=float)
        current_velocity = np.array(mission_params["initial_velocity"], dtype=float)
        current_fuel = spacecraft_params.get("initial_fuel", DEFAULT_INITIAL_FUEL)
        current_phase = 0

        phases = mission_params.get("phases", [])

        logger.info(
            "Starting mission simulation: %d phases, max_time=%ds",
            len(phases), self.max_simulation_time,
        )

        while current_time < self.max_simulation_time and current_phase < len(phases):
            phase = phases[current_phase]

            # --- Check for maneuver ---
            if (current_time >= phase.get("start_time", 0)
                    and current_time <= phase.get("end_time", float("inf"))):
                if ("maneuver" in phase
                        and abs(current_time - phase["maneuver"]["time"]) < self.time_step):
                    delta_v = np.array(phase["maneuver"]["delta_v"])
                    current_velocity += delta_v

                    fuel_consumed = self.calculate_fuel_consumption(
                        np.linalg.norm(delta_v),
                        spacecraft_params.get("engine_isp", DEFAULT_ENGINE_ISP),
                        spacecraft_params.get("mass", DEFAULT_SPACECRAFT_MASS),
                    )
                    current_fuel -= fuel_consumed

                    self.events.append({
                        "time": current_time,
                        "type": "maneuver",
                        "delta_v": float(np.linalg.norm(delta_v)),
                        "fuel_consumed": fuel_consumed,
                        "remaining_fuel": current_fuel,
                    })

            # --- Phase transition ---
            if current_time >= phase.get("end_time", float("inf")):
                current_phase += 1
                self.events.append({
                    "time": current_time,
                    "type": "phase_change",
                    "new_phase": current_phase,
                })

            # --- Compute perturbations ---
            r_mag = np.linalg.norm(current_position)
            altitude = r_mag - R_EARTH

            # Guard against zero-norm position
            if r_mag == 0:
                logger.error("Position vector is zero at t=%.1f; aborting.", current_time)
                break

            inclination = np.arccos(
                np.clip(current_position[2] / r_mag, -1.0, 1.0)
            )
            period = 2 * np.pi * np.sqrt(r_mag**3 / MU_EARTH)

            orbit_params = {
                "position_vector": current_position,
                "velocity_vector": current_velocity,
                "altitude": altitude,
                "inclination": inclination,
                "velocity": float(np.linalg.norm(current_velocity)),
                "period": period,
            }

            perturbation = self.perturbations.calculate_total_perturbation(
                orbit_params, spacecraft_params, environment_params,
            )

            # --- Perturbation accelerations ---
            perturbation_acceleration = np.zeros(3)

            if "j2" in perturbation["components"]:
                from constants import J2_SIMPLIFIED_ACCELERATION
                perturbation_acceleration += (
                    J2_SIMPLIFIED_ACCELERATION * current_position / r_mag
                )

            if "atmospheric_drag" in perturbation["components"]:
                drag_acc = perturbation["components"]["atmospheric_drag"]["acceleration"]
                v_mag = np.linalg.norm(current_velocity)
                if v_mag > 0:
                    perturbation_acceleration -= drag_acc * current_velocity / v_mag

            # --- Gravitational acceleration ---
            gravity_acceleration = -MU_EARTH * current_position / r_mag**3

            # --- Euler integration ---
            total_acceleration = gravity_acceleration + perturbation_acceleration
            current_position = current_position + current_velocity * self.time_step
            current_velocity = current_velocity + total_acceleration * self.time_step

            self.trajectory_data.append({
                "time": current_time,
                "position": current_position.copy(),
                "velocity": current_velocity.copy(),
                "acceleration": total_acceleration.copy(),
                "fuel": current_fuel,
                "phase": current_phase,
            })

            current_time += self.time_step

        logger.info(
            "Simulation complete: t=%.1fs, phases=%d/%d, fuel=%.1f kg",
            current_time, current_phase, len(phases), current_fuel,
        )

        return {
            "trajectory": self.trajectory_data,
            "events": self.events,
            "final_position": current_position,
            "final_velocity": current_velocity,
            "remaining_fuel": current_fuel,
            "completed_phases": current_phase,
            "simulation_time": current_time,
        }

    @staticmethod
    def calculate_fuel_consumption(delta_v: float, isp: float, mass: float) -> float:
        """Calculate fuel consumed for a given delta-v using the Tsiolkovsky equation.

        Args:
            delta_v: Velocity change (m/s).
            isp: Specific impulse (s).
            mass: Current spacecraft mass (kg).

        Returns:
            Fuel mass consumed (kg).
        """
        m1 = mass * np.exp(delta_v / (isp * G0))
        return m1 - mass

    def analyze_results(self, simulation_results: dict) -> AnalysisResult:
        """Analyse a completed simulation for success, efficiency, and recommendations.

        Args:
            simulation_results: Output from ``simulate_mission``.

        Returns:
            Dictionary with mission_success, fuel_efficiency, critical_events, recommendations.
        """
        analysis: dict = {
            "mission_success": False,
            "fuel_efficiency": 0.0,
            "trajectory_efficiency": 0.0,
            "critical_events": [],
            "recommendations": [],
        }

        phases_defined = len(
            simulation_results.get("mission_params", {}).get("phases", [])
        )
        if simulation_results["completed_phases"] >= phases_defined:
            analysis["mission_success"] = True

        initial_fuel = simulation_results.get(
            "spacecraft_params", {}
        ).get("initial_fuel", DEFAULT_INITIAL_FUEL)
        remaining_fuel = simulation_results["remaining_fuel"]
        fuel_used = initial_fuel - remaining_fuel

        if fuel_used > 0:
            analysis["fuel_efficiency"] = remaining_fuel / initial_fuel

        critical_threshold = initial_fuel * 0.1
        for event in simulation_results["events"]:
            if (event["type"] == "maneuver"
                    and event["remaining_fuel"] < critical_threshold):
                analysis["critical_events"].append({
                    "time": event["time"],
                    "description": "Critical fuel level",
                    "severity": "high",
                })

        if analysis["fuel_efficiency"] < 0.2:
            analysis["recommendations"].append(
                "Optimize delta-V maneuvers to improve fuel efficiency."
            )

        return analysis


# =============================================================================
# Mission Planner
# =============================================================================


class MissionPlanner:
    """Manages multi-phase interplanetary missions.

    Supports mission creation, phase management, requirements analysis,
    success probability estimation, and cost estimation.
    """

    def __init__(self) -> None:
        self.missions: dict[str, dict] = {}
        self.current_mission: Optional[str] = None

    def create_mission(self, name: str, description: str) -> dict:
        """Create a new mission.

        Args:
            name: Unique mission name.
            description: Human-readable mission description.

        Returns:
            The newly created mission dictionary.
        """
        mission = {
            "name": name,
            "description": description,
            "phases": [],
            "resources": {},
            "timeline": [],
            "status": "planning",
            "created_at": datetime.now(),
            "last_modified": datetime.now(),
        }
        self.missions[name] = mission
        self.current_mission = name
        logger.info("Mission '%s' created.", name)
        return mission

    def add_mission_phase(self, mission_name: str, phase: dict) -> bool:
        """Append a phase to an existing mission.

        Args:
            mission_name: Name of the target mission.
            phase: Phase data dict (name, duration, delta_v, fuel_required,
                success_probability, contingency_plans, dependencies).

        Returns:
            True if the phase was added, False if the mission was not found.
        """
        if mission_name not in self.missions:
            logger.warning("Cannot add phase — mission '%s' not found.", mission_name)
            return False

        phase_data = {
            "name": phase["name"],
            "duration": phase["duration"],
            "delta_v": phase["delta_v"],
            "fuel_required": phase["fuel_required"],
            "success_probability": phase.get("success_probability", 0.95),
            "contingency_plans": phase.get("contingency_plans", []),
            "dependencies": phase.get("dependencies", []),
        }
        self.missions[mission_name]["phases"].append(phase_data)
        self.missions[mission_name]["last_modified"] = datetime.now()
        logger.info("Phase '%s' added to mission '%s'.", phase["name"], mission_name)
        return True

    def calculate_mission_requirements(self, mission_name: str) -> Optional[MissionRequirements]:
        """Compute aggregate mission requirements.

        Args:
            mission_name: Name of the mission to analyse.

        Returns:
            Dictionary with totals for duration, delta_v, fuel, success probability,
            and estimated cost; or None if the mission is not found.
        """
        if mission_name not in self.missions:
            return None

        mission = self.missions[mission_name]
        total_duration = sum(p["duration"] for p in mission["phases"])
        total_delta_v = sum(p["delta_v"] for p in mission["phases"])
        total_fuel = sum(p["fuel_required"] for p in mission["phases"])

        return {
            "total_duration": total_duration,
            "total_delta_v": total_delta_v,
            "total_fuel": total_fuel,
            "success_probability": self.calculate_mission_success_probability(mission),
            "estimated_cost": self.estimate_mission_cost(mission),
        }

    @staticmethod
    def calculate_mission_success_probability(mission: dict) -> float:
        """Compute combined success probability (product of per-phase probabilities)."""
        probability = 1.0
        for phase in mission["phases"]:
            probability *= phase.get("success_probability", 1.0)
        return probability

    @staticmethod
    def estimate_mission_cost(mission: dict) -> float:
        """Estimate total mission cost based on fuel and operations.

        Uses constant rates defined in ``constants.py``.
        """
        total_cost = 0.0
        for phase in mission["phases"]:
            total_cost += phase["fuel_required"] * FUEL_COST_PER_KG
            total_cost += phase["duration"] * OPERATION_COST_PER_DAY
        return total_cost
