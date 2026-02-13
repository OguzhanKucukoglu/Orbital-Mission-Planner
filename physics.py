"""
Orbital Mission Planner - Physics Engine Module

Contains orbital mechanics calculations including transfer orbit computations,
fuel requirements, perturbation models, and stage optimization.
"""

import logging
from typing import Optional

from type_defs import (
    HohmannResult, BiEllipticResult, GravityAssistResult,
    FuelResult, J2Result, DragResult,
)

import numpy as np

from constants import (
    MU_SUN, MU_EARTH, G0, R_EARTH, AU_TO_M,
    GRAVITATIONAL_CONSTANT, J2_COEFFICIENT,
    SOLAR_RADIATION_PRESSURE, DEFAULT_DRAG_COEFFICIENT,
    GRAVITY_ASSIST_BOOST_FACTOR, J2_SIMPLIFIED_ACCELERATION,
    SEA_LEVEL_DENSITY,
    ATMOSPHERE_BOUNDARY_LOW, ATMOSPHERE_BOUNDARY_HIGH,
    ATMOSPHERE_SCALE_HEIGHT_LOW, ATMOSPHERE_SCALE_HEIGHT_MID, ATMOSPHERE_SCALE_HEIGHT_HIGH,
    ATMOSPHERE_DENSITY_AT_100KM, ATMOSPHERE_DENSITY_AT_200KM,
    LEO_ALTITUDE_THRESHOLD, SECONDS_PER_DAY, SECONDS_PER_YEAR,
    ROCKET_ENGINES, FUEL_PRICES, PLANETS,
)

logger = logging.getLogger(__name__)

# =============================================================================
# Transfer Orbit Calculations
# =============================================================================


def calculate_hohmann(r1: float, r2: float) -> HohmannResult:
    """Calculate Hohmann transfer orbit parameters.

    A Hohmann transfer is a two-impulse manoeuvre that moves a spacecraft
    between two coplanar circular orbits using an elliptical transfer orbit.

    Args:
        r1: Radius of the departure orbit (m). Must be > 0.
        r2: Radius of the arrival orbit (m). Must be > 0.

    Returns:
        Dictionary containing:
            - transfer_time (float): Half-period of the transfer ellipse (s).
            - delta_v (float): Total delta-v required (m/s).
            - a_transfer (float): Semi-major axis of the transfer ellipse (m).

    Raises:
        ValueError: If r1 or r2 is not positive.
    """
    _validate_positive(r1, "departure orbit radius (r1)")
    _validate_positive(r2, "arrival orbit radius (r2)")

    a_transfer = (r1 + r2) / 2
    T_transfer = np.pi * np.sqrt(a_transfer**3 / MU_SUN)

    v1 = np.sqrt(MU_SUN / r1)
    v2 = np.sqrt(MU_SUN / r2)
    v_p = np.sqrt(MU_SUN * (2 / r1 - 1 / a_transfer))
    v_a = np.sqrt(MU_SUN * (2 / r2 - 1 / a_transfer))

    dv1 = v_p - v1
    dv2 = v2 - v_a

    logger.debug("Hohmann transfer: r1=%.3e m, r2=%.3e m, dv=%.2f m/s", r1, r2, abs(dv1) + abs(dv2))

    return {
        "transfer_time": T_transfer,
        "delta_v": abs(dv1) + abs(dv2),
        "a_transfer": a_transfer,
    }


def calculate_bi_elliptic(r1: float, r2: float, r_max: Optional[float] = None) -> BiEllipticResult:
    """Calculate bi-elliptic transfer orbit parameters.

    A bi-elliptic transfer uses three impulses via an intermediate orbit
    at radius *r_max* to move between two circular orbits.

    Args:
        r1: Radius of the departure orbit (m). Must be > 0.
        r2: Radius of the arrival orbit (m). Must be > 0.
        r_max: Apoapsis of the intermediate orbit (m). Defaults to ``2 * max(r1, r2)``.

    Returns:
        Dictionary containing transfer_time, delta_v, a_transfer1, a_transfer2, r_max.

    Raises:
        ValueError: If r1 or r2 is not positive.
    """
    _validate_positive(r1, "departure orbit radius (r1)")
    _validate_positive(r2, "arrival orbit radius (r2)")

    if r_max is None:
        r_max = max(r1, r2) * 2

    # First half: r1 → r_max
    a1 = (r1 + r_max) / 2
    v1 = np.sqrt(MU_SUN / r1)
    v_p1 = np.sqrt(MU_SUN * (2 / r1 - 1 / a1))
    v_a1 = np.sqrt(MU_SUN * (2 / r_max - 1 / a1))
    dv1 = v_p1 - v1

    # Second half: r_max → r2
    a2 = (r_max + r2) / 2
    v2 = np.sqrt(MU_SUN / r2)
    v_p2 = np.sqrt(MU_SUN * (2 / r_max - 1 / a2))
    v_a2 = np.sqrt(MU_SUN * (2 / r2 - 1 / a2))
    dv2 = v_a2 - v_p2

    T1 = np.pi * np.sqrt(a1**3 / MU_SUN)
    T2 = np.pi * np.sqrt(a2**3 / MU_SUN)

    total_dv = abs(dv1) + abs(v_p2 - v_a1) + abs(dv2)
    logger.debug("Bi-elliptic transfer: dv=%.2f m/s, r_max=%.3e m", total_dv, r_max)

    return {
        "transfer_time": T1 + T2,
        "delta_v": total_dv,
        "a_transfer1": a1,
        "a_transfer2": a2,
        "r_max": r_max,
    }


def calculate_gravity_assist(r1: float, r2: float, assist_planet: str) -> GravityAssistResult:
    """Calculate gravity-assist transfer parameters (simplified model).

    Uses a two-leg Hohmann approach with a velocity boost at the assist body.

    Args:
        r1: Radius of the departure orbit (m). Must be > 0.
        r2: Radius of the arrival orbit (m). Must be > 0.
        assist_planet: Name of the planet used for gravity assist.
            Must be a key in ``constants.PLANETS``.

    Returns:
        Dictionary with transfer_time, delta_v, assist_planet, velocity_boost, r_infinity.

    Raises:
        ValueError: If r1 or r2 is not positive.
        KeyError: If *assist_planet* is not found in the PLANETS database.
    """
    _validate_positive(r1, "departure orbit radius (r1)")
    _validate_positive(r2, "arrival orbit radius (r2)")

    if assist_planet not in PLANETS:
        raise KeyError(f"Unknown assist planet: '{assist_planet}'. "
                       f"Available: {list(PLANETS.keys())}")

    assist_radius = PLANETS[assist_planet]

    leg1 = calculate_hohmann(r1, assist_radius)
    leg2 = calculate_hohmann(assist_radius, r2)

    velocity_boost = np.sqrt(MU_SUN / assist_radius) * GRAVITY_ASSIST_BOOST_FACTOR

    logger.debug("Gravity assist via %s: boost=%.2f m/s", assist_planet, velocity_boost)

    return {
        "transfer_time": leg1["transfer_time"] + leg2["transfer_time"],
        "delta_v": leg1["delta_v"] + leg2["delta_v"] - velocity_boost,
        "assist_planet": assist_planet,
        "velocity_boost": velocity_boost,
        "r_infinity": assist_radius,
    }


# =============================================================================
# Fuel & Cost Calculations
# =============================================================================


def calculate_fuel_requirements(
    engine_name: str,
    delta_v: float,
    payload_mass: float,
    stages: int = 1,
) -> FuelResult:
    """Calculate fuel requirements using the Tsiolkovsky rocket equation.

    Args:
        engine_name: Key in ``ROCKET_ENGINES``.
        delta_v: Required delta-v (m/s). Must be >= 0.
        payload_mass: Payload mass (kg). Must be > 0.
        stages: Number of rocket stages (1–4).

    Returns:
        Dictionary with total_fuel_mass, total_cost, and per-stage details.

    Raises:
        KeyError: If *engine_name* is not in the database.
        ValueError: If *payload_mass* <= 0 or *stages* < 1.
    """
    if engine_name not in ROCKET_ENGINES:
        raise KeyError(f"Unknown engine: '{engine_name}'. "
                       f"Available: {list(ROCKET_ENGINES.keys())}")
    _validate_positive(payload_mass, "payload mass")
    if stages < 1:
        raise ValueError("Number of stages must be at least 1.")

    engine = ROCKET_ENGINES[engine_name]

    total_fuel_mass = 0.0
    total_cost = 0.0
    stage_results = []

    delta_v_per_stage = delta_v / stages
    current_mass = payload_mass

    for stage_idx in range(stages):
        isp = engine["isp_vacuum"] if stage_idx > 0 else engine["isp_sea_level"]
        mass_ratio = np.exp(delta_v_per_stage / (isp * G0))

        dry_mass = engine["mass"]
        initial_mass = (current_mass + dry_mass) * mass_ratio
        fuel_mass = initial_mass - current_mass - dry_mass

        engine_cost = engine["cost_per_engine"]
        fuel_cost = calculate_fuel_cost(fuel_mass, engine["fuel_type"])
        stage_cost = engine_cost + fuel_cost

        stage_results.append({
            "stage": stage_idx + 1,
            "fuel_mass": fuel_mass,
            "dry_mass": dry_mass,
            "initial_mass": initial_mass,
            "engine_cost": engine_cost,
            "fuel_cost": fuel_cost,
            "total_stage_cost": stage_cost,
            "isp_used": isp,
        })

        total_fuel_mass += fuel_mass
        total_cost += stage_cost
        current_mass = initial_mass

    return {
        "total_fuel_mass": total_fuel_mass,
        "total_cost": total_cost,
        "stages": stage_results,
    }


def calculate_fuel_cost(fuel_mass: float, fuel_type: str) -> float:
    """Calculate propellant cost.

    Args:
        fuel_mass: Mass of propellant (kg).
        fuel_type: Propellant type key (e.g. ``"LOX/RP-1"``).

    Returns:
        Cost in USD.

    Raises:
        KeyError: If *fuel_type* is not in ``FUEL_PRICES``.
    """
    if fuel_type not in FUEL_PRICES:
        raise KeyError(f"Unknown fuel type: '{fuel_type}'. "
                       f"Available: {list(FUEL_PRICES.keys())}")
    return fuel_mass * FUEL_PRICES[fuel_type]


def optimize_stages(engine_name: str, delta_v: float, payload_mass: float) -> dict:
    """Find the optimal number of stages (1–4) by minimising total cost.

    Args:
        engine_name: Key in ``ROCKET_ENGINES``.
        delta_v: Required delta-v (m/s).
        payload_mass: Payload mass (kg). Must be > 0.

    Returns:
        Result dictionary from ``calculate_fuel_requirements`` augmented with
        ``optimal_stages``.
    """
    best_result = None
    best_cost = float("inf")

    for stages in range(1, 5):
        result = calculate_fuel_requirements(engine_name, delta_v, payload_mass, stages)
        if result["total_cost"] < best_cost:
            best_cost = result["total_cost"]
            best_result = result
            best_result["optimal_stages"] = stages

    return best_result


# =============================================================================
# Orbital Perturbations
# =============================================================================


class OrbitalPerturbations:
    """Calculates environmental perturbations acting on a spacecraft orbit.

    Covers:
        - J2 (Earth oblateness) effect on orbital precession
        - Solar radiation pressure
        - Atmospheric drag (altitude-dependent density model)
        - Third-body gravitational perturbations
    """

    def __init__(self) -> None:
        self.J2 = J2_COEFFICIENT
        self.solar_radiation_pressure = SOLAR_RADIATION_PRESSURE
        self.atmospheric_drag_coefficient = DEFAULT_DRAG_COEFFICIENT
        self.third_body_effect = True

    def calculate_J2_perturbation(self, r: np.ndarray, inclination: float) -> J2Result:
        """Calculate J2 perturbation effects on RAAN and argument of periapsis.

        Args:
            r: Position vector (m), shape (3,).
            inclination: Orbital inclination (radians).

        Returns:
            Dictionary with delta_omega and delta_w rates.
        """
        r_mag = np.linalg.norm(r)
        if r_mag == 0:
            logger.warning("Zero position vector in J2 calculation; returning zeros.")
            return {"delta_omega": 0.0, "delta_w": 0.0}

        factor = -3 / 2 * self.J2 * MU_EARTH * R_EARTH**2 / r_mag**4

        delta_omega = factor * np.cos(inclination)
        delta_w = factor * (2.5 * np.sin(inclination) ** 2 - 2)

        return {"delta_omega": delta_omega, "delta_w": delta_w}

    def calculate_solar_radiation(
        self, area: float, mass: float, distance_from_sun: float
    ) -> float:
        """Calculate acceleration due to solar radiation pressure.

        Args:
            area: Cross-sectional area facing the Sun (m²).
            mass: Spacecraft mass (kg). Must be > 0.
            distance_from_sun: Distance from Sun in AU.

        Returns:
            Acceleration magnitude (m/s²).
        """
        if mass <= 0:
            raise ValueError("Spacecraft mass must be positive for SRP calculation.")
        force = self.solar_radiation_pressure * area * (AU_TO_M / distance_from_sun) ** 2
        return force / mass

    def calculate_atmospheric_drag(
        self, altitude: float, velocity: float, area: float, mass: float
    ) -> DragResult:
        """Calculate atmospheric drag using an exponential density model.

        Args:
            altitude: Altitude above Earth surface (m).
            velocity: Spacecraft velocity (m/s).
            area: Cross-sectional area (m²).
            mass: Spacecraft mass (kg). Must be > 0.

        Returns:
            Dictionary with drag_force (N), acceleration (m/s²), density (kg/m³).
        """
        if mass <= 0:
            raise ValueError("Spacecraft mass must be positive for drag calculation.")

        # Three-layer exponential atmosphere model
        if altitude < ATMOSPHERE_BOUNDARY_LOW:
            rho = SEA_LEVEL_DENSITY * np.exp(-altitude / ATMOSPHERE_SCALE_HEIGHT_LOW)
        elif altitude < ATMOSPHERE_BOUNDARY_HIGH:
            rho = ATMOSPHERE_DENSITY_AT_100KM * np.exp(
                -(altitude - ATMOSPHERE_BOUNDARY_LOW) / ATMOSPHERE_SCALE_HEIGHT_MID
            )
        else:
            rho = ATMOSPHERE_DENSITY_AT_200KM * np.exp(
                -(altitude - ATMOSPHERE_BOUNDARY_HIGH) / ATMOSPHERE_SCALE_HEIGHT_HIGH
            )

        drag_force = 0.5 * rho * velocity**2 * area * self.atmospheric_drag_coefficient
        acceleration = drag_force / mass

        return {
            "drag_force": drag_force,
            "acceleration": acceleration,
            "density": rho,
        }

    def calculate_third_body_effect(
        self,
        r_satellite: np.ndarray,
        r_third_body: np.ndarray,
        mass_third_body: float,
    ) -> np.ndarray:
        """Calculate gravitational acceleration from a third body.

        Args:
            r_satellite: Satellite position vector (m).
            r_third_body: Third body position vector (m).
            mass_third_body: Third body mass (kg).

        Returns:
            Acceleration vector (m/s²), shape (3,).
        """
        r_rel = r_third_body - r_satellite
        r_rel_mag = np.linalg.norm(r_rel)

        if r_rel_mag == 0:
            logger.warning("Third body at same position as satellite; returning zero acceleration.")
            return np.zeros(3)

        return GRAVITATIONAL_CONSTANT * mass_third_body * r_rel / r_rel_mag**3

    def calculate_total_perturbation(
        self,
        orbit_params: dict,
        spacecraft_params: dict,
        environment_params: dict,
    ) -> dict:
        """Calculate combined effect of all perturbation sources.

        Args:
            orbit_params: Must include position_vector, inclination; optionally
                altitude, velocity, period.
            spacecraft_params: Should include area, mass.
            environment_params: Should include distance_from_sun; optionally
                third_bodies list.

        Returns:
            Dictionary with delta_v_per_orbit, lifetime_reduction,
            orbit_precession, and individual components.
        """
        total_perturbation: dict = {
            "delta_v_per_orbit": 0.0,
            "lifetime_reduction": 0.0,
            "orbit_precession": 0.0,
            "components": {},
        }

        # --- J2 ---
        j2_effect = self.calculate_J2_perturbation(
            orbit_params["position_vector"],
            orbit_params["inclination"],
        )
        total_perturbation["components"]["j2"] = j2_effect
        total_perturbation["orbit_precession"] += j2_effect["delta_omega"]

        # --- Solar Radiation Pressure ---
        if "area" in spacecraft_params and "mass" in spacecraft_params:
            solar_effect = self.calculate_solar_radiation(
                spacecraft_params["area"],
                spacecraft_params["mass"],
                environment_params.get("distance_from_sun", 1.0),
            )
            total_perturbation["components"]["solar_radiation"] = solar_effect
            total_perturbation["delta_v_per_orbit"] += solar_effect * orbit_params.get("period", 0)

        # --- Atmospheric Drag ---
        altitude = orbit_params.get("altitude", LEO_ALTITUDE_THRESHOLD + 1)
        if altitude < LEO_ALTITUDE_THRESHOLD:
            if "area" in spacecraft_params and "mass" in spacecraft_params:
                drag_effect = self.calculate_atmospheric_drag(
                    altitude,
                    orbit_params["velocity"],
                    spacecraft_params["area"],
                    spacecraft_params["mass"],
                )
                total_perturbation["components"]["atmospheric_drag"] = drag_effect
                total_perturbation["delta_v_per_orbit"] += (
                    drag_effect["acceleration"] * orbit_params.get("period", 0)
                )

                if drag_effect["acceleration"] > 0:
                    lifetime_years = (
                        0.5 * altitude / (drag_effect["acceleration"] * SECONDS_PER_YEAR)
                    )
                    total_perturbation["lifetime_reduction"] = lifetime_years

        # --- Third Body ---
        if self.third_body_effect and "third_bodies" in environment_params:
            third_body_acc = np.zeros(3)
            for body in environment_params["third_bodies"]:
                acc = self.calculate_third_body_effect(
                    orbit_params["position_vector"],
                    body["position"],
                    body["mass"],
                )
                third_body_acc += acc

            total_perturbation["components"]["third_body"] = {
                "acceleration": float(np.linalg.norm(third_body_acc))
            }
            total_perturbation["delta_v_per_orbit"] += (
                np.linalg.norm(third_body_acc) * orbit_params.get("period", 0)
            )

        return total_perturbation


# =============================================================================
# Validation Helpers
# =============================================================================


def _validate_positive(value: float, name: str) -> None:
    """Raise ValueError if *value* is not positive."""
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")
