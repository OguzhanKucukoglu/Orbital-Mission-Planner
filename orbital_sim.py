import numpy as np
import matplotlib.pyplot as plt
from tkinter import Tk, ttk, messagebox, StringVar, DoubleVar, IntVar, BooleanVar, BOTH, X, Y, TOP, LEFT, RIGHT, BOTTOM, HORIZONTAL, VERTICAL, NW, SW, SE, NE, N, S, E, W, Text, Canvas, END
import time
import requests
from datetime import datetime
import threading
from matplotlib.animation import FuncAnimation
import ttkthemes as ttkth
import random
import json
import os
from dotenv import load_dotenv
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# Load environment variables from .env file
load_dotenv()

# Get API keys from environment variables
NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")
N2YO_API_KEY = os.getenv("N2YO_API_KEY", None)

# Sun's gravitational parameter (m^3/s^2)
mu_sun = 1.327e20  

# Converting distances from AU to meters
AU_TO_M = 1.496e11  # 1 Astronomical Unit (m)

# Orbital radii of planets (m) and velocities (m/s)
planets = {
    "Mercury": 0.387 * AU_TO_M,
    "Venus": 0.723 * AU_TO_M,
    "Earth": 1.0 * AU_TO_M,
    "Mars": 1.524 * AU_TO_M,
    "Jupiter": 5.204 * AU_TO_M,
    "Saturn": 9.582 * AU_TO_M,
    "Uranus": 19.191 * AU_TO_M,
    "Neptune": 30.07 * AU_TO_M
}

# Transfer types
TRANSFER_TYPES = {
    "Hohmann": "Classic minimum energy transfer",
    "Bi-elliptic": "Three-impulse transfer via higher orbit",
    "Gravity Assist": "Using planetary gravity for acceleration"
}

# Style definitions
STYLES = {
    "bg_color": "#1e1e2e",  # Dark background
    "frame_bg": "#2a2a3c",   # Frame background
    "fg_color": "#ffffff",   # White text color
    "accent_color": "#61afef", # Accent color
    "button_bg": "#3b3b4f",  # Button background
    "button_fg": "#ffffff",  # Button text color
    "button_color": "#4CAF50",  # Button active color (green)
    "plot_bg": "#2a2a3c",    # Plot background
    "grid_color": "#3b3b4f", # Grid color
    "text_size_small": 10,   # Small text size
    "text_size_normal": 12,  # Normal text size
    "text_size_large": 14,   # Large text size
    "text_size_title": 16,   # Title text size
}

# Planet information
PLANET_INFO = {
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
            "K": "1%"
        },
        "magnetic_field_strength": "0.0011 Earth's",
        "radiation_levels": "High due to lack of atmosphere"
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
            "SO2": "0.015%"
        },
        "magnetic_field_strength": "0.000001 Earth's",
        "radiation_levels": "Low due to thick atmosphere"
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
            "CO2": "0.04%"
        },
        "magnetic_field_strength": "1 Earth's",
        "radiation_levels": "Protected by magnetosphere"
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
            "Ar": "1.6%"
        },
        "magnetic_field_strength": "0.0001 Earth's",
        "radiation_levels": "High due to thin atmosphere"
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
            "He": "10%"
        },
        "magnetic_field_strength": "14 Earth's",
        "radiation_levels": "Extreme in radiation belts"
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
            "Other": "1%"
        },
        "magnetic_field_strength": "0.21 Earth's",
        "radiation_levels": "High in radiation belts"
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
            "CH4": "2%"
        },
        "magnetic_field_strength": "0.23 Earth's",
        "radiation_levels": "Moderate in radiation belts"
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
            "CH4": "1%"
        },
        "magnetic_field_strength": "0.27 Earth's",
        "radiation_levels": "Moderate in radiation belts"
    }
}

# Rocket engines database
ROCKET_ENGINES = {
    "Merlin 1D": {
        "isp_vacuum": 348,  # seconds
        "isp_sea_level": 282,
        "thrust_vacuum": 981000,  # Newton
        "thrust_sea_level": 845000,
        "mass": 470,  # kg
        "fuel_type": "LOX/RP-1",
        "manufacturer": "SpaceX",
        "cost_per_engine": 1000000  # USD
    },
    "RS-25": {
        "isp_vacuum": 452,
        "isp_sea_level": 366,
        "thrust_vacuum": 2279000,
        "thrust_sea_level": 1859000,
        "mass": 3527,
        "fuel_type": "LOX/LH2",
        "manufacturer": "Aerojet Rocketdyne",
        "cost_per_engine": 40000000
    },
    "BE-4": {
        "isp_vacuum": 350,
        "isp_sea_level": 310,
        "thrust_vacuum": 2400000,
        "thrust_sea_level": 2200000,
        "mass": 2200,
        "fuel_type": "LOX/LNG",
        "manufacturer": "Blue Origin",
        "cost_per_engine": 8000000
    },
    "RD-180": {
        "isp_vacuum": 338,
        "isp_sea_level": 311,
        "thrust_vacuum": 4152000,
        "thrust_sea_level": 3830000,
        "mass": 5480,
        "fuel_type": "LOX/RP-1",
        "manufacturer": "NPO Energomash",
        "cost_per_engine": 25000000
    }
}

# Fixed values for real-time space data (real APIs will be added)
SPACE_WEATHER_DATA = {
    "solar_wind_speed": 450.7,  # km/s
    "solar_wind_density": 5.2,  # n/cm³
    "solar_x_ray_flux": "B2.1",
    "geomagnetic_activity": "Kp3",
    "last_updated": "2024-03-21 10:30 UTC"
}

ACTIVE_MISSIONS = {
    "ISS": {
        "altitude": 408,  # km
        "velocity": 7.66,  # km/s
        "crew": 7,
        "next_event": "Cargo resupply mission in 5 days"
    },
    "James Webb": {
        "distance_from_earth": 1.5e6,  # km
        "status": "Operational",
        "current_observation": "Deep field imaging"
    },
    "Perseverance": {
        "location": "Jezero Crater",
        "status": "Active",
        "last_activity": "Rock sample collection"
    }
}

class SpaceDataAPI:
    """API class for retrieving space data"""
    
    def __init__(self, nasa_api_key=None, n2yo_api_key=None):
        # Use global environment variables if not provided
        self.nasa_api_key = nasa_api_key or NASA_API_KEY
        self.n2yo_api_key = n2yo_api_key or N2YO_API_KEY
        
    def get_space_weather(self):
        """Get current data from NOAA Space Weather API"""
        try:
            # Get main space weather data
            url = "https://services.swpc.noaa.gov/json/solar-wind/mag-2-day.json"
            response = requests.get(url, timeout=10)
            
            # Get X-ray flux data
            xray_data = self.get_xray_flux()
            
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:
                    latest_data = data[-1]
                    return {
                        "solar_wind_speed": float(latest_data.get("speed", 450.7)),
                        "solar_wind_density": float(latest_data.get("density", 5.2)),
                        "magnetic_field": float(latest_data.get("bz", 0)),
                        "temperature": float(latest_data.get("temperature", 0)),
                        "solar_x_ray_flux": xray_data["flux_level"],
                        "geomagnetic_activity": latest_data.get("kp_index", "Kp3"),
                        "last_updated": latest_data.get("time_tag", 
                            datetime.now().strftime("%Y-%m-%d %H:%M UTC"))
                    }
            
            # Default values
            return {
                "solar_wind_speed": 450.7,
                "solar_wind_density": 5.2,
                "magnetic_field": 0,
                "temperature": 0,
                "solar_x_ray_flux": "B2.1",
                "geomagnetic_activity": "Kp3",
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }
            
        except Exception as e:
            print(f"Uzay hava durumu verisi alınamadı: {str(e)}")
            print(f"Could not get space weather data: {str(e)}")
            return {
                "solar_wind_speed": 450.7,
                "solar_wind_density": 5.2,
                "magnetic_field": 0,
                "temperature": 0,
                "solar_x_ray_flux": "B2.1",
                "geomagnetic_activity": "Kp3",
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }

    def get_iss_location(self):
        """Get real-time location of the ISS"""
        try:
            url = "http://api.open-notify.org/iss-now.json"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data and "iss_position" in data: # Data validation
                    return {
                        "latitude": float(data["iss_position"].get("latitude", 0)),
                        "longitude": float(data["iss_position"].get("longitude", 0)),
                        "timestamp": data.get("timestamp", 
                            int(datetime.now().timestamp()))
                    }
            
            # Return default values if API doesn't respond
            return {
                "latitude": 0,
                "longitude": 0,
                "timestamp": int(datetime.now().timestamp())
            }
            
        except Exception as e:
            print(f"ISS konum verisi alınamadı: {str(e)}")
            print(f"Could not get ISS location data: {str(e)}")
            # Return default values in case of error
            return {
                "latitude": 0,
                "longitude": 0,
                "timestamp": int(datetime.now().timestamp())
            }

    def get_iss_data(self):
        """Get ISS data"""
        try:
            # First get location information
            location = self.get_iss_location()
            
            # Add other data
            return {
                "altitude": 408,  # Fixed value
                "velocity": 7.66,  # Fixed value
                "crew": 7,        # Fixed value
                "latitude": location.get("latitude", 0),
                "longitude": location.get("longitude", 0),
                "next_event":"Crew change next month",
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }
            
        except Exception as e:
            print(f"ISS verisi alınamadı: {str(e)}")
            print(f"Could not get ISS data: {str(e)}")
            # Return default values in case of error
            return {
                "altitude": 408,
                "velocity": 7.66,
                "crew": 7,
                "latitude": 0,
                "longitude": 0,
                "next_event": "Veri alınamadı",
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }

    def get_jwst_data(self):
        """Get James Webb Telescope data"""
        try:
            # Fixed values for now
            return {
                "distance_from_earth": 1.5e6,
                "status": "Active",
                "current_observation": "Deep space observation",
                "temperature": "-233°C",
                "fuel_remaining": "20 years estimated",
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }
        except Exception as e:
            print(f"Could not get JWST data: {str(e)}")
            # Return default values in case of error
            return {
                "distance_from_earth": 1.5e6,
                "status": "Unknown",
                "current_observation": "Data unavailable",
                "temperature": "Unknown",
                "fuel_remaining": "Unknown",
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }

    def get_mars_missions(self):
        """Get Mars mission data"""
        try:
            # Using fixed values for now
            return {
                "location": "Jezero Crater",
                "status": "Active",
                "last_activity": "Rock sample collection",
                "temperature": "-63°C",
                "distance_traveled": "12.8 km"
            }
        except Exception as e:
            print(f"Could not get Mars mission data: {str(e)}")
            return ACTIVE_MISSIONS["Perseverance"]

    def get_nasa_data(self):
        pass

    def get_satellite_data(self, sat_id, lat=0, lng=0, alt=0):
        pass

    def calculate_detailed_fuel(self, delta_v, payload_mass):
        """Detailed fuel calculations"""
        results = {}
        
        # Calculate for each engine type
        for engine_name, engine_data in ROCKET_ENGINES.items():
            # Single and multi-stage calculations
            single_stage = calculate_fuel_requirements(engine_name, delta_v, payload_mass, 1)
            multi_stage = optimize_stages(engine_name, delta_v, payload_mass)
            
            results[engine_name] = {
                "single_stage": single_stage,
                "optimized": multi_stage, 
                "fuel_cost": calculate_fuel_cost(multi_stage["total_fuel_mass"], 
                                               engine_data["fuel_type"]),
                "efficiency": multi_stage["total_cost"] / payload_mass
            }
        
        return results

    def get_xray_flux(self):
        """GOES X-Ray Flux verilerini al"""
        try:
            url = f"https://services.swpc.noaa.gov/json/goes/primary/xrays-7-day.json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:
                    latest = data[-1]
                    return {
                        "flux_level": latest.get("observed_flux", "B2.1"),
                        "timestamp": latest.get("time_tag", 
                            datetime.now().strftime("%Y-%m-%d %H:%M UTC"))
                    }
            
            return {
                "flux_level": "B2.1",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }
            
        except Exception as e:
            print(f"X-Ray Flux verisi alınamadı: {str(e)}")
            return {
                "flux_level": "B2.1",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
            }

def calculate_hohmann(r1, r2):
    """Hohmann transfer parametrelerini hesapla"""
    a_transfer = (r1 + r2) / 2
    T_transfer = np.pi * np.sqrt(a_transfer**3 / mu_sun)
    
    v1 = np.sqrt(mu_sun / r1)
    v2 = np.sqrt(mu_sun / r2)
    v_p = np.sqrt(mu_sun * (2/r1 - 1/a_transfer))
    v_a = np.sqrt(mu_sun * (2/r2 - 1/a_transfer))
    
    dv1 = v_p - v1
    dv2 = v2 - v_a
    
    return {
        "transfer_time": T_transfer,
        "delta_v": abs(dv1) + abs(dv2),
        "a_transfer": a_transfer
    }

def calculate_bi_elliptic(r1, r2, r_max=None):
    """Bi-eliptik transfer parametrelerini hesapla"""
    if r_max is None:
        r_max = max(r1, r2) * 2
    
    # First half of transfer (r1 to r_max)
    a1 = (r1 + r_max) / 2
    v1 = np.sqrt(mu_sun / r1)
    v_p1 = np.sqrt(mu_sun * (2/r1 - 1/a1))
    v_a1 = np.sqrt(mu_sun * (2/r_max - 1/a1))
    dv1 = v_p1 - v1
    
    # Second half of transfer (r_max to r2)
    a2 = (r_max + r2) / 2
    v2 = np.sqrt(mu_sun / r2)
    v_p2 = np.sqrt(mu_sun * (2/r_max - 1/a2))
    v_a2 = np.sqrt(mu_sun * (2/r2 - 1/a2))
    dv2 = v_a2 - v_p2
    
    # Transfer times
    T1 = np.pi * np.sqrt(a1**3 / mu_sun)
    T2 = np.pi * np.sqrt(a2**3 / mu_sun)
    
    return {
        "transfer_time": T1 + T2,
        "delta_v": abs(dv1) + abs(v_p2 - v_a1) + abs(dv2),
        "a_transfer1": a1,
        "a_transfer2": a2,
        "r_max": r_max
    }

def calculate_gravity_assist(r1, r2, assist_planet):
    """Calculate gravity-assist transfer parameters"""
    # This is a simplified calculation
    assist_radius = planets[assist_planet]
    
    # First leg: from r1 to assist planet
    leg1 = calculate_hohmann(r1, assist_radius)
    
    # Second leg: from assist planet to r2
    leg2 = calculate_hohmann(assist_radius, r2)
    
    # Gravity assist can provide a velocity boost (simplified calculation)
    velocity_boost = np.sqrt(mu_sun / assist_radius) * 0.3  # 30% boost (simplified)
    
    return {
        "transfer_time": leg1["transfer_time"] + leg2["transfer_time"],
        "delta_v": leg1["delta_v"] + leg2["delta_v"] - velocity_boost,
        "assist_planet": assist_planet,
        "velocity_boost": velocity_boost,
        "r_infinity": assist_radius  # Added 'r_infinity' key
    }

def calculate_fuel_requirements(engine_name, delta_v, payload_mass, stages=1):
    """Calculate fuel requirements"""
    engine = ROCKET_ENGINES[engine_name]
    g0 = 9.81  # m/s^2
    
    total_fuel_mass = 0
    total_cost = 0
    stage_results = []
    
    delta_v_per_stage = delta_v / stages
    current_mass = payload_mass
    
    for stage in range(stages):
        isp = engine["isp_vacuum"] if stage > 0 else engine["isp_sea_level"]
        mass_ratio = np.exp(delta_v_per_stage / (isp * g0))
        
        dry_mass = engine["mass"]  
        initial_mass = (current_mass + dry_mass) * mass_ratio
        fuel_mass = initial_mass - current_mass - dry_mass
        
        engine_cost = engine["cost_per_engine"]
        fuel_cost = calculate_fuel_cost(fuel_mass, engine["fuel_type"])
        stage_cost = engine_cost + fuel_cost
        
        stage_results.append({
            "stage": stage + 1,
            "fuel_mass": fuel_mass,
            "dry_mass": dry_mass,
            "initial_mass": initial_mass,
            "engine_cost": engine_cost,
            "fuel_cost": fuel_cost,
            "total_stage_cost": stage_cost,
            "isp_used": isp
        })
        
        total_fuel_mass += fuel_mass
        total_cost += stage_cost
        current_mass = initial_mass
    
    return {
        "total_fuel_mass": total_fuel_mass,
        "total_cost": total_cost,
        "stages": stage_results
    }

def calculate_fuel_cost(fuel_mass, fuel_type):
    """Calculate fuel cost"""
    fuel_prices = {
        "LOX/RP-1": 2.5,  # LOX: 0.5 USD/kg, RP-1: 2 USD/kg
        "LOX/LH2": 8.0,   # LOX: 0.5 USD/kg, LH2: 7.5 USD/kg
        "LOX/LNG": 3.0    # LOX: 0.5 USD/kg, LNG: 2.5 USD/kg
    }
    
    return fuel_mass * fuel_prices[fuel_type]

def optimize_stages(engine_name, delta_v, payload_mass):
    """Optimize number of stages"""
    best_result = None
    best_cost = float('inf')
    
    for stages in range(1, 5):
        result = calculate_fuel_requirements(engine_name, delta_v, payload_mass, stages)
        if result["total_cost"] < best_cost:
            best_cost = result["total_cost"]
            best_result = result
            best_result["optimal_stages"] = stages
    
    return best_result

class OrbitalPerturbations:
    """Orbit perturbations calculation class - Extended"""
    
    def __init__(self):
        self.J2 = 1.08263e-3
        self.solar_radiation_pressure = 4.56e-6  # N/m²
        self.atmospheric_drag_coefficient = 2.2
        self.third_body_effect = True
        
    def calculate_J2_perturbation(self, r, inclination):
        """Calculate J2 perturbation"""
        R_earth = 6378137.0  
        mu = 3.986004418e14 
        
        r_mag = np.linalg.norm(r)
        
        factor = -3/2 * self.J2 * mu * R_earth**2 / r_mag**4
        
        delta_omega = factor * np.cos(inclination) 
        delta_w = factor * (2.5 * np.sin(inclination)**2 - 2)  
        
        return {
            "delta_omega": delta_omega,
            "delta_w": delta_w
        }
    
    def calculate_solar_radiation(self, area, mass, distance_from_sun):
        """Calculate solar radiation pressure effect"""
        force = self.solar_radiation_pressure * area * (AU_TO_M / distance_from_sun)**2
        acceleration = force / mass
        return acceleration
    
    def calculate_atmospheric_drag(self, altitude, velocity, area, mass):
        """Calculate atmospheric drag effect"""
        if altitude < 100000:  # 100 km 
            rho = 1.225 * np.exp(-altitude / 8500)  # kg/m³
        elif altitude < 200000:  # 100-200 km 
            rho = 1e-7 * np.exp(-(altitude - 100000) / 15000)
        else:  # 200 km 
            rho = 1e-10 * np.exp(-(altitude - 200000) / 30000)
        
        # Drag force
        drag_force = 0.5 * rho * velocity**2 * area * self.atmospheric_drag_coefficient
        acceleration = drag_force / mass
        
        return {
            "drag_force": drag_force,
            "acceleration": acceleration,
            "density": rho
        }
    
    def calculate_third_body_effect(self, r_satellite, r_third_body, mass_third_body):
        """Calculate third-body (Moon, Sun, etc.) effect"""
        G = 6.67430e-11  # Gravitasyon constant
        
        r_rel = r_third_body - r_satellite
        r_rel_mag = np.linalg.norm(r_rel)
        
        a_third = G * mass_third_body * r_rel / r_rel_mag**3
        
        return a_third
    
    def calculate_total_perturbation(self, orbit_params, spacecraft_params, environment_params):
        """Calculate total effect of all perturbations"""
        total_perturbation = {
            "delta_v_per_orbit": 0,
            "lifetime_reduction": 0,
            "orbit_precession": 0,
            "components": {}
        }
        
        j2_effect = self.calculate_J2_perturbation(
            orbit_params["position_vector"],
            orbit_params["inclination"]
        )
        total_perturbation["components"]["j2"] = j2_effect
        total_perturbation["orbit_precession"] += j2_effect["delta_omega"]
        
        if "area" in spacecraft_params and "mass" in spacecraft_params:
            solar_effect = self.calculate_solar_radiation(
                spacecraft_params["area"],
                spacecraft_params["mass"],
                environment_params.get("distance_from_sun", 1.0)
            )
            total_perturbation["components"]["solar_radiation"] = solar_effect
            total_perturbation["delta_v_per_orbit"] += solar_effect * orbit_params.get("period", 0)
        
        if orbit_params.get("altitude", 1e6) < 1000000:  # below 1000 km
            if "area" in spacecraft_params and "mass" in spacecraft_params:
                drag_effect = self.calculate_atmospheric_drag(
                    orbit_params["altitude"],
                    orbit_params["velocity"],
                    spacecraft_params["area"],
                    spacecraft_params["mass"]
                )
                total_perturbation["components"]["atmospheric_drag"] = drag_effect
                total_perturbation["delta_v_per_orbit"] += drag_effect["acceleration"] * orbit_params.get("period", 0)
                
                if drag_effect["acceleration"] > 0:
                    lifetime_reduction = 0.5 * orbit_params["altitude"] / (drag_effect["acceleration"] * 86400 * 365)  # years
                    total_perturbation["lifetime_reduction"] = lifetime_reduction
        
        if self.third_body_effect and "third_bodies" in environment_params:
            third_body_acceleration = np.zeros(3)
            for body in environment_params["third_bodies"]:
                acc = self.calculate_third_body_effect(
                    orbit_params["position_vector"],
                    body["position"],
                    body["mass"]
                )
                third_body_acceleration += acc
            
            total_perturbation["components"]["third_body"] = {
                "acceleration": np.linalg.norm(third_body_acceleration)
            }
            total_perturbation["delta_v_per_orbit"] += np.linalg.norm(third_body_acceleration) * orbit_params.get("period", 0)
        
        return total_perturbation

class EnhancedMissionSimulation:
    """Advanced mission simulation class"""
    
    def __init__(self):
        self.perturbations = OrbitalPerturbations()
        self.time_step = 60  # seconds
        self.max_simulation_time = 86400 * 365  # 1 year
        self.trajectory_data = []
        self.events = []
        
    def simulate_mission(self, mission_params, spacecraft_params, environment_params):
        """Simulate the mission"""
        self.trajectory_data = []
        self.events = []
        
        current_time = 0
        current_position = np.array(mission_params["initial_position"])
        current_velocity = np.array(mission_params["initial_velocity"])
        current_fuel = spacecraft_params.get("initial_fuel", 1000)
        current_phase = 0
        
        phases = mission_params.get("phases", [])
        
        while current_time < self.max_simulation_time and current_phase < len(phases):
            phase = phases[current_phase]
            
            if current_time >= phase.get("start_time", 0) and current_time <= phase.get("end_time", float('inf')):
                if "maneuver" in phase and abs(current_time - phase["maneuver"]["time"]) < self.time_step:
                    delta_v = np.array(phase["maneuver"]["delta_v"])
                    current_velocity += delta_v
                    
                    fuel_consumed = self.calculate_fuel_consumption(
                        np.linalg.norm(delta_v),
                        spacecraft_params.get("engine_isp", 300),
                        spacecraft_params.get("mass", 1000)
                    )
                    current_fuel -= fuel_consumed
                    
                    self.events.append({
                        "time": current_time,
                        "type": "maneuver",
                        "delta_v": np.linalg.norm(delta_v),
                        "fuel_consumed": fuel_consumed,
                        "remaining_fuel": current_fuel
                    })
            
            if current_time >= phase.get("end_time", float('inf')):
                current_phase += 1
                self.events.append({
                    "time": current_time,
                    "type": "phase_change",
                    "new_phase": current_phase
                })
            
            orbit_params = {
                "position_vector": current_position,
                "velocity_vector": current_velocity,
                "altitude": np.linalg.norm(current_position) - 6378137.0,  # Earth's radius
                "inclination": np.arccos(current_position[2] / np.linalg.norm(current_position)),
                "velocity": np.linalg.norm(current_velocity),
                "period": 2 * np.pi * np.sqrt(np.linalg.norm(current_position)**3 / 3.986004418e14)  # Kepler period
            }
            
            perturbation = self.perturbations.calculate_total_perturbation(
                orbit_params,
                spacecraft_params,
                environment_params
            )
            
            # Calculate perturbation acceleration
            perturbation_acceleration = np.zeros(3)
            if "j2" in perturbation["components"]:
                # Calculate J2 effect vectorially (simplified)
                j2_acc = 1e-6  # Simplified value
                perturbation_acceleration += j2_acc * current_position / np.linalg.norm(current_position)
            
            if "atmospheric_drag" in perturbation["components"]:
                # Drag acceleration (opposite direction to velocity vector)
                drag_acc = perturbation["components"]["atmospheric_drag"]["acceleration"]
                perturbation_acceleration -= drag_acc * current_velocity / np.linalg.norm(current_velocity)
            
            # Gravitational acceleration (simplified)
            r_mag = np.linalg.norm(current_position)
            gravity_acceleration = -3.986004418e14 * current_position / r_mag**3
            
            # Total acceleration
            total_acceleration = gravity_acceleration + perturbation_acceleration
            
            # Update position and velocity (simple Euler integration)
            current_position += current_velocity * self.time_step
            current_velocity += total_acceleration * self.time_step
            
            # Save data
            self.trajectory_data.append({
                "time": current_time,
                "position": current_position.copy(),
                "velocity": current_velocity.copy(),
                "acceleration": total_acceleration.copy(),
                "fuel": current_fuel,
                "phase": current_phase
            })
            
            # Increment time step
            current_time += self.time_step
        
        # Return simulation results
        return {
            "trajectory": self.trajectory_data,
            "events": self.events,
            "final_position": current_position,
            "final_velocity": current_velocity,
            "remaining_fuel": current_fuel,
            "completed_phases": current_phase,
            "simulation_time": current_time
        }
    
    def calculate_fuel_consumption(self, delta_v, isp, mass):
        """Calculate fuel consumption for Delta-V"""
        g0 = 9.81  # m/s²
        # Tsiolkovsky equation
        m1 = mass * np.exp(delta_v / (isp * g0))
        fuel_consumed = m1 - mass
        return fuel_consumed
    
    def analyze_results(self, simulation_results):
        """Analyze simulation results"""
        analysis = {
            "mission_success": False,
            "fuel_efficiency": 0,
            "trajectory_efficiency": 0,
            "critical_events": [],
            "recommendations": []
        }
        
        # Check mission success
        if simulation_results["completed_phases"] >= len(simulation_results.get("mission_params", {}).get("phases", [])):
            analysis["mission_success"] = True
        
        # Fuel efficiency
        initial_fuel = simulation_results.get("spacecraft_params", {}).get("initial_fuel", 1000)
        remaining_fuel = simulation_results["remaining_fuel"]
        fuel_used = initial_fuel - remaining_fuel
        
        if fuel_used > 0:
            analysis["fuel_efficiency"] = remaining_fuel / initial_fuel
        
        # Identify critical events
        for event in simulation_results["events"]:
            if event["type"] == "maneuver" and event["remaining_fuel"] < initial_fuel * 0.1:
                analysis["critical_events"].append({
                    "time": event["time"],
                    "description": "Critical fuel level",
                    "severity": "high"
                })
        
        # Recommendations
        if analysis["fuel_efficiency"] < 0.2:
            analysis["recommendations"].append("Optimize delta-V maneuvers to improve fuel efficiency.")
        
        return analysis

# Let's ask user to select start and target planets
start_planet = "Earth"
target_planet = "Mars"

r_start = planets[start_planet]
r_target = planets[target_planet]

# Hohmann transfer orbit's semi-major axis
a_transfer = (r_start + r_target) / 2

# Transfer duration (s)
T_transfer = np.pi * np.sqrt(a_transfer**3 / mu_sun)
T_transfer_days = T_transfer / (60 * 60 * 24)  # Convert to days

# Velocity calculations (using Kepler's laws)
v_start = np.sqrt(mu_sun / r_start)  # Orbital velocity of the starting planet
v_target = np.sqrt(mu_sun / r_target)  # Orbital velocity of the target planet

# Velocities in the transfer orbit
v_perihelion = np.sqrt(mu_sun * (2/r_start - 1/a_transfer))  # Transfer's beginning
v_aphelion = np.sqrt(mu_sun * (2/r_target - 1/a_transfer))  # Transfer's end

# Delta-V calculations
delta_v1 = v_perihelion - v_start  # Delta-V for departure from the starting planet
delta_v2 = v_target - v_aphelion  # Delta-V for arrival at the target planet

# Rocket Parameters (for Saturn V)
ISP = 450  # Specific impulse (s)
G0 = 9.81  # Gravitational acceleration (m/s^2)

# Tsiolkovsky Rocket Equation for fuel calculation
def fuel_mass(m_initial, delta_v):
    return m_initial * (1 - np.exp(-delta_v / (ISP * G0)))

# Initial mass (e.g., 500,000 kg)
m_initial = 500000  # kg
fuel_needed1 = fuel_mass(m_initial, delta_v1)
fuel_needed2 = fuel_mass(m_initial - fuel_needed1, delta_v2)

def print_results():
    print(f"Hohmann Transfer Duration: {T_transfer_days:.2f} days")
    print(f"{start_planet} orbital velocity: {v_start / 1000:.2f} km/s")
    print(f"{target_planet} orbital velocity: {v_target / 1000:.2f} km/s")
    print(f"Transfer initial velocity: {v_perihelion / 1000:.2f} km/s")
    print(f"Transfer final velocity: {v_aphelion / 1000:.2f} km/s")
    print(f"Required Delta-V ({start_planet} departure): {delta_v1 / 1000:.2f} km/s")
    print(f"Required Delta-V ({target_planet} arrival): {delta_v2 / 1000:.2f} km/s")
    print(f"Fuel Requirement ({start_planet} departure): {fuel_needed1:.2f} kg")
    print(f"Fuel Requirement ({target_planet} arrival): {fuel_needed2:.2f} kg")

def plot_orbits():
    """Visualize planet orbits"""
    plt.style.use('dark_background')  # Dark theme
    fig, ax = plt.subplots(figsize=(10, 8), facecolor=STYLES["plot_bg"])
    
    # Sun
    sun = plt.Circle((0, 0), 0.15, color='#ffcc00', alpha=0.9)
    ax.add_patch(sun)
    
    # Planet colors
    planet_colors = {
        "Mercury": "#c1c1c1",  # Grey
        "Venus": "#e6c35c",    # Yellow
        "Earth": "#4f97e8",    # Blue
        "Mars": "#e67c5c",     # Red
        "Jupiter": "#e6a55c",  # Orange
        "Saturn": "#c9b174",   # Golden
        "Uranus": "#5ce6e6",   # Light blue
        "Neptune": "#5c7ce6"   # Dark blue
    }
    
    # Planet orbits
    for planet, distance in planets.items():
        # Convert to AU
        distance_au = distance / AU_TO_M
        
        circle = plt.Circle((0, 0), distance_au, fill=False, 
                          color=planet_colors.get(planet, '#ffffff'), 
                          linestyle='--', alpha=0.7, linewidth=1.5)
        ax.add_patch(circle)
        
        # Planet position (random angle)
        angle = random.uniform(0, 2*np.pi)
        x = distance_au * np.cos(angle)
        y = distance_au * np.sin(angle)
        
        # Planet size adjustments
        planet_sizes = {
            "Mercury": 0.04, "Venus": 0.05, "Earth": 0.05, "Mars": 0.04,
            "Jupiter": 0.12, "Saturn": 0.10, "Uranus": 0.07, "Neptune": 0.07
        }
        planet_size = planet_sizes.get(planet, 0.05)
        
        planet_circle = plt.Circle((x, y), planet_size, 
                                 color=planet_colors.get(planet, '#ffffff'), 
                                 alpha=0.9)
        ax.add_patch(planet_circle)
        
        # Planet label
        ax.annotate(planet, (x, y), xytext=(7, 7), textcoords="offset points",
                  color='white', fontsize=11, fontweight='bold')
    
    # Plot settings
    ax.set_xlim(-12, 12)
    ax.set_ylim(-12, 12)
    ax.set_aspect('equal')
    ax.grid(True, linestyle='--', alpha=0.4, color=STYLES["grid_color"])
    ax.set_title('Solar System Planet Orbits (AU)', fontsize=14, color='white')
    ax.set_xlabel('X (AU)', fontsize=12, color='white')
    ax.set_ylabel('Y (AU)', fontsize=12, color='white')
    ax.set_facecolor(STYLES["plot_bg"])
    
    # Adjust axis colors
    ax.spines['bottom'].set_color('white')
    ax.spines['top'].set_color('white')
    ax.spines['left'].set_color('white')
    ax.spines['right'].set_color('white')
    ax.tick_params(axis='x', colors='white')
    ax.tick_params(axis='y', colors='white')
    
    plt.tight_layout()
    return fig

class DetailedPlanetInfo(ttk.Frame):
    """Panel for planet details"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        # Split main frame into two columns
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        
        # Left panel - Visual and basic information
        self.left_frame = ttk.LabelFrame(self, text="Visual and Basic Information", 
                                       style="Custom.TLabelframe")
        self.left_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        
        # Canvas for planet visualization
        self.canvas = Canvas(self.left_frame, width=300, height=300, 
                           bg=STYLES["frame_bg"], highlightthickness=0)
        self.canvas.pack(padx=5, pady=5)
        
        # Text area for basic information
        self.basic_info = Text(self.left_frame, height=8, width=35,
                             bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                             font=("Courier", 10))
        self.basic_info.pack(padx=5, pady=5, fill=BOTH, expand=True)
        
        # Right panel - Detailed information
        self.right_frame = ttk.LabelFrame(self, text="Detailed Properties",
                                        style="Custom.TLabelframe")
        self.right_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        
        # Notebook widget for tabbed view
        self.notebook = ttk.Notebook(self.right_frame)
        self.notebook.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # Atmosphere tab
        self.atm_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.atm_frame, text="Atmosphere")
        self.atm_text = Text(self.atm_frame, height=12, width=35,
                           bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                           font=("Courier", 10))
        self.atm_text.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # Magnetic Field tab
        self.mag_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.mag_frame, text="Magnetic Field")
        self.mag_text = Text(self.mag_frame, height=12, width=35,
                           bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                           font=("Courier", 10))
        self.mag_text.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # Surface Features tab
        self.surface_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.surface_frame, text="Surface")
        self.surface_text = Text(self.surface_frame, height=12, width=35,
                               bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                               font=("Courier", 10))
        self.surface_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

    def update_planet_info(self, planet_name):
        """Update planet information"""
        planet = PLANET_INFO[planet_name]
        
        # Draw planet representation
        self.canvas.delete("all")
        radius = 120  # radius in pixels
        x, y = 150, 150  # center coordinates
        
        # Planet color
        planet_color = planet["color"]
        
        # Draw planet
        self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius,
                              fill=planet_color, outline="white")
        
        # Atmosphere effect (if present)
        atm_pressure = planet["atmospheric_pressure"]
        if atm_pressure != "Unknown atm" and not atm_pressure.startswith("≈0"):
            # Draw atmosphere layers (multiple layers for semi-transparent effect)
            for i in range(3):
                atm_radius = radius + (i+1) * 10
                # Use lighter color for each layer
                self.canvas.create_oval(x-atm_radius, y-atm_radius, 
                                      x+atm_radius, y+atm_radius,
                                      outline="#aaaaaa", 
                                      dash=(2, 4),
                                      width=1)
        
        # Update basic information
        self.basic_info.delete(1.0, END)
        basic_text = f"""Planet: {planet_name}
Mass: {planet['mass']}
Diameter: {planet['diameter']}
Orbital Period: {planet['orbital_period']}
Surface Temperature: {planet['surface_temp']}
Surface Gravity: {planet['surface_gravity']}
Escape Velocity: {planet['escape_velocity']}"""
        self.basic_info.insert(END, basic_text)
        
        # Update atmosphere information
        self.atm_text.delete(1.0, END)
        atm_text = f"""Atmospheric Pressure: {planet['atmospheric_pressure']}

Atmospheric Composition:"""
        for gas, percentage in planet['atmospheric_composition'].items():
            atm_text += f"\n{gas}: {percentage}"
        self.atm_text.insert(END, atm_text)
        
        # Update magnetic field information
        self.mag_text.delete(1.0, END)
        mag_text = f"""Magnetic Field: {planet['magnetic_field']}
Magnetic Field Strength: {planet['magnetic_field_strength']}
Radiation Levels: {planet['radiation_levels']}"""
        self.mag_text.insert(END, mag_text)
        
        # Update surface features
        self.surface_text.delete(1.0, END)
        surface_text = f"""Important Surface Features:
{planet['surface_features']}

Interesting Fact:
{planet['interesting_fact']}

Number of Moons: {planet['moons']}"""
        self.surface_text.insert(END, surface_text)

class RealTimeSpaceData(ttk.Frame):
    def __init__(self, parent, **kwargs):
        try:
            super().__init__(parent, **kwargs)
            
            self.columnconfigure(0, weight=1)
            self.columnconfigure(1, weight=1)
            
            # Space weather panel
            self.weather_frame = ttk.LabelFrame(self, text="Space Weather",
                                              style="Custom.TLabelframe")
            self.weather_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
            
            self.weather_text = Text(self.weather_frame, height=10, width=35,
                                   bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                   font=("Courier", 10))
            self.weather_text.pack(padx=5, pady=5, fill=BOTH, expand=True)
            
            # Active missions panel
            self.missions_frame = ttk.LabelFrame(self, text="Active Missions",
                                               style="Custom.TLabelframe")
            self.missions_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
            
            self.missions_text = Text(self.missions_frame, height=10, width=35,
                                    bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                    font=("Courier", 10))
            self.missions_text.pack(padx=5, pady=5, fill=BOTH, expand=True)
            
            # Control panel
            control_frame = ttk.Frame(self)
            control_frame.grid(row=1, column=0, columnspan=2, pady=5)
            
            # Update button
            self.update_button = ttk.Button(control_frame, text="Update Data",
                                          command=self.manual_update,
                                          style="Calculate.TButton")
            self.update_button.pack(side=LEFT, padx=5)
            
            # Auto update
            self.auto_update_var = BooleanVar(value=False)
            self.auto_update_check = ttk.Checkbutton(control_frame, 
                                                    text="Auto Update (60 sec)",
                                                    variable=self.auto_update_var,
                                                    command=self.toggle_auto_update)
            self.auto_update_check.pack(side=LEFT, padx=5)
            
            # Update status
            self.status_label = ttk.Label(control_frame, text="")
            self.status_label.pack(side=LEFT, padx=5)
            
            # API nesnesi
            self.api = SpaceDataAPI()
            
            # Auto update control
            self.should_update = False
            
            # Initial data update
            self.update_data()
            
        except Exception as e:
            print(f"RealTimeSpaceData başlatılamadı: {str(e)}")
            raise

    def manual_update(self):
        """Manual update"""
        try:
            self.update_button.state(['disabled'])
            self.status_label.config(text="Updating...")
            self.update_data()
            self.update_button.state(['!disabled'])
            self.status_label.config(text="Last update: " + datetime.now().strftime("%H:%M:%S"))
        except Exception as e:
            print(f"Manuel güncelleme hatası: {str(e)}")
    
    def toggle_auto_update(self):
        """Toggle auto update on/off"""
        self.should_update = self.auto_update_var.get()
        if self.should_update:
            self.schedule_update()
    
    def schedule_update(self):
        """Schedule updates over time"""
        if self.should_update:
            self.update_data()
            # call again after 60 seconds
            self.after(60000, self.schedule_update)
    
    def update_data(self):
        """Update data"""
        try:
            # Update space weather data
            weather_data = self.api.get_space_weather()
            self.weather_text.delete(1.0, END)
            weather_info = f"""Solar Wind Speed: {weather_data['solar_wind_speed']:.1f} km/s
Solar Wind Density: {weather_data['solar_wind_density']:.1f} n/cm³
Solar X-Ray Flux: {weather_data['solar_x_ray_flux']}
Geomagnetic Activity: {weather_data['geomagnetic_activity']}

Last Update: {weather_data['last_updated']}"""
            self.weather_text.insert(END, weather_info)
            
            # Update active missions
            iss_data = self.api.get_iss_data()
            jwst_data = self.api.get_jwst_data()
            mars_data = self.api.get_mars_missions()
            
            self.missions_text.delete(1.0, END)
            missions_info = "=== ISS ===\n"
            missions_info += f"Altitude: {iss_data['altitude']} km\n"
            missions_info += f"Velocity: {iss_data['velocity']} km/s\n"
            missions_info += f"Crew: {iss_data['crew']}\n"
            missions_info += f"Location: {iss_data.get('latitude', 0):.1f}°N, {iss_data.get('longitude', 0):.1f}°E\n"
            missions_info += f"Next Event: {iss_data['next_event']}\n\n"
            
            missions_info += "=== James Webb Space Telescope ===\n"
            missions_info += f"Distance from Earth: {jwst_data['distance_from_earth']:,} km\n"
            missions_info += f"Status: {jwst_data['status']}\n"
            missions_info += f"Current Observation: {jwst_data['current_observation']}\n"
            missions_info += f"Temperature: {jwst_data.get('temperature', 'Unknown')}\n"
            missions_info += f"Fuel Remaining: {jwst_data.get('fuel_remaining', 'Unknown')}\n\n"
            
            missions_info += "=== Perseverance ===\n"
            missions_info += f"Location: {mars_data['location']}\n"
            missions_info += f"Status: {mars_data['status']}\n"
            missions_info += f"Last Activity: {mars_data['last_activity']}\n"
            missions_info += f"Temperature: {mars_data.get('temperature', 'Unknown')}\n"
            missions_info += f"Distance Traveled: {mars_data.get('distance_traveled', 'Unknown')}"
            
            self.missions_text.insert(END, missions_info)
            
        except Exception as e:
            print(f"Veri güncellenirken hata oluştu: {str(e)}")
            if self.winfo_exists():  # Check if the widget is still available.
                self.status_label.config(text="Güncelleme başarısız!")

class HohmannTransferGUI:
    """Main application class"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Space Mission Planner")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Scaling factor based on screen resolution
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        
        # Scaling for high-resolution displays
        if screen_width > 1920 or screen_height > 1080:
            self.scale_factor = 1.5
        else:
            self.scale_factor = 1.0
        
        # Scale font sizes
        self.font_small = ("Arial", int(STYLES["text_size_small"] * self.scale_factor))
        self.font_normal = ("Arial", int(STYLES["text_size_normal"] * self.scale_factor))
        self.font_large = ("Arial", int(STYLES["text_size_large"] * self.scale_factor))
        self.font_title = ("Arial", int(STYLES["text_size_title"] * self.scale_factor), "bold")
        
        # Update style settings
        style = ttk.Style()
        style.configure("TLabel", font=self.font_normal)
        style.configure("TButton", font=self.font_normal)
        style.configure("Calculate.TButton", font=self.font_large)
        style.configure("TLabelframe.Label", font=self.font_large)
        
        style.configure("TFrame", background=STYLES["bg_color"])
        style.configure("TLabel", background=STYLES["bg_color"], foreground=STYLES["fg_color"])
        style.configure("TButton", background=STYLES["button_bg"], foreground=STYLES["button_fg"])
        style.configure("Calculate.TButton", font=("Arial", 11, "bold"))
        style.configure("TLabelframe", background=STYLES["bg_color"])
        style.configure("TLabelframe.Label", background=STYLES["bg_color"], 
                       foreground=STYLES["fg_color"], font=("Arial", 11, "bold"))
        style.configure("Custom.TLabelframe", background=STYLES["frame_bg"])
        style.configure("Custom.TLabelframe.Label", background=STYLES["bg_color"], 
                       foreground=STYLES["fg_color"], font=("Arial", 11, "bold"))
        
        # Customize button style
        style.configure("Calculate.TButton",
                       font=('Roboto', 11, 'bold'),
                       padding=(20, 10))
        style.map("Calculate.TButton",
                 background=[('active', STYLES["button_color"]), ('!active', STYLES["accent_color"])],
                 foreground=[('active', 'white'), ('!active', 'white')])
        
        # Customize LabelFrame style
        style.configure("Custom.TLabelframe", background=STYLES["frame_bg"])
        style.configure("Custom.TLabelframe.Label", 
                       foreground=STYLES["fg_color"],
                       background=STYLES["frame_bg"],
                       font=('Roboto', 11, 'bold'))
        
        # Main frame
        main_frame = ttk.Frame(root, padding="10", style="TFrame")
        main_frame.grid(row=0, column=0, sticky="nsew")
        root.grid_rowconfigure(0, weight=1)
        root.grid_columnconfigure(0, weight=1)
        
        # Left panel (for controls)
        left_panel = ttk.Frame(main_frame, style="TFrame")
        left_panel.grid(row=0, column=0, padx=5, sticky="nsew")
        
        # Middle panel (for results and info)
        middle_panel = ttk.Frame(main_frame, style="TFrame")
        middle_panel.grid(row=0, column=1, padx=5, sticky="nsew")
        
        # Right panel (for plotting)
        right_panel = ttk.Frame(main_frame, style="TFrame")
        right_panel.grid(row=0, column=2, padx=5, sticky="nsew")
        
        # Grid weights
        main_frame.grid_columnconfigure(0, weight=1)  # Left panel
        main_frame.grid_columnconfigure(1, weight=1)  # Middle panel
        main_frame.grid_columnconfigure(2, weight=2)  # Right panel (plotting)
        
        # LEFT PANEL CONTENT
        # Planet selection frame
        select_frame = ttk.LabelFrame(left_panel, text="Mission Parameters", 
                                    padding="10", style="Custom.TLabelframe")
        select_frame.grid(row=0, column=0, pady=5, sticky="nsew")
        
        # Font settings for labels and comboboxes
        label_font = ('Arial', 10)
        combo_font = ('Arial', 10)
        
        # Start planet selection
        ttk.Label(select_frame, text="Start Planet:", font=label_font).grid(row=0, column=0, padx=5, pady=5)
        self.start_var = StringVar(value="Earth")
        self.start_combo = ttk.Combobox(select_frame, textvariable=self.start_var, 
                                      values=list(planets.keys()), state="readonly", font=combo_font, width=15)
        self.start_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Target planet selection
        ttk.Label(select_frame, text="Target Planet:", font=label_font).grid(row=1, column=0, padx=5, pady=5)
        self.target_var = StringVar(value="Mars")
        self.target_combo = ttk.Combobox(select_frame, textvariable=self.target_var, 
                                       values=[p for p in planets.keys() if p != "Earth"],
                                       state="readonly", font=combo_font, width=15)
        self.target_combo.grid(row=1, column=1, padx=5, pady=5)
        
        # Transfer type selection
        ttk.Label(select_frame, text="Transfer Type:", font=label_font).grid(row=2, column=0, padx=5, pady=5)
        self.transfer_type = StringVar(value="Hohmann")
        self.transfer_combo = ttk.Combobox(select_frame, textvariable=self.transfer_type, 
                                         values=list(TRANSFER_TYPES.keys()),
                                         state="readonly", font=combo_font, width=15)
        self.transfer_combo.grid(row=2, column=1, padx=5, pady=5)
        
        # Assist planet selection
        ttk.Label(select_frame, text="Assist Planet:", font=label_font).grid(row=3, column=0, padx=5, pady=5)
        self.assist_var = StringVar()
        self.assist_combo = ttk.Combobox(select_frame, textvariable=self.assist_var, 
                                       values=list(planets.keys()), state="disabled", font=combo_font, width=15)
        self.assist_combo.grid(row=3, column=1, padx=5, pady=5)
        
        # Calculation button
        calc_button = ttk.Button(select_frame, text="Calculate Transfer", 
                               command=self.calculate, style="Calculate.TButton")
        calc_button.grid(row=4, column=0, columnspan=2, pady=10, padx=10, sticky="ew")
        
        # Animate button
        animate_button = ttk.Button(select_frame, text="🎬 Animate Transfer", 
                                   command=self.start_animation, style="Calculate.TButton")
        animate_button.grid(row=5, column=0, columnspan=2, pady=5, padx=10, sticky="ew")
        
        # Frame for rocket engine selection
        engine_frame = ttk.LabelFrame(left_panel, text="Rocket Configuration", 
                                    padding="10", style="Custom.TLabelframe")
        engine_frame.grid(row=1, column=0, pady=5, sticky="nsew")
        
        # Engine selection
        ttk.Label(engine_frame, text="Engine Type:", font=label_font).grid(row=0, column=0, padx=5, pady=5)
        self.engine_var = StringVar(value="Merlin 1D")
        self.engine_combo = ttk.Combobox(engine_frame, textvariable=self.engine_var,
                                       values=list(ROCKET_ENGINES.keys()),
                                       state="readonly", font=combo_font, width=15)
        self.engine_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Payload mass
        ttk.Label(engine_frame, text="Payload Mass (kg):", font=label_font).grid(row=1, column=0, padx=5, pady=5)
        self.payload_var = StringVar(value="1000")
        payload_entry = ttk.Entry(engine_frame, textvariable=self.payload_var, font=combo_font, width=17)
        payload_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Number of stages
        ttk.Label(engine_frame, text="Number of Stages:", font=label_font).grid(row=2, column=0, padx=5, pady=5)
        self.stages_var = StringVar(value="2")
        self.stages_combo = ttk.Combobox(engine_frame, textvariable=self.stages_var,
                                       values=["1", "2", "3", "4"],
                                       state="normal", font=combo_font, width=15)
        self.stages_combo.grid(row=2, column=1, padx=5, pady=5)
        
        # Optimization button
        optimize_button = ttk.Button(engine_frame, text="Optimize Stages",
                                   command=self.optimize_configuration,
                                   style="Calculate.TButton")
        optimize_button.grid(row=3, column=0, columnspan=2, pady=10, sticky="ew")
        
        # MIDDLE PANEL CONTENT
        # Text area for results
        results_frame = ttk.LabelFrame(middle_panel, text="Calculation Results", 
                                     padding="10", style="Custom.TLabelframe")
        results_frame.grid(row=0, column=0, pady=5, sticky="nsew")
        
        self.results_text = Text(results_frame, height=15, width=45,
                               bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                               font=("Courier", 10))
        self.results_text.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # Planet info cards
        self.planet_info_frame = DetailedPlanetInfo(middle_panel)
        self.planet_info_frame.grid(row=1, column=0, pady=5, sticky="nsew")
        middle_panel.grid_rowconfigure(1, weight=2)
        
        # Real-time data tab
        self.realtime_frame = RealTimeSpaceData(middle_panel)
        self.realtime_frame.grid(row=2, column=0, pady=5, sticky="nsew")
        middle_panel.grid_rowconfigure(2, weight=1)
        
        # Mission Planner Panel
        self.mission_frame = ttk.LabelFrame(middle_panel, text="Mission Planner",
                                           padding="10", style="Custom.TLabelframe")
        self.mission_frame.grid(row=3, column=0, pady=5, sticky="nsew")
        middle_panel.grid_rowconfigure(3, weight=1)
        
        # Initialize Mission Planner
        self.mission_planner = MissionPlanner()
        
        # Mission name input
        mission_input_frame = ttk.Frame(self.mission_frame)
        mission_input_frame.pack(fill=X, pady=2)
        ttk.Label(mission_input_frame, text="Mission Name:").pack(side=LEFT, padx=5)
        self.mission_name_var = StringVar(value="Mars Expedition 2025")
        ttk.Entry(mission_input_frame, textvariable=self.mission_name_var, width=25).pack(side=LEFT, padx=5)
        
        # Mission description
        desc_frame = ttk.Frame(self.mission_frame)
        desc_frame.pack(fill=X, pady=2)
        ttk.Label(desc_frame, text="Description:").pack(side=LEFT, padx=5)
        self.mission_desc_var = StringVar(value="Interplanetary transfer mission")
        ttk.Entry(desc_frame, textvariable=self.mission_desc_var, width=25).pack(side=LEFT, padx=5)
        
        # Mission phases text display
        self.mission_phases_text = Text(self.mission_frame, height=6, width=40,
                                       bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                       font=("Courier", 9))
        self.mission_phases_text.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # Mission control buttons
        mission_btn_frame = ttk.Frame(self.mission_frame)
        mission_btn_frame.pack(fill=X, pady=5)
        
        ttk.Button(mission_btn_frame, text="Create Mission",
                  command=self.create_new_mission).pack(side=LEFT, padx=3)
        ttk.Button(mission_btn_frame, text="Add Phase",
                  command=self.add_transfer_as_phase).pack(side=LEFT, padx=3)
        ttk.Button(mission_btn_frame, text="Calculate",
                  command=self.calculate_mission_requirements).pack(side=LEFT, padx=3)
        
        # RIGHT PANEL CONTENT (PLOT) 
        plot_frame = ttk.LabelFrame(right_panel, text="Transfer Visualization", 
                                   padding="10", style="Custom.TLabelframe")
        plot_frame.grid(row=0, column=0, pady=5, sticky="nsew")
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)
        
        # Create Matplotlib figure
        self.fig = plt.figure(figsize=(8, 6), facecolor=STYLES["plot_bg"])
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(STYLES["plot_bg"])
        
        # Create canvas
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Add toolbar
        from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk
        toolbar_frame = ttk.Frame(plot_frame)
        toolbar_frame.pack(fill=X)
        self.toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.toolbar.update()
        
        # 2D/3D View toggle
        view_toggle_frame = ttk.Frame(plot_frame)
        view_toggle_frame.pack(fill=X, pady=5)
        
        self.view_mode = StringVar(value="2D")
        ttk.Radiobutton(view_toggle_frame, text="2D View", 
                       variable=self.view_mode, value="2D",
                       command=self.toggle_view_mode).pack(side=LEFT, padx=10)
        ttk.Radiobutton(view_toggle_frame, text="3D View", 
                       variable=self.view_mode, value="3D",
                       command=self.toggle_view_mode).pack(side=LEFT, padx=10)
        
        # Initialize 3D visualizer (will be used when 3D mode is selected)
        self.orbit_visualizer_3d = None
        
        # Event bindings
        self.transfer_combo.bind('<<ComboboxSelected>>', self.update_assist_planet)
        self.start_combo.bind('<<ComboboxSelected>>', self.update_planet_info)
        self.target_combo.bind('<<ComboboxSelected>>', self.update_planet_info)
        
        # Show initial planet info
        self.update_planet_info()

    def update_planet_info(self, event=None):
        """Update information for selected planets"""
        start_planet = self.start_var.get()
        target_planet = self.target_var.get()
        
        # Update target planet list
        self.target_combo['values'] = [p for p in planets.keys() if p != start_planet]
        
        # Update start planet list
        self.start_combo['values'] = [p for p in planets.keys() if p != target_planet]
        
        # Update detailed planet information
        self.planet_info_frame.update_planet_info(start_planet)

    def update_assist_planet(self, event=None):
        """Enable/disable assist planet selection based on transfer type"""
        if self.transfer_type.get() == "Gravity Assist":
            self.assist_combo["state"] = "readonly"
        else:
            self.assist_combo["state"] = "disabled"

    def calculate(self):
        """Transfer hesaplamalarını yap"""
        start_planet = self.start_var.get()
        target_planet = self.target_var.get()
        transfer_type = self.transfer_type.get()
        
        if start_planet == target_planet:
            self.show_error("Please select different planets!")
            return
            
        r1 = planets[start_planet]
        r2 = planets[target_planet]
        
        try:
            # Clear plot area
            self.ax.clear()
            
            # Compute based on transfer type
            if transfer_type == "Hohmann":
                results = calculate_hohmann(r1, r2)
                self.plot_hohmann_transfer(r1, r2, results)
            elif transfer_type == "Bi-elliptic":
                results = calculate_bi_elliptic(r1, r2)
                self.plot_bi_elliptic_transfer(r1, r2, results)
            elif transfer_type == "Gravity Assist":
                assist_planet = self.assist_var.get()
                if not assist_planet:
                    self.show_error("Please select an assist planet!")
                    return
                results = calculate_gravity_assist(r1, r2, assist_planet)
                self.plot_gravity_assist_transfer(r1, r2, results)
            
            # Update canvas
            self.canvas.draw()
            
            # Perform rocket calculations
            try:
                payload_mass = float(self.payload_var.get())
                engine_name = self.engine_var.get()
                stages = int(self.stages_var.get())
                
                rocket_results = calculate_fuel_requirements(engine_name, results["delta_v"], 
                                                          payload_mass, stages)
                
                # Show results
                self.show_results(results, transfer_type)
                
            except ValueError as e:
                self.show_error(f"Rocket calculation error: {str(e)}")
                
        except Exception as e:
            self.show_error(f"Transfer calculation error: {str(e)}")

    def show_results(self, results, transfer_type):
        """Display calculation results"""
        self.results_text.delete(1.0, END)
        
        # Transfer results
        transfer_days = results["transfer_time"] / (24 * 3600)
        total_dv = results["delta_v"] / 1000
        
        text = f"=== Transfer Results ===\n"
        text += f"Transfer Type: {transfer_type}\n"
        text += f"Total Transfer Time: {transfer_days:.2f} days\n"
        text += f"Total Delta-V Required: {total_dv:.2f} km/s\n\n"
        
        # Rocket configuration results
        try:
            payload_mass = float(self.payload_var.get())
            engine_name = self.engine_var.get()
            stages = int(self.stages_var.get())
            
            rocket_results = calculate_fuel_requirements(engine_name, results["delta_v"], 
                                                      payload_mass, stages)
            
            text += f"=== Rocket Configuration ===\n"
            text += f"Selected Engine: {engine_name}\n"
            text += f"Payload Mass: {payload_mass:,.0f} kg\n"
            text += f"Number of Stages: {stages}\n\n"
            
            text += f"=== Performance Results ===\n"
            text += f"Total Fuel Mass: {rocket_results['total_fuel_mass']:,.0f} kg\n"
            text += f"Total Mission Cost: ${rocket_results['total_cost']:,.2f}\n\n"
            
            # Details for each level
            text += "=== Stage Details ===\n"
            for stage in rocket_results["stages"]:
                text += f"\nStage {stage['stage']}:\n"
                text += f"  Fuel Mass: {stage['fuel_mass']:,.0f} kg\n"
                text += f"  Initial Mass: {stage['initial_mass']:,.0f} kg\n"
                text += f"  ISP: {stage['isp_used']:.0f} s\n"
                text += f"  Stage Cost: ${stage['total_stage_cost']:,.2f}\n"
        
        except ValueError as e:
            text += f"\nError in rocket calculations: {str(e)}"
        
        self.results_text.insert(END, text)

    def optimize_configuration(self):
        """Optimize rocket configuration"""
        try:
            payload_mass = float(self.payload_var.get())
            engine_name = self.engine_var.get()
            
            # Get current transfer type and results
            start_planet = self.start_var.get()
            target_planet = self.target_var.get()
            transfer_type = self.transfer_type.get()
            
            r1 = planets[start_planet]
            r2 = planets[target_planet]
            
            # Calculate based on transfer type
            if transfer_type == "Hohmann":
                transfer_results = calculate_hohmann(r1, r2)
            elif transfer_type == "Bi-elliptic":
                transfer_results = calculate_bi_elliptic(r1, r2)
            elif transfer_type == "Gravity Assist":
                assist_planet = self.assist_var.get()
                if not assist_planet:
                    self.show_error("Please select an assist planet!")
                    return
                transfer_results = calculate_gravity_assist(r1, r2, assist_planet)
            
            # Optimize stages
            rocket_results = optimize_stages(engine_name, transfer_results["delta_v"], 
                                          payload_mass)
            
            # Update stages combobox
            self.stages_var.set(str(rocket_results["optimal_stages"]))
            # Ensure combobox values are maintained
            self.stages_combo['values'] = ["1", "2", "3", "4"]
            
            # Show results
            self.show_results(transfer_results, f"{transfer_type} (Optimized)")
            
        except ValueError as e:
            self.show_error(f"Optimization error: {str(e)}")

    def plot_hohmann_transfer(self, r1, r2, results):
        """Plot Hohmann transfer orbit"""
        self.ax.clear()
        
        theta = np.linspace(0, 2*np.pi, 300)
        
        start_planet = self.start_var.get()
        target_planet = self.target_var.get()
        
        # Draw planet orbits (with distinct colors)
        orbit_style = {'linestyle': '--', 'alpha': 0.5, 'linewidth': 1.5}
        
        # Start planet orbit
        x_start = r1 * np.cos(theta) / AU_TO_M
        y_start = r1 * np.sin(theta) / AU_TO_M
        self.ax.plot(x_start, y_start, color=PLANET_INFO[start_planet]["color"], label=f"{start_planet} Orbit", **orbit_style)
        
        # Target planet orbit
        x_target = r2 * np.cos(theta) / AU_TO_M
        y_target = r2 * np.sin(theta) / AU_TO_M
        self.ax.plot(x_target, y_target, color=PLANET_INFO[target_planet]["color"], label=f"{target_planet} Orbit", **orbit_style)
        
        # Transfer orbit
        a_transfer = results["a_transfer"]
        x_transfer = a_transfer * np.cos(theta)
        y_transfer = a_transfer * np.sin(theta)
        self.ax.plot(x_transfer / AU_TO_M, y_transfer / AU_TO_M, 
                    color='cyan', label="Transfer Orbit", linewidth=2)
        
        # Draw planets and Sun
        self.ax.scatter(0, 0, color='yellow', s=200, label="Sun", zorder=3)
        self.ax.scatter(r1/AU_TO_M, 0, color=PLANET_INFO[start_planet]["color"], s=100, label=start_planet, zorder=3)
        self.ax.scatter(r2/AU_TO_M, 0, color=PLANET_INFO[target_planet]["color"], s=100, label=target_planet, zorder=3)
        
        # Plot settings
        self.ax.set_title(f"{start_planet} -> {target_planet} Hohmann Transfer")
        self.ax.set_xlabel("X (AU)")
        self.ax.set_ylabel("Y (AU)")
        self.ax.grid(True, alpha=0.3)
        self.ax.legend(loc='upper right')
        
        # Equal aspect ratio
        self.ax.set_aspect('equal')
        
        # Set plot limits
        max_radius = max(r1, r2, a_transfer) / AU_TO_M
        self.ax.set_xlim(-max_radius * 1.1, max_radius * 1.1)
        self.ax.set_ylim(-max_radius * 1.1, max_radius * 1.1)
        
        # Update plot
        self.canvas.draw()

    def plot_bi_elliptic_transfer(self, r1, r2, results):
        """Plot bi-elliptic transfer orbit"""
        self.ax.clear()
        
        # Draw the planet orbits (with more distinct colors).
        orbit_style = {'linestyle': '--', 'alpha': 0.5, 'linewidth': 1.5}
        
        # Initial planet orbit
        x_start = r1 * np.cos(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        y_start = r1 * np.sin(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        self.ax.plot(x_start, y_start, color=PLANET_INFO[self.start_var.get()]["color"], label=f"{self.start_var.get()} Orbit", **orbit_style)
        
        # Target planet orbit
        x_target = r2 * np.cos(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        y_target = r2 * np.sin(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        self.ax.plot(x_target, y_target, color=PLANET_INFO[self.target_var.get()]["color"], label=f"{self.target_var.get()} Orbit", **orbit_style)
        
        # Angles for transfer trajectories
        theta1 = np.linspace(0, np.pi, 150)  # For the first transfer
        theta2 = np.linspace(np.pi, 2*np.pi, 150)  # For the second transfer
        
        # First transfer trajectory (from r1 to the intermediate point)
        a1 = results["a_transfer1"]
        x_transfer1 = a1 * np.cos(theta1)
        y_transfer1 = a1 * np.sin(theta1)
        self.ax.plot(x_transfer1 / AU_TO_M, y_transfer1 / AU_TO_M, 
                    color='#5ce6e6', linewidth=2, label='First Transfer')
        
        # Second transfer trajectory (from intermediate point to r2)
        a2 = results["a_transfer2"]
        x_transfer2 = a2 * np.cos(theta2)
        y_transfer2 = a2 * np.sin(theta2)
        self.ax.plot(x_transfer2 / AU_TO_M, y_transfer2 / AU_TO_M, 
                    color='#e6a55c', linewidth=2, label='Second Transfer')
        
        # Draw the positions of the planets
        self.plot_celestial_bodies(r1, r2, self.start_var.get(), self.target_var.get())
        
        # Graphics settings
        self.ax.set_facecolor(STYLES["plot_bg"])
        self.ax.grid(True, linestyle='--', alpha=0.3, color='white')
        
        # Titles and Tags
        self.ax.set_title('Bi-elliptic Transfer Orbit', color='white', pad=20)
        self.ax.set_xlabel('X (AU)', color='white')
        self.ax.set_ylabel('Y (AU)', color='white')
        
        # Adjust the axes to a uniform scale.
        self.ax.set_aspect('equal')
        
        # Set graphic boundaries
        if "r_infinity" in results:
            max_r = max(abs(results["r_infinity"]), r1, r2) / AU_TO_M
        else:
            max_r = max(r1, r2) / AU_TO_M * 1.5  # Enough space to show the orbits.
        self.ax.set_xlim(-max_r*1.2, max_r*1.2)
        self.ax.set_ylim(-max_r*1.2, max_r*1.2)
        
        # Adjust axis colors.
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('white')
        self.ax.spines['left'].set_color('white')
        self.ax.spines['right'].set_color('white')
        self.ax.tick_params(axis='both', colors='white')
        
        # Legend
        legend = self.ax.legend(loc='upper right', facecolor=STYLES["plot_bg"],
                      edgecolor='white', labelcolor='white')
        
        # Update the chart
        self.canvas.draw()

    def plot_gravity_assist_transfer(self, r1, r2, results):
        """Plot gravity assist transfer orbit"""
        self.ax.clear()
        
        # Draw the planet orbits (with more distinct colors).
        orbit_style = {'linestyle': '--', 'alpha': 0.5, 'linewidth': 1.5}
        
        # Initial planet orbit
        x_start = r1 * np.cos(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        y_start = r1 * np.sin(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        self.ax.plot(x_start, y_start, color=PLANET_INFO[self.start_var.get()]["color"], label=f"{self.start_var.get()} Orbit", **orbit_style)
        
        # Target planet orbit
        x_target = r2 * np.cos(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        y_target = r2 * np.sin(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        self.ax.plot(x_target, y_target, color=PLANET_INFO[self.target_var.get()]["color"], label=f"{self.target_var.get()} Orbit", **orbit_style)
        
        # co-planet orbit
        r_assist = planets[results["assist_planet"]]
        x_assist = r_assist * np.cos(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        y_assist = r_assist * np.sin(np.linspace(0, 2*np.pi, 300)) / AU_TO_M
        self.ax.plot(x_assist, y_assist, color=PLANET_INFO[results["assist_planet"]]["color"], label=results["assist_planet"], linestyle='--', alpha=0.7, linewidth=2)
        
        # Draw the positions of the planets
        self.plot_celestial_bodies(r1, r2, self.start_var.get(), self.target_var.get(), results["assist_planet"])
        
        # Graphics settings
        self.ax.set_facecolor(STYLES["plot_bg"])
        self.ax.grid(True, linestyle='--', alpha=0.3, color='white')
        
        # Titles and Tags
        self.ax.set_title('Gravity Assist Transfer Orbit', color='white', pad=20)
        self.ax.set_xlabel('X (AU)', color='white')
        self.ax.set_ylabel('Y (AU)', color='white')
        
        # Adjust the axes to a uniform scale
        self.ax.set_aspect('equal')
        
        # Set graphic boundaries
        if "r_infinity" in results:
            max_r = max(abs(results["r_infinity"]), r1, r2) / AU_TO_M
        else:
            max_r = max(r1, r2) / AU_TO_M * 1.5  # Enough space to show the orbits
        self.ax.set_xlim(-max_r*1.2, max_r*1.2)
        self.ax.set_ylim(-max_r*1.2, max_r*1.2)
        
        # Adjust axis colors
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('white')
        self.ax.spines['left'].set_color('white')
        self.ax.spines['right'].set_color('white')
        self.ax.tick_params(axis='both', colors='white')
        
        # Lejant
        legend = self.ax.legend(loc='upper right', facecolor=STYLES["plot_bg"],
                              edgecolor='white', labelcolor='white')
        
        # Update the chart
        self.canvas.draw()

    def plot_orbit(self, radius, color, label, **kwargs):
        """Helper function to plot circular orbit"""
        theta = np.linspace(0, 2*np.pi, 300)
        x = radius * np.cos(theta)
        y = radius * np.sin(theta)
        self.ax.plot(x / AU_TO_M, y / AU_TO_M, color=color, label=label, **kwargs)

    def plot_celestial_bodies(self, r1, r2, start_planet, target_planet, assist_planet=None):
        """Draw planets and the Sun"""
        # Sun
        sun = plt.Circle((0, 0), 0.15, color='yellow', alpha=0.8)
        self.ax.add_patch(sun)
        
        # Scaling factor for planet sizes
        scale = 0.08
        
        # Start planet
        start = plt.Circle((r1/AU_TO_M, 0), scale, 
                         color=PLANET_INFO[start_planet]["color"],
                         alpha=0.8, label=start_planet)
        self.ax.add_patch(start)
        
        # Target planet
        target = plt.Circle((r2/AU_TO_M, 0), scale,
                          color=PLANET_INFO[target_planet]["color"],
                          alpha=0.8, label=target_planet)
        self.ax.add_patch(target)
        
        # Assist planet (if any)
        if assist_planet:
            r_assist = planets[assist_planet]
            assist = plt.Circle((r_assist/AU_TO_M, 0), scale,
                              color=PLANET_INFO[assist_planet]["color"],
                              alpha=0.8, label=assist_planet)
            self.ax.add_patch(assist)

    def customize_plot(self):
        """Customize plot appearance"""
        # Axis labels
        self.ax.set_xlabel('X (AU)', color=STYLES["fg_color"], fontsize=10)
        self.ax.set_ylabel('Y (AU)', color=STYLES["fg_color"], fontsize=10)
        
        # Axis spines
        self.ax.spines['bottom'].set_color(STYLES["fg_color"])
        self.ax.spines['top'].set_color(STYLES["fg_color"])
        self.ax.spines['left'].set_color(STYLES["fg_color"])
        self.ax.spines['right'].set_color(STYLES["fg_color"])
        
        # Axis tick colors
        self.ax.tick_params(axis='x', colors=STYLES["fg_color"])
        self.ax.tick_params(axis='y', colors=STYLES["fg_color"])
        
        # Legend
        legend = self.ax.legend(loc='upper right', facecolor=STYLES["frame_bg"],
                              edgecolor=STYLES["fg_color"], labelcolor=STYLES["fg_color"])
        
        # Aspect ratio and grid
        self.ax.set_aspect('equal')
        
        # Set plot limits
        max_radius = max(abs(self.ax.get_xlim()[0]), abs(self.ax.get_xlim()[1]))
        self.ax.set_xlim(-max_radius*1.2, max_radius*1.2)
        self.ax.set_ylim(-max_radius*1.2, max_radius*1.2)
        
        # Set axis colors
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('white')
        self.ax.spines['left'].set_color('white')
        self.ax.spines['right'].set_color('white')
        self.ax.tick_params(axis='both', colors='white')
        
        self.canvas.draw()

    def show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
        self.results_text.delete(1.0, END)
        self.results_text.insert(END, f"Error: {message}")
        self.ax.clear()
        self.ax.set_title(f"Error: {message}")
        self.canvas.draw()

    def update_plot(self, fig):
        """Update the plot"""
        self.canvas.draw()

    def animate_transfer(self, r1, r2, results):
        """Animate the transfer orbit"""
        self.ax.clear()
        
        t = np.linspace(0, results["transfer_time"], 100)
        
        start_angles = 2 * np.pi * t / (365.25 * 24 * 3600)  
        target_angles = 2 * np.pi * t / (687 * 24 * 3600)  

        def update(frame):
            self.ax.clear()
            self.plot_orbit(r1, '#00ff00', "Start Orbit")
            self.plot_orbit(r2, '#ff3333', "Target Orbit")
            
            x_start = r1 * np.cos(start_angles[frame]) / AU_TO_M
            y_start = r1 * np.sin(start_angles[frame]) / AU_TO_M
            x_target = r2 * np.cos(target_angles[frame]) / AU_TO_M
            y_target = r2 * np.sin(target_angles[frame]) / AU_TO_M
            
            self.ax.scatter(x_start, y_start, color='blue', s=100)
            self.ax.scatter(x_target, y_target, color='red', s=100)
            
            self.customize_plot()
            
        anim = FuncAnimation(self.fig, update, frames=100, interval=50)
        self.canvas.draw()

    def start_animation(self):
        """Start the transfer animation from GUI button"""
        try:
            start_planet = self.start_var.get()
            target_planet = self.target_var.get()
            
            if start_planet == target_planet:
                self.show_error("Please select different planets!")
                return
            
            r1 = planets[start_planet]
            r2 = planets[target_planet]
            
            # Calculate transfer for animation
            transfer_type = self.transfer_type.get()
            if transfer_type == "Hohmann":
                results = calculate_hohmann(r1, r2)
            elif transfer_type == "Bi-elliptic":
                results = calculate_bi_elliptic(r1, r2)
            elif transfer_type == "Gravity Assist":
                assist_planet = self.assist_var.get()
                if not assist_planet:
                    self.show_error("Please select an assist planet!")
                    return
                results = calculate_gravity_assist(r1, r2, assist_planet)
            
            # Run animation
            self.animate_transfer(r1, r2, results)
            
        except Exception as e:
            self.show_error(f"Animation error: {str(e)}")

    def toggle_view_mode(self):
        """Toggle between 2D and 3D view"""
        if self.view_mode.get() == "3D":
            self.show_3d_visualization()
        else:
            self.show_2d_visualization()

    def show_3d_visualization(self):
        """Switch to 3D visualization"""
        try:
            # Clear current figure
            self.fig.clear()
            
            # Create 3D axes
            self.ax = self.fig.add_subplot(111, projection='3d')
            self.ax.set_facecolor(STYLES["plot_bg"])
            
            # Get current planets
            start_planet = self.start_var.get()
            target_planet = self.target_var.get()
            
            r1 = planets[start_planet] / AU_TO_M
            r2 = planets[target_planet] / AU_TO_M
            
            # Draw 3D orbits
            theta = np.linspace(0, 2*np.pi, 100)
            
            # Start planet orbit (in XY plane)
            x1 = r1 * np.cos(theta)
            y1 = r1 * np.sin(theta)
            z1 = np.zeros_like(theta)
            self.ax.plot(x1, y1, z1, color=PLANET_INFO[start_planet]["color"], 
                        label=f"{start_planet} Orbit", linestyle='--', alpha=0.7)
            
            # Target planet orbit (slightly inclined for visual effect)
            inclination = 0.1  # Small inclination for visual effect
            x2 = r2 * np.cos(theta)
            y2 = r2 * np.sin(theta) * np.cos(inclination)
            z2 = r2 * np.sin(theta) * np.sin(inclination)
            self.ax.plot(x2, y2, z2, color=PLANET_INFO[target_planet]["color"], 
                        label=f"{target_planet} Orbit", linestyle='--', alpha=0.7)
            
            # Draw Sun
            self.ax.scatter([0], [0], [0], color='yellow', s=200, label="Sun")
            
            # Draw planets
            self.ax.scatter([r1], [0], [0], color=PLANET_INFO[start_planet]["color"], 
                          s=100, label=start_planet)
            self.ax.scatter([r2], [0], [0], color=PLANET_INFO[target_planet]["color"], 
                          s=100, label=target_planet)
            
            # Labels and title
            self.ax.set_xlabel('X (AU)', color='white')
            self.ax.set_ylabel('Y (AU)', color='white')
            self.ax.set_zlabel('Z (AU)', color='white')
            self.ax.set_title('3D Orbit Visualization', color='white')
            
            # Style adjustments
            self.ax.tick_params(colors='white')
            self.ax.legend(loc='upper right')
            self.ax.grid(True, alpha=0.3)
            
            self.canvas.draw()
            
        except Exception as e:
            self.show_error(f"3D visualization error: {str(e)}")

    def show_2d_visualization(self):
        """Switch back to 2D visualization"""
        try:
            # Clear current figure
            self.fig.clear()
            
            # Create 2D axes
            self.ax = self.fig.add_subplot(111)
            self.ax.set_facecolor(STYLES["plot_bg"])
            
            # Recalculate and show 2D plot
            self.calculate()
            
        except Exception as e:
            self.show_error(f"2D visualization error: {str(e)}")

    def create_new_mission(self):
        """Create a new mission"""
        try:
            mission_name = self.mission_name_var.get()
            description = self.mission_desc_var.get()
            
            if not mission_name:
                self.show_error("Please enter a mission name!")
                return
            
            mission = self.mission_planner.create_mission(mission_name, description)
            
            # Update display
            self.mission_phases_text.delete(1.0, END)
            self.mission_phases_text.insert(END, f"Mission Created: {mission_name}\n")
            self.mission_phases_text.insert(END, f"Description: {description}\n")
            self.mission_phases_text.insert(END, f"Status: {mission['status']}\n")
            self.mission_phases_text.insert(END, "-" * 40 + "\n")
            self.mission_phases_text.insert(END, "Phases: (none yet)\n")
            
            messagebox.showinfo("Success", f"Mission '{mission_name}' created successfully!")
            
        except Exception as e:
            self.show_error(f"Mission creation error: {str(e)}")

    def add_transfer_as_phase(self):
        """Add current transfer calculation as a mission phase"""
        try:
            mission_name = self.mission_name_var.get()
            
            if mission_name not in self.mission_planner.missions:
                self.show_error("Please create a mission first!")
                return
            
            # Get current transfer parameters
            start_planet = self.start_var.get()
            target_planet = self.target_var.get()
            transfer_type = self.transfer_type.get()
            
            r1 = planets[start_planet]
            r2 = planets[target_planet]
            
            # Calculate transfer
            if transfer_type == "Hohmann":
                results = calculate_hohmann(r1, r2)
            elif transfer_type == "Bi-elliptic":
                results = calculate_bi_elliptic(r1, r2)
            elif transfer_type == "Gravity Assist":
                assist_planet = self.assist_var.get()
                results = calculate_gravity_assist(r1, r2, assist_planet)
            
            # Calculate fuel requirements
            payload_mass = float(self.payload_var.get())
            engine_name = self.engine_var.get()
            stages = int(self.stages_var.get())
            rocket_results = calculate_fuel_requirements(engine_name, results["delta_v"], 
                                                        payload_mass, stages)
            
            # Create phase data
            phase = {
                "name": f"{start_planet} to {target_planet} ({transfer_type})",
                "duration": results["transfer_time"] / (24 * 3600),  # Convert to days
                "delta_v": results["delta_v"] / 1000,  # Convert to km/s
                "fuel_required": rocket_results["total_fuel_mass"],
                "success_probability": 0.95,  # Default value
                "contingency_plans": ["Abort to origin", "Use backup trajectory"],
                "dependencies": []
            }
            
            # Add phase to mission
            self.mission_planner.add_mission_phase(mission_name, phase)
            
            # Update display
            mission = self.mission_planner.missions[mission_name]
            self.mission_phases_text.delete(1.0, END)
            self.mission_phases_text.insert(END, f"Mission: {mission_name}\n")
            self.mission_phases_text.insert(END, "-" * 40 + "\n")
            
            for i, p in enumerate(mission["phases"], 1):
                self.mission_phases_text.insert(END, f"Phase {i}: {p['name']}\n")
                self.mission_phases_text.insert(END, f"  Duration: {p['duration']:.1f} days\n")
                self.mission_phases_text.insert(END, f"  Delta-V: {p['delta_v']:.2f} km/s\n")
                self.mission_phases_text.insert(END, f"  Fuel: {p['fuel_required']:,.0f} kg\n\n")
            
            messagebox.showinfo("Success", "Phase added to mission!")
            
        except Exception as e:
            self.show_error(f"Add phase error: {str(e)}")

    def calculate_mission_requirements(self):
        """Calculate total mission requirements"""
        try:
            mission_name = self.mission_name_var.get()
            
            if mission_name not in self.mission_planner.missions:
                self.show_error("Please create a mission first!")
                return
            
            if len(self.mission_planner.missions[mission_name]["phases"]) == 0:
                self.show_error("Please add at least one phase!")
                return
            
            # Calculate requirements
            requirements = self.mission_planner.calculate_mission_requirements(mission_name)
            
            # Update display
            self.mission_phases_text.delete(1.0, END)
            self.mission_phases_text.insert(END, f"=== {mission_name} Summary ===\n\n")
            self.mission_phases_text.insert(END, f"Total Duration: {requirements['total_duration']:.1f} days\n")
            self.mission_phases_text.insert(END, f"Total Delta-V: {requirements['total_delta_v']:.2f} km/s\n")
            self.mission_phases_text.insert(END, f"Total Fuel: {requirements['total_fuel']:,.0f} kg\n")
            self.mission_phases_text.insert(END, f"Success Probability: {requirements['success_probability']*100:.1f}%\n")
            self.mission_phases_text.insert(END, f"Estimated Cost: ${requirements['estimated_cost']:,.0f}\n")
            
        except Exception as e:
            self.show_error(f"Calculation error: {str(e)}")


class OrbitVisualizer3D:
    """3D yörünge görselleştirici"""
    
    def __init__(self, figure):
        self.fig = figure
        self.ax = self.fig.add_subplot(111, projection='3d')
        
    def plot_orbit_3d(self, a, e, i, omega, w):
        """3D orbit drawing"""
        # Orbit parameters
        # a: semi-major axis
        # e: eccentricity
        # i: inclination (radians)
        # omega: ascending node angle (radians)
        # w: argument of periapsis (radians)
        
        theta = np.linspace(0, 2*np.pi, 100)
        r = a * (1 - e**2) / (1 + e * np.cos(theta))
        
        x_orbit = r * np.cos(theta)
        y_orbit = r * np.sin(theta)
        z_orbit = np.zeros_like(theta)
        
        R_w = np.array([
            [np.cos(w), -np.sin(w), 0],
            [np.sin(w), np.cos(w), 0],
            [0, 0, 1]
        ])
        
        R_i = np.array([
            [1, 0, 0],
            [0, np.cos(i), -np.sin(i)],
            [0, np.sin(i), np.cos(i)]
        ])
        
        R_omega = np.array([
            [np.cos(omega), -np.sin(omega), 0],
            [np.sin(omega), np.cos(omega), 0],
            [0, 0, 1]
        ])
        
        points = np.vstack((x_orbit, y_orbit, z_orbit)).T
        points = np.dot(points, R_w.T)
        points = np.dot(points, R_i.T)
        points = np.dot(points, R_omega.T)
        
        self.ax.plot(points[:, 0], points[:, 1], points[:, 2], 'b-', alpha=0.8)
        
        self.ax.set_xlabel('X (AU)')
        self.ax.set_ylabel('Y (AU)')
        self.ax.set_zlabel('Z (AU)')
        self.ax.set_title('3D Orbit Visualization')
        
        self.ax.set_box_aspect([1, 1, 1])
        self.ax.grid(True)
        
        return self.ax


class MissionPlanner:
    """Advanced mission planning class"""
    
    def __init__(self):
        self.missions = {}
        self.current_mission = None
        
    def create_mission(self, name, description):
        """Create new mission"""
        mission = {
            "name": name,
            "description": description,
            "phases": [],
            "resources": {},
            "timeline": [],
            "status": "planning",
            "created_at": datetime.now(),
            "last_modified": datetime.now()
        }
        self.missions[name] = mission
        return mission
    
    def add_mission_phase(self, mission_name, phase):
        """Add mission phase"""
        if mission_name in self.missions:
            phase_data = {
                "name": phase["name"],
                "duration": phase["duration"],
                "delta_v": phase["delta_v"],
                "fuel_required": phase["fuel_required"],
                "success_probability": phase["success_probability"],
                "contingency_plans": phase["contingency_plans"],
                "dependencies": phase["dependencies"]
            }
            self.missions[mission_name]["phases"].append(phase_data)
            self.missions[mission_name]["last_modified"] = datetime.now()
            return True
        return False
    
    def calculate_mission_requirements(self, mission_name):
        """Calculate mission requirements"""
        if mission_name in self.missions:
            mission = self.missions[mission_name]
            total_duration = sum(phase["duration"] for phase in mission["phases"])
            total_delta_v = sum(phase["delta_v"] for phase in mission["phases"])
            total_fuel = sum(phase["fuel_required"] for phase in mission["phases"])
            
            return {
                "total_duration": total_duration,
                "total_delta_v": total_delta_v,
                "total_fuel": total_fuel,
                "success_probability": self.calculate_mission_success_probability(mission),
                "estimated_cost": self.estimate_mission_cost(mission)
            }
        return None
    
    def calculate_mission_success_probability(self, mission):
        """Calculate mission success probability"""
        # Multiply success probability of each phase
        probability = 1.0
        for phase in mission["phases"]:
            probability *= phase["success_probability"]
        return probability
    
    def estimate_mission_cost(self, mission):
        """Estimate mission cost"""
        # Basic cost factors
        fuel_cost_per_kg = 1000  # USD/kg
        operation_cost_per_day = 50000  # USD/day
        
        total_cost = 0
        for phase in mission["phases"]:
            # Fuel cost
            total_cost += phase["fuel_required"] * fuel_cost_per_kg
            # Operation cost
            total_cost += phase["duration"] * operation_cost_per_day
            
        return total_cost

# Create main window and start application
if __name__ == "__main__":
    # Create Tkinter window
    root = Tk()
    app = HohmannTransferGUI(root)
    root.mainloop()
calculate_gravity_assist