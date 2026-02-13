"""
Orbital Mission Planner - Constants & Data Module

Contains all physical constants, planetary data, rocket engine databases,
UI style definitions, and configuration values used throughout the application.
"""

import numpy as np

# =============================================================================
# Physical Constants
# =============================================================================

MU_SUN: float = 1.327e20  # Sun's gravitational parameter (m^3/s^2)
MU_EARTH: float = 3.986004418e14  # Earth's gravitational parameter (m^3/s^2)
AU_TO_M: float = 1.496e11  # 1 Astronomical Unit in meters
G0: float = 9.81  # Standard gravitational acceleration (m/s^2)
R_EARTH: float = 6378137.0  # Earth's equatorial radius (m)
GRAVITATIONAL_CONSTANT: float = 6.67430e-11  # Newton's gravitational constant (m^3 kg^-1 s^-2)

# J2 perturbation coefficient (Earth's oblateness)
J2_COEFFICIENT: float = 1.08263e-3

# Solar radiation pressure at 1 AU (N/m^2)
SOLAR_RADIATION_PRESSURE: float = 4.56e-6

# Default atmospheric drag coefficient for spacecraft
DEFAULT_DRAG_COEFFICIENT: float = 2.2

# Gravity assist simplified boost factor (fraction of orbital velocity)
GRAVITY_ASSIST_BOOST_FACTOR: float = 0.3

# Simplified J2 acceleration magnitude (m/s^2)
J2_SIMPLIFIED_ACCELERATION: float = 1e-6

# =============================================================================
# Time Constants
# =============================================================================

SECONDS_PER_DAY: int = 86400
SECONDS_PER_YEAR: int = 86400 * 365
DAYS_PER_YEAR: float = 365.25
EARTH_ORBITAL_PERIOD_DAYS: float = 365.25
MARS_ORBITAL_PERIOD_DAYS: float = 687.0

# =============================================================================
# Atmospheric Model Constants
# =============================================================================

SEA_LEVEL_DENSITY: float = 1.225  # kg/m^3
ATMOSPHERE_BOUNDARY_LOW: float = 100_000  # 100 km (m)
ATMOSPHERE_BOUNDARY_HIGH: float = 200_000  # 200 km (m)
ATMOSPHERE_SCALE_HEIGHT_LOW: float = 8500  # Scale height below 100 km (m)
ATMOSPHERE_SCALE_HEIGHT_MID: float = 15_000  # Scale height 100-200 km (m)
ATMOSPHERE_SCALE_HEIGHT_HIGH: float = 30_000  # Scale height above 200 km (m)
ATMOSPHERE_DENSITY_AT_100KM: float = 1e-7  # kg/m^3
ATMOSPHERE_DENSITY_AT_200KM: float = 1e-10  # kg/m^3

# LEO altitude threshold for drag calculations (m)
LEO_ALTITUDE_THRESHOLD: float = 1_000_000  # 1000 km

# =============================================================================
# API Configuration
# =============================================================================

API_TIMEOUT_DEFAULT: int = 10  # seconds
API_TIMEOUT_ISS: int = 5  # seconds
API_MIN_REQUEST_INTERVAL: float = 1.0  # minimum seconds between API requests

# API URLs
NOAA_SOLAR_WIND_URL: str = "https://services.swpc.noaa.gov/json/solar-wind/mag-2-day.json"
NOAA_XRAY_FLUX_URL: str = "https://services.swpc.noaa.gov/json/goes/primary/xrays-7-day.json"
ISS_LOCATION_URL: str = "http://api.open-notify.org/iss-now.json"

# Default fallback values for space weather
DEFAULT_SOLAR_WIND_SPEED: float = 450.7  # km/s
DEFAULT_SOLAR_WIND_DENSITY: float = 5.2  # n/cm^3
DEFAULT_XRAY_FLUX: str = "B2.1"
DEFAULT_GEOMAGNETIC_ACTIVITY: str = "Kp3"

# =============================================================================
# Mission Cost Constants
# =============================================================================

FUEL_COST_PER_KG: float = 1000.0  # USD/kg (mission-level estimate)
OPERATION_COST_PER_DAY: float = 50_000.0  # USD/day
DEFAULT_SUCCESS_PROBABILITY: float = 0.95

# =============================================================================
# Visualization Constants
# =============================================================================

ORBIT_PLOT_POINTS: int = 300  # Number of points for orbit drawing
ORBIT_3D_POINTS: int = 100
ANIMATION_FRAMES: int = 100
ANIMATION_INTERVAL_MS: int = 50
PLOT_MARGIN_FACTOR: float = 1.1
PLOT_MARGIN_FACTOR_WIDE: float = 1.2
SUN_PLOT_RADIUS: float = 0.15  # AU
PLANET_PLOT_SCALE: float = 0.08  # AU
VISUAL_INCLINATION_3D: float = 0.1  # radians, small tilt for 3D visual effect

# =============================================================================
# Fuel Prices (USD per kg of propellant)
# =============================================================================

FUEL_PRICES: dict[str, float] = {
    "LOX/RP-1": 2.5,   # LOX: ~$0.5/kg, RP-1: ~$2/kg
    "LOX/LH2": 8.0,    # LOX: ~$0.5/kg, LH2: ~$7.5/kg
    "LOX/LNG": 3.0,    # LOX: ~$0.5/kg, LNG: ~$2.5/kg
}

# =============================================================================
# Planetary Orbital Radii (meters)
# =============================================================================

PLANETS: dict[str, float] = {
    "Mercury": 0.387 * AU_TO_M,
    "Venus": 0.723 * AU_TO_M,
    "Earth": 1.0 * AU_TO_M,
    "Mars": 1.524 * AU_TO_M,
    "Jupiter": 5.204 * AU_TO_M,
    "Saturn": 9.582 * AU_TO_M,
    "Uranus": 19.191 * AU_TO_M,
    "Neptune": 30.07 * AU_TO_M,
}

# =============================================================================
# Transfer Types
# =============================================================================

TRANSFER_TYPES: dict[str, str] = {
    "Hohmann": "Classic minimum energy transfer",
    "Bi-elliptic": "Three-impulse transfer via higher orbit",
    "Gravity Assist": "Using planetary gravity for acceleration",
}

# =============================================================================
# UI Style Definitions (Dark Theme)
# =============================================================================

STYLES: dict = {
    "bg_color": "#1e1e2e",      # Dark background
    "frame_bg": "#2a2a3c",      # Frame background
    "fg_color": "#ffffff",      # White text color
    "accent_color": "#61afef",  # Accent color (blue)
    "button_bg": "#3b3b4f",     # Button background
    "button_fg": "#ffffff",     # Button text color
    "button_color": "#4CAF50",  # Button active color (green)
    "plot_bg": "#2a2a3c",       # Plot background
    "grid_color": "#3b3b4f",    # Grid color
    "text_size_small": 10,
    "text_size_normal": 12,
    "text_size_large": 14,
    "text_size_title": 16,
}

# =============================================================================
# Detailed Planet Information
# =============================================================================

PLANET_INFO: dict = {
    "Mercury": {
        "mass": "3.285 × 10^23 kg",
        "diameter": "4,879 km",
        "orbital_period": "88 days",
        "surface_temp": "-180°C to 430°C",
        "atmosphere": "Minimal - Sodium, Potassium",
        "interesting_fact": "The smallest planet with the most eccentric orbit",
        "color": "#A0522D",
        "magnetic_field": "Very weak, 1.1% of Earth's",
        "surface_gravity": "3.7 m/s²",
        "escape_velocity": "4.3 km/s",
        "atmospheric_pressure": "≈0 atm",
        "moons": "0",
        "surface_features": "Heavily cratered, Caloris Basin, Scarps",
        "atmospheric_composition": {
            "O2": "42%",
            "Na": "29%",
            "H2": "22%",
            "He": "6%",
            "K": "1%",
        },
        "magnetic_field_strength": "0.0011 Earth's",
        "radiation_levels": "High due to lack of atmosphere",
    },
    "Venus": {
        "mass": "4.867 × 10^24 kg",
        "diameter": "12,104 km",
        "orbital_period": "225 days",
        "surface_temp": "462°C",
        "atmosphere": "96% Carbon dioxide",
        "interesting_fact": "Rotates backwards compared to most planets",
        "color": "#DEB887",
        "magnetic_field": "No internal magnetic field",
        "surface_gravity": "8.87 m/s²",
        "escape_velocity": "10.36 km/s",
        "atmospheric_pressure": "92 atm",
        "moons": "0",
        "surface_features": "Volcanic plains, Maxwell Montes, Ishtar Terra",
        "atmospheric_composition": {
            "CO2": "96.5%",
            "N2": "3.5%",
            "SO2": "0.015%",
        },
        "magnetic_field_strength": "0.000001 Earth's",
        "radiation_levels": "Low due to thick atmosphere",
    },
    "Earth": {
        "mass": "5.972 × 10^24 kg",
        "diameter": "12,742 km",
        "orbital_period": "365.25 days",
        "surface_temp": "-88°C to 58°C",
        "atmosphere": "78% Nitrogen, 21% Oxygen",
        "interesting_fact": "Only known planet with liquid water on surface",
        "color": "#4169E1",
        "magnetic_field": "Strong dipole field",
        "surface_gravity": "9.81 m/s²",
        "escape_velocity": "11.2 km/s",
        "atmospheric_pressure": "1 atm",
        "moons": "1",
        "surface_features": "Oceans, continents, mountains, valleys",
        "atmospheric_composition": {
            "N2": "78%",
            "O2": "21%",
            "Ar": "0.93%",
            "CO2": "0.04%",
        },
        "magnetic_field_strength": "1 Earth's",
        "radiation_levels": "Protected by magnetosphere",
    },
    "Mars": {
        "mass": "6.39 × 10^23 kg",
        "diameter": "6,779 km",
        "orbital_period": "687 days",
        "surface_temp": "-140°C to 20°C",
        "atmosphere": "95% Carbon dioxide",
        "interesting_fact": "Has the largest volcano in the solar system",
        "color": "#CD5C5C",
        "magnetic_field": "No global field, local crustal fields",
        "surface_gravity": "3.72 m/s²",
        "escape_velocity": "5.03 km/s",
        "atmospheric_pressure": "0.006 atm",
        "moons": "2",
        "surface_features": "Olympus Mons, Valles Marineris, polar ice caps",
        "atmospheric_composition": {
            "CO2": "95%",
            "N2": "2.7%",
            "Ar": "1.6%",
        },
        "magnetic_field_strength": "0.0001 Earth's",
        "radiation_levels": "High due to thin atmosphere",
    },
    "Jupiter": {
        "mass": "1.898 × 10^27 kg",
        "diameter": "139,820 km",
        "orbital_period": "11.86 years",
        "surface_temp": "-110°C",
        "atmosphere": "90% Hydrogen, 10% Helium",
        "interesting_fact": "Has the Great Red Spot storm for over 400 years",
        "color": "#DEB887",
        "magnetic_field": "Strongest in solar system",
        "surface_gravity": "24.79 m/s²",
        "escape_velocity": "59.5 km/s",
        "atmospheric_pressure": "Unknown atm",
        "moons": "79",
        "surface_features": "Great Red Spot, bands of clouds",
        "atmospheric_composition": {
            "H2": "90%",
            "He": "10%",
        },
        "magnetic_field_strength": "14 Earth's",
        "radiation_levels": "Extreme in radiation belts",
    },
    "Saturn": {
        "mass": "5.683 × 10^26 kg",
        "diameter": "116,460 km",
        "orbital_period": "29.45 years",
        "surface_temp": "-140°C",
        "atmosphere": "96% Hydrogen, 3% Helium",
        "interesting_fact": "Has the most extensive ring system",
        "color": "#F4A460",
        "magnetic_field": "Strong, similar to Earth's",
        "surface_gravity": "10.44 m/s²",
        "escape_velocity": "35.5 km/s",
        "atmospheric_pressure": "Unknown atm",
        "moons": "82",
        "surface_features": "Ring system, hexagonal polar vortex",
        "atmospheric_composition": {
            "H2": "96%",
            "He": "3%",
            "Other": "1%",
        },
        "magnetic_field_strength": "0.21 Earth's",
        "radiation_levels": "High in radiation belts",
    },
    "Uranus": {
        "mass": "8.681 × 10^25 kg",
        "diameter": "50,724 km",
        "orbital_period": "84 years",
        "surface_temp": "-195°C",
        "atmosphere": "83% Hydrogen, 15% Helium",
        "interesting_fact": "Rotates on its side",
        "color": "#87CEEB",
        "magnetic_field": "Tilted 59° from rotation axis",
        "surface_gravity": "8.69 m/s²",
        "escape_velocity": "21.3 km/s",
        "atmospheric_pressure": "Unknown atm",
        "moons": "27",
        "surface_features": "Blue-green atmosphere, dark rings",
        "atmospheric_composition": {
            "H2": "83%",
            "He": "15%",
            "CH4": "2%",
        },
        "magnetic_field_strength": "0.23 Earth's",
        "radiation_levels": "Moderate in radiation belts",
    },
    "Neptune": {
        "mass": "1.024 × 10^26 kg",
        "diameter": "49,244 km",
        "orbital_period": "165 years",
        "surface_temp": "-200°C",
        "atmosphere": "80% Hydrogen, 19% Helium",
        "interesting_fact": "Has the strongest winds in the solar system",
        "color": "#4169E1",
        "magnetic_field": "Similar to Uranus",
        "surface_gravity": "11.15 m/s²",
        "escape_velocity": "23.5 km/s",
        "atmospheric_pressure": "Unknown atm",
        "moons": "14",
        "surface_features": "Great Dark Spot, bands of clouds",
        "atmospheric_composition": {
            "H2": "80%",
            "He": "19%",
            "CH4": "1%",
        },
        "magnetic_field_strength": "0.27 Earth's",
        "radiation_levels": "Moderate in radiation belts",
    },
}

# =============================================================================
# Rocket Engines Database
# =============================================================================

ROCKET_ENGINES: dict = {
    "Merlin 1D": {
        "isp_vacuum": 348,          # seconds
        "isp_sea_level": 282,
        "thrust_vacuum": 981_000,   # Newton
        "thrust_sea_level": 845_000,
        "mass": 470,                # kg
        "fuel_type": "LOX/RP-1",
        "manufacturer": "SpaceX",
        "cost_per_engine": 1_000_000,  # USD
    },
    "RS-25": {
        "isp_vacuum": 452,
        "isp_sea_level": 366,
        "thrust_vacuum": 2_279_000,
        "thrust_sea_level": 1_859_000,
        "mass": 3527,
        "fuel_type": "LOX/LH2",
        "manufacturer": "Aerojet Rocketdyne",
        "cost_per_engine": 40_000_000,
    },
    "BE-4": {
        "isp_vacuum": 350,
        "isp_sea_level": 310,
        "thrust_vacuum": 2_400_000,
        "thrust_sea_level": 2_200_000,
        "mass": 2200,
        "fuel_type": "LOX/LNG",
        "manufacturer": "Blue Origin",
        "cost_per_engine": 8_000_000,
    },
    "RD-180": {
        "isp_vacuum": 338,
        "isp_sea_level": 311,
        "thrust_vacuum": 4_152_000,
        "thrust_sea_level": 3_830_000,
        "mass": 5480,
        "fuel_type": "LOX/RP-1",
        "manufacturer": "NPO Energomash",
        "cost_per_engine": 25_000_000,
    },
}

# =============================================================================
# Fallback Data (used when APIs are unavailable)
# =============================================================================

SPACE_WEATHER_DATA: dict = {
    "solar_wind_speed": DEFAULT_SOLAR_WIND_SPEED,
    "solar_wind_density": DEFAULT_SOLAR_WIND_DENSITY,
    "solar_x_ray_flux": DEFAULT_XRAY_FLUX,
    "geomagnetic_activity": DEFAULT_GEOMAGNETIC_ACTIVITY,
    "last_updated": "2024-03-21 10:30 UTC",
}

ACTIVE_MISSIONS: dict = {
    "ISS": {
        "altitude": 408,      # km
        "velocity": 7.66,     # km/s
        "crew": 7,
        "next_event": "Cargo resupply mission in 5 days",
    },
    "James Webb": {
        "distance_from_earth": 1.5e6,  # km
        "status": "Operational",
        "current_observation": "Deep field imaging",
    },
    "Perseverance": {
        "location": "Jezero Crater",
        "status": "Active",
        "last_activity": "Rock sample collection",
    },
}
