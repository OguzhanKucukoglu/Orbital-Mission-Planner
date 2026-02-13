"""
Orbital Mission Planner - GUI Panel Components

Contains reusable panel widgets:
  - DetailedPlanetInfo: planet information display
  - RealTimeSpaceData: live space weather and mission data
"""

import logging
import threading

from tkinter import ttk, BooleanVar, Text, BOTH, X, LEFT, END

from constants import PLANET_INFO, STYLES
from api import SpaceDataAPI

logger = logging.getLogger(__name__)


# =============================================================================
# Detailed Planet Info Panel
# =============================================================================


class DetailedPlanetInfo(ttk.Frame):
    """Panel that displays detailed information about a selected planet."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)

        # Two-column layout
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Left: General planet info
        info_frame = ttk.LabelFrame(self, text="Planet Information",
                                    padding="5", style="Custom.TLabelframe")
        info_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.info_text = Text(info_frame, height=12, width=30,
                              bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                              font=("Courier", 10))
        self.info_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

        # Right: Atmosphere & surface
        surface_frame = ttk.LabelFrame(self, text="Atmosphere & Surface",
                                       padding="5", style="Custom.TLabelframe")
        surface_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self.surface_text = Text(surface_frame, height=12, width=30,
                                 bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                 font=("Courier", 10))
        self.surface_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

    def update_planet_info(self, planet_name: str) -> None:
        """Update displayed information for the given planet."""
        if planet_name not in PLANET_INFO:
            return

        info = PLANET_INFO[planet_name]

        # --- General info ---
        self.info_text.delete(1.0, END)
        self.info_text.insert(END, f"=== {planet_name} ===\n\n")
        self.info_text.insert(END, f"Mass: {info['mass']}\n")
        self.info_text.insert(END, f"Diameter: {info['diameter']}\n")
        self.info_text.insert(END, f"Orbital Period: {info['orbital_period']}\n")
        self.info_text.insert(END, f"Surface Temp: {info['surface_temp']}\n")
        self.info_text.insert(END, f"Gravity: {info['surface_gravity']}\n")
        self.info_text.insert(END, f"Escape Velocity: {info['escape_velocity']}\n")
        self.info_text.insert(END, f"Moons: {info['moons']}\n")
        self.info_text.insert(END, f"\nMagnetic Field:\n  {info['magnetic_field']}\n")
        self.info_text.insert(END, f"  Strength: {info['magnetic_field_strength']}\n")
        self.info_text.insert(END, f"\n💡 {info['interesting_fact']}\n")

        # --- Atmosphere & surface ---
        self.surface_text.delete(1.0, END)
        self.surface_text.insert(END, f"=== Atmosphere ===\n\n")
        self.surface_text.insert(END, f"Main: {info['atmosphere']}\n")
        self.surface_text.insert(END, f"Pressure: {info['atmospheric_pressure']}\n\n")

        self.surface_text.insert(END, "Composition:\n")
        for gas, pct in info.get("atmospheric_composition", {}).items():
            self.surface_text.insert(END, f"  {gas}: {pct}\n")

        self.surface_text.insert(END, f"\nRadiation: {info['radiation_levels']}\n")
        self.surface_text.insert(END, f"\n=== Surface ===\n\n")
        self.surface_text.insert(END, f"{info['surface_features']}\n")


# =============================================================================
# Real-Time Space Data Panel
# =============================================================================


class RealTimeSpaceData(ttk.LabelFrame):
    """Panel that shows live space weather and active mission data."""

    def __init__(self, parent, **kwargs):
        try:
            super().__init__(parent, text="Real-Time Space Data",
                             padding="10", style="Custom.TLabelframe", **kwargs)

            self.columnconfigure(0, weight=1)
            self.columnconfigure(1, weight=1)

            self.api = SpaceDataAPI()
            self.auto_update = BooleanVar(value=False)

            # --- Space weather column ---
            weather_frame = ttk.LabelFrame(self, text="Space Weather",
                                           padding="5", style="Custom.TLabelframe")
            weather_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

            self.weather_text = Text(weather_frame, height=8, width=30,
                                     bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                     font=("Courier", 9))
            self.weather_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

            # --- Active missions column ---
            missions_frame = ttk.LabelFrame(self, text="Active Missions",
                                            padding="5", style="Custom.TLabelframe")
            missions_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

            self.missions_text = Text(missions_frame, height=8, width=30,
                                      bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                      font=("Courier", 9))
            self.missions_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

            # --- Controls ---
            control_frame = ttk.Frame(self)
            control_frame.grid(row=1, column=0, columnspan=2, pady=5, sticky="ew")

            ttk.Button(control_frame, text="🔄 Update Now",
                       command=self.manual_update).pack(side=LEFT, padx=5)

            ttk.Checkbutton(control_frame, text="Auto Update (60s)",
                            variable=self.auto_update,
                            command=self.toggle_auto_update).pack(side=LEFT, padx=5)

            # Initial load
            self.update_data()

        except Exception as exc:
            logger.error("Failed to initialise RealTimeSpaceData panel: %s", exc)
            raise

    def manual_update(self) -> None:
        """Trigger an update in a background thread."""
        thread = threading.Thread(target=self._threaded_update, daemon=True)
        thread.start()

    def _threaded_update(self) -> None:
        """Run update_data on a background thread and schedule UI refresh."""
        try:
            weather = self.api.get_space_weather()
            iss_data = self.api.get_iss_data()
            jwst_data = self.api.get_jwst_data()
            mars_data = self.api.get_mars_missions()
            self.after(0, self._apply_update, weather, iss_data, jwst_data, mars_data)
        except Exception as exc:
            logger.error("Background update failed: %s", exc)

    def _apply_update(self, weather, iss_data, jwst_data, mars_data) -> None:
        """Apply fetched data to the UI (must run on main thread)."""
        self.weather_text.delete(1.0, END)
        self.weather_text.insert(END, "=== Space Weather ===\n\n")
        self.weather_text.insert(END, f"Solar Wind: {weather['solar_wind_speed']} km/s\n")
        self.weather_text.insert(END, f"Density: {weather['solar_wind_density']} n/cm³\n")
        self.weather_text.insert(END, f"X-Ray: {weather['solar_x_ray_flux']}\n")
        self.weather_text.insert(END, f"Geomagnetic: {weather['geomagnetic_activity']}\n")
        self.weather_text.insert(END, f"\nUpdated: {weather['last_updated']}\n")

        self.missions_text.delete(1.0, END)
        self.missions_text.insert(END, "=== ISS ===\n")
        self.missions_text.insert(END, f"Alt: {iss_data['altitude']} km\n")
        self.missions_text.insert(END, f"Vel: {iss_data['velocity']} km/s\n")
        self.missions_text.insert(END, f"Lat: {iss_data['latitude']:.2f}°\n")
        self.missions_text.insert(END, f"Lon: {iss_data['longitude']:.2f}°\n")
        self.missions_text.insert(END, f"\n=== JWST ===\n")
        self.missions_text.insert(END, f"Status: {jwst_data['status']}\n")
        self.missions_text.insert(END, f"\n=== Mars ===\n")
        self.missions_text.insert(END, f"Status: {mars_data['status']}\n")

    def toggle_auto_update(self) -> None:
        """Toggle periodic auto-update on or off."""
        if self.auto_update.get():
            self.schedule_update()

    def schedule_update(self) -> None:
        """Schedule the next auto-update after 60 seconds."""
        if self.auto_update.get():
            self.manual_update()
            self.after(60_000, self.schedule_update)

    def update_data(self) -> None:
        """Synchronous initial data load."""
        try:
            weather = self.api.get_space_weather()
            iss_data = self.api.get_iss_data()
            jwst_data = self.api.get_jwst_data()
            mars_data = self.api.get_mars_missions()
            self._apply_update(weather, iss_data, jwst_data, mars_data)
        except Exception as exc:
            logger.error("Initial data load failed: %s", exc)
            self.weather_text.delete(1.0, END)
            self.weather_text.insert(END, "Failed to load data.\nClick Update to retry.")
