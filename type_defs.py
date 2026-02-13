"""
Orbital Mission Planner - Shared Type Definitions

TypedDict classes for well-typed return values across the codebase.
Uses numpy.typing for array annotations.
"""

from typing import TypedDict

import numpy as np
from numpy.typing import NDArray


# =============================================================================
# Transfer Results (physics.py)
# =============================================================================

class HohmannResult(TypedDict):
    """Return type for calculate_hohmann."""
    transfer_time: float
    delta_v: float
    a_transfer: float


class BiEllipticResult(TypedDict):
    """Return type for calculate_bi_elliptic."""
    transfer_time: float
    delta_v: float
    a_transfer1: float
    a_transfer2: float
    r_max: float


class GravityAssistResult(TypedDict):
    """Return type for calculate_gravity_assist."""
    transfer_time: float
    delta_v: float
    assist_planet: str
    velocity_boost: float
    r_infinity: float


# =============================================================================
# Fuel Results (physics.py)
# =============================================================================

class StageResult(TypedDict):
    """Per-stage fuel breakdown."""
    stage: int
    fuel_mass: float
    dry_mass: float
    initial_mass: float
    engine_cost: float
    fuel_cost: float
    total_stage_cost: float
    isp_used: float


class FuelResult(TypedDict):
    """Return type for calculate_fuel_requirements."""
    total_fuel_mass: float
    total_cost: float
    stages: list[StageResult]


# =============================================================================
# Perturbation Results (physics.py)
# =============================================================================

class J2Result(TypedDict):
    """Return type for calculate_J2_perturbation."""
    delta_omega: float
    delta_w: float


class DragResult(TypedDict):
    """Return type for calculate_atmospheric_drag."""
    drag_force: float
    acceleration: float
    density: float


# =============================================================================
# API Response Types (api.py)
# =============================================================================

class SpaceWeatherData(TypedDict):
    """Space weather response."""
    solar_wind_speed: float
    solar_wind_density: float
    magnetic_field: float
    temperature: float
    solar_x_ray_flux: str
    geomagnetic_activity: str
    last_updated: str


class ISSLocationData(TypedDict):
    """ISS position response."""
    latitude: float
    longitude: float
    timestamp: int


class ISSData(TypedDict):
    """Combined ISS operational data."""
    altitude: int
    velocity: float
    crew: int
    latitude: float
    longitude: float
    next_event: str
    last_updated: str


class XRayFluxData(TypedDict):
    """X-Ray flux response."""
    flux_level: str
    timestamp: str


class JWSTData(TypedDict):
    """JWST operational data."""
    distance_from_earth: float
    status: str
    current_observation: str
    temperature: str
    fuel_remaining: str
    last_updated: str


class MarsMissionData(TypedDict):
    """Mars rover mission data."""
    location: str
    status: str
    last_activity: str
    temperature: str
    distance_traveled: str


# =============================================================================
# Simulation Types (simulation.py)
# =============================================================================

class SimulationResult(TypedDict):
    """Return type for simulate_mission."""
    trajectory: list[dict]
    events: list[dict]
    final_position: NDArray[np.float64]
    final_velocity: NDArray[np.float64]
    remaining_fuel: float
    completed_phases: int
    simulation_time: float


class MissionRequirements(TypedDict):
    """Return type for calculate_mission_requirements."""
    total_duration: float
    total_delta_v: float
    total_fuel: float
    success_probability: float
    estimated_cost: float


class AnalysisResult(TypedDict):
    """Return type for analyze_results."""
    mission_success: bool
    fuel_efficiency: float
    trajectory_efficiency: float
    critical_events: list[dict]
    recommendations: list[str]
