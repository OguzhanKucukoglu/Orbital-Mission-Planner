"""
Orbital Mission Planner - GUI Module

Contains the main application window (HohmannTransferGUI).
Panel widgets (DetailedPlanetInfo, RealTimeSpaceData) live in gui_panels.py.
"""

import logging
import threading

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from tkinter import (
    Tk, ttk, messagebox, StringVar, DoubleVar, IntVar, BooleanVar,
    BOTH, X, Y, TOP, LEFT, RIGHT, BOTTOM,
    HORIZONTAL, VERTICAL,
    NW, SW, SE, NE, N, S, E, W,
    Text, Canvas, END,
)

from constants import (
    PLANETS, PLANET_INFO, ROCKET_ENGINES, TRANSFER_TYPES, STYLES, AU_TO_M,
    ORBIT_PLOT_POINTS, ANIMATION_FRAMES, ANIMATION_INTERVAL_MS,
    PLOT_MARGIN_FACTOR, PLOT_MARGIN_FACTOR_WIDE,
    SUN_PLOT_RADIUS, PLANET_PLOT_SCALE, VISUAL_INCLINATION_3D,
    ORBIT_3D_POINTS, SECONDS_PER_DAY,
    EARTH_ORBITAL_PERIOD_DAYS, MARS_ORBITAL_PERIOD_DAYS,
    DEFAULT_SUCCESS_PROBABILITY,
)
from physics import (
    calculate_hohmann, calculate_bi_elliptic,
    calculate_gravity_assist, calculate_fuel_requirements,
    optimize_stages,
)
from api import SpaceDataAPI
from simulation import MissionPlanner
from visualization import OrbitVisualizer3D
from gui_panels import DetailedPlanetInfo, RealTimeSpaceData

logger = logging.getLogger(__name__)



class HohmannTransferGUI:
    """Main application window for the Space Mission Planner."""

    def __init__(self, root: Tk) -> None:
        self.root = root
        self.root.title("Space Mission Planner")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # Display scaling
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        self.scale_factor = 1.5 if (screen_width > 1920 or screen_height > 1080) else 1.0

        self.font_small = ("Arial", int(STYLES["text_size_small"] * self.scale_factor))
        self.font_normal = ("Arial", int(STYLES["text_size_normal"] * self.scale_factor))
        self.font_large = ("Arial", int(STYLES["text_size_large"] * self.scale_factor))
        self.font_title = ("Arial", int(STYLES["text_size_title"] * self.scale_factor), "bold")

        self._setup_styles()
        self._build_ui()
        self.update_planet_info()

    # ------------------------------------------------------------------ #
    #  UI Setup
    # ------------------------------------------------------------------ #

    def _setup_styles(self) -> None:
        """Configure ttk styles for the dark theme."""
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

        style.configure("Calculate.TButton",
                         font=("Roboto", 11, "bold"), padding=(20, 10))
        style.map("Calculate.TButton",
                  background=[("active", STYLES["button_color"]),
                              ("!active", STYLES["accent_color"])],
                  foreground=[("active", "white"), ("!active", "white")])

        style.configure("Custom.TLabelframe", background=STYLES["frame_bg"])
        style.configure("Custom.TLabelframe.Label",
                         foreground=STYLES["fg_color"],
                         background=STYLES["frame_bg"],
                         font=("Roboto", 11, "bold"))

    def _build_ui(self) -> None:
        """Construct the main three-panel layout."""
        label_font = ("Arial", 10)
        combo_font = ("Arial", 10)

        # Main frame
        main_frame = ttk.Frame(self.root, padding="10", style="TFrame")
        main_frame.grid(row=0, column=0, sticky="nsew")
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # --- Three panels ---
        left_panel = ttk.Frame(main_frame, style="TFrame")
        left_panel.grid(row=0, column=0, padx=5, sticky="nsew")

        middle_panel = ttk.Frame(main_frame, style="TFrame")
        middle_panel.grid(row=0, column=1, padx=5, sticky="nsew")

        right_panel = ttk.Frame(main_frame, style="TFrame")
        right_panel.grid(row=0, column=2, padx=5, sticky="nsew")

        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_columnconfigure(2, weight=2)

        # ============================================================ #
        #  LEFT PANEL — Mission Parameters & Rocket Configuration
        # ============================================================ #

        # -- Mission Parameters --
        select_frame = ttk.LabelFrame(left_panel, text="Mission Parameters",
                                      padding="10", style="Custom.TLabelframe")
        select_frame.grid(row=0, column=0, pady=5, sticky="nsew")

        ttk.Label(select_frame, text="Start Planet:", font=label_font).grid(
            row=0, column=0, padx=5, pady=5)
        self.start_var = StringVar(value="Earth")
        self.start_combo = ttk.Combobox(select_frame, textvariable=self.start_var,
                                        values=list(PLANETS.keys()),
                                        state="readonly", font=combo_font, width=15)
        self.start_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(select_frame, text="Target Planet:", font=label_font).grid(
            row=1, column=0, padx=5, pady=5)
        self.target_var = StringVar(value="Mars")
        self.target_combo = ttk.Combobox(select_frame, textvariable=self.target_var,
                                         values=[p for p in PLANETS if p != "Earth"],
                                         state="readonly", font=combo_font, width=15)
        self.target_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(select_frame, text="Transfer Type:", font=label_font).grid(
            row=2, column=0, padx=5, pady=5)
        self.transfer_type = StringVar(value="Hohmann")
        self.transfer_combo = ttk.Combobox(select_frame, textvariable=self.transfer_type,
                                           values=list(TRANSFER_TYPES.keys()),
                                           state="readonly", font=combo_font, width=15)
        self.transfer_combo.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(select_frame, text="Assist Planet:", font=label_font).grid(
            row=3, column=0, padx=5, pady=5)
        self.assist_var = StringVar()
        self.assist_combo = ttk.Combobox(select_frame, textvariable=self.assist_var,
                                         values=list(PLANETS.keys()),
                                         state="disabled", font=combo_font, width=15)
        self.assist_combo.grid(row=3, column=1, padx=5, pady=5)

        ttk.Button(select_frame, text="Calculate Transfer",
                   command=self.calculate, style="Calculate.TButton").grid(
            row=4, column=0, columnspan=2, pady=10, padx=10, sticky="ew")

        ttk.Button(select_frame, text="🎬 Animate Transfer",
                   command=self.start_animation, style="Calculate.TButton").grid(
            row=5, column=0, columnspan=2, pady=5, padx=10, sticky="ew")

        # -- Rocket Configuration --
        engine_frame = ttk.LabelFrame(left_panel, text="Rocket Configuration",
                                      padding="10", style="Custom.TLabelframe")
        engine_frame.grid(row=1, column=0, pady=5, sticky="nsew")

        ttk.Label(engine_frame, text="Engine Type:", font=label_font).grid(
            row=0, column=0, padx=5, pady=5)
        self.engine_var = StringVar(value="Merlin 1D")
        self.engine_combo = ttk.Combobox(engine_frame, textvariable=self.engine_var,
                                         values=list(ROCKET_ENGINES.keys()),
                                         state="readonly", font=combo_font, width=15)
        self.engine_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(engine_frame, text="Payload Mass (kg):", font=label_font).grid(
            row=1, column=0, padx=5, pady=5)
        self.payload_var = StringVar(value="1000")
        ttk.Entry(engine_frame, textvariable=self.payload_var,
                  font=combo_font, width=17).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(engine_frame, text="Number of Stages:", font=label_font).grid(
            row=2, column=0, padx=5, pady=5)
        self.stages_var = StringVar(value="2")
        self.stages_combo = ttk.Combobox(engine_frame, textvariable=self.stages_var,
                                         values=["1", "2", "3", "4"],
                                         state="normal", font=combo_font, width=15)
        self.stages_combo.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(engine_frame, text="Optimize Stages",
                   command=self.optimize_configuration,
                   style="Calculate.TButton").grid(
            row=3, column=0, columnspan=2, pady=10, sticky="ew")

        # ============================================================ #
        #  MIDDLE PANEL — Results, Planet Info, Real-Time Data, Planner
        # ============================================================ #

        # -- Results text --
        results_frame = ttk.LabelFrame(middle_panel, text="Calculation Results",
                                       padding="10", style="Custom.TLabelframe")
        results_frame.grid(row=0, column=0, pady=5, sticky="nsew")

        self.results_text = Text(results_frame, height=15, width=45,
                                 bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                 font=("Courier", 10))
        self.results_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

        # -- Planet info --
        self.planet_info_frame = DetailedPlanetInfo(middle_panel)
        self.planet_info_frame.grid(row=1, column=0, pady=5, sticky="nsew")
        middle_panel.grid_rowconfigure(1, weight=2)

        # -- Real-time data --
        self.realtime_frame = RealTimeSpaceData(middle_panel)
        self.realtime_frame.grid(row=2, column=0, pady=5, sticky="nsew")
        middle_panel.grid_rowconfigure(2, weight=1)

        # -- Mission Planner --
        self.mission_frame = ttk.LabelFrame(middle_panel, text="Mission Planner",
                                            padding="10", style="Custom.TLabelframe")
        self.mission_frame.grid(row=3, column=0, pady=5, sticky="nsew")
        middle_panel.grid_rowconfigure(3, weight=1)

        self.mission_planner = MissionPlanner()

        mission_input = ttk.Frame(self.mission_frame)
        mission_input.pack(fill=X, pady=2)
        ttk.Label(mission_input, text="Mission Name:").pack(side=LEFT, padx=5)
        self.mission_name_var = StringVar(value="Mars Expedition 2025")
        ttk.Entry(mission_input, textvariable=self.mission_name_var, width=25).pack(
            side=LEFT, padx=5)

        desc_frame = ttk.Frame(self.mission_frame)
        desc_frame.pack(fill=X, pady=2)
        ttk.Label(desc_frame, text="Description:").pack(side=LEFT, padx=5)
        self.mission_desc_var = StringVar(value="Interplanetary transfer mission")
        ttk.Entry(desc_frame, textvariable=self.mission_desc_var, width=25).pack(
            side=LEFT, padx=5)

        self.mission_phases_text = Text(self.mission_frame, height=6, width=40,
                                        bg=STYLES["frame_bg"], fg=STYLES["fg_color"],
                                        font=("Courier", 9))
        self.mission_phases_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

        mission_btns = ttk.Frame(self.mission_frame)
        mission_btns.pack(fill=X, pady=5)
        ttk.Button(mission_btns, text="Create Mission",
                   command=self.create_new_mission).pack(side=LEFT, padx=3)
        ttk.Button(mission_btns, text="Add Phase",
                   command=self.add_transfer_as_phase).pack(side=LEFT, padx=3)
        ttk.Button(mission_btns, text="Calculate",
                   command=self.calculate_mission_requirements).pack(side=LEFT, padx=3)

        # ============================================================ #
        #  RIGHT PANEL — Plot
        # ============================================================ #

        plot_frame = ttk.LabelFrame(right_panel, text="Transfer Visualization",
                                    padding="10", style="Custom.TLabelframe")
        plot_frame.grid(row=0, column=0, pady=5, sticky="nsew")
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        self.fig = plt.figure(figsize=(8, 6), facecolor=STYLES["plot_bg"])
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(STYLES["plot_bg"])

        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=BOTH, expand=True)

        toolbar_frame = ttk.Frame(plot_frame)
        toolbar_frame.pack(fill=X)
        self.toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.toolbar.update()

        # 2D / 3D toggle
        view_toggle = ttk.Frame(plot_frame)
        view_toggle.pack(fill=X, pady=5)
        self.view_mode = StringVar(value="2D")
        ttk.Radiobutton(view_toggle, text="2D View", variable=self.view_mode,
                         value="2D", command=self.toggle_view_mode).pack(side=LEFT, padx=10)
        ttk.Radiobutton(view_toggle, text="3D View", variable=self.view_mode,
                         value="3D", command=self.toggle_view_mode).pack(side=LEFT, padx=10)

        self.orbit_visualizer_3d = None

        # Event bindings
        self.transfer_combo.bind("<<ComboboxSelected>>", self.update_assist_planet)
        self.start_combo.bind("<<ComboboxSelected>>", self.update_planet_info)
        self.target_combo.bind("<<ComboboxSelected>>", self.update_planet_info)

    # ------------------------------------------------------------------ #
    #  Planet Info Updates
    # ------------------------------------------------------------------ #

    def update_planet_info(self, event=None) -> None:
        """Refresh planet combo boxes and detail panel."""
        start = self.start_var.get()
        target = self.target_var.get()
        self.target_combo["values"] = [p for p in PLANETS if p != start]
        self.start_combo["values"] = [p for p in PLANETS if p != target]
        self.planet_info_frame.update_planet_info(start)

    def update_assist_planet(self, event=None) -> None:
        """Enable/disable the assist-planet combo based on transfer type."""
        if self.transfer_type.get() == "Gravity Assist":
            self.assist_combo["state"] = "readonly"
        else:
            self.assist_combo["state"] = "disabled"

    # ------------------------------------------------------------------ #
    #  Transfer Calculation
    # ------------------------------------------------------------------ #

    def calculate(self) -> None:
        """Run the selected transfer calculation and update results + plot."""
        start_planet = self.start_var.get()
        target_planet = self.target_var.get()
        transfer_type = self.transfer_type.get()

        if start_planet == target_planet:
            self.show_error("Please select different planets!")
            return

        r1 = PLANETS[start_planet]
        r2 = PLANETS[target_planet]

        try:
            self.ax.clear()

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

            self.canvas.draw()

            try:
                payload_mass = float(self.payload_var.get())
                engine_name = self.engine_var.get()
                stages = int(self.stages_var.get())
                calculate_fuel_requirements(engine_name, results["delta_v"],
                                            payload_mass, stages)
                self.show_results(results, transfer_type)
            except ValueError as exc:
                self.show_error(f"Invalid rocket parameters: {exc}")

        except (ValueError, KeyError) as exc:
            self.show_error(f"Transfer calculation error: {exc}")

    def show_results(self, results: dict, transfer_type: str) -> None:
        """Display transfer and rocket calculation results in text panel."""
        self.results_text.delete(1.0, END)

        transfer_days = results["transfer_time"] / (SECONDS_PER_DAY * 24 / 24)  # already in seconds
        total_dv = results["delta_v"] / 1000

        text = f"=== Transfer Results ===\n"
        text += f"Transfer Type: {transfer_type}\n"
        text += f"Total Transfer Time: {transfer_days / SECONDS_PER_DAY * SECONDS_PER_DAY / (24*3600):.2f} days\n"
        text += f"Total Delta-V Required: {total_dv:.2f} km/s\n\n"

        try:
            payload_mass = float(self.payload_var.get())
            engine_name = self.engine_var.get()
            stages = int(self.stages_var.get())

            rocket = calculate_fuel_requirements(engine_name, results["delta_v"],
                                                  payload_mass, stages)

            text += f"=== Rocket Configuration ===\n"
            text += f"Selected Engine: {engine_name}\n"
            text += f"Payload Mass: {payload_mass:,.0f} kg\n"
            text += f"Number of Stages: {stages}\n\n"

            text += f"=== Performance Results ===\n"
            text += f"Total Fuel Mass: {rocket['total_fuel_mass']:,.0f} kg\n"
            text += f"Total Mission Cost: ${rocket['total_cost']:,.2f}\n\n"

            text += "=== Stage Details ===\n"
            for s in rocket["stages"]:
                text += f"\nStage {s['stage']}:\n"
                text += f"  Fuel Mass: {s['fuel_mass']:,.0f} kg\n"
                text += f"  Initial Mass: {s['initial_mass']:,.0f} kg\n"
                text += f"  ISP: {s['isp_used']:.0f} s\n"
                text += f"  Stage Cost: ${s['total_stage_cost']:,.2f}\n"

        except ValueError as exc:
            text += f"\nError in rocket calculations: {exc}"

        self.results_text.insert(END, text)

    # ------------------------------------------------------------------ #
    #  Rocket Optimisation
    # ------------------------------------------------------------------ #

    def optimize_configuration(self) -> None:
        """Find optimal stage count and update display."""
        try:
            payload_mass = float(self.payload_var.get())
            engine_name = self.engine_var.get()

            start_planet = self.start_var.get()
            target_planet = self.target_var.get()
            transfer_type = self.transfer_type.get()

            r1 = PLANETS[start_planet]
            r2 = PLANETS[target_planet]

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

            rocket_results = optimize_stages(
                engine_name, transfer_results["delta_v"], payload_mass,
            )

            self.stages_var.set(str(rocket_results["optimal_stages"]))
            self.stages_combo["values"] = ["1", "2", "3", "4"]
            self.show_results(transfer_results, f"{transfer_type} (Optimized)")

        except (ValueError, KeyError) as exc:
            self.show_error(f"Optimization error: {exc}")

    # ------------------------------------------------------------------ #
    #  Plotting Methods
    # ------------------------------------------------------------------ #

    def plot_hohmann_transfer(self, r1: float, r2: float, results: dict) -> None:
        """Plot a Hohmann transfer orbit."""
        self.ax.clear()
        theta = np.linspace(0, 2 * np.pi, ORBIT_PLOT_POINTS)

        start_planet = self.start_var.get()
        target_planet = self.target_var.get()
        orbit_style = {"linestyle": "--", "alpha": 0.5, "linewidth": 1.5}

        # Planet orbits
        self.ax.plot(r1 * np.cos(theta) / AU_TO_M, r1 * np.sin(theta) / AU_TO_M,
                     color=PLANET_INFO[start_planet]["color"],
                     label=f"{start_planet} Orbit", **orbit_style)
        self.ax.plot(r2 * np.cos(theta) / AU_TO_M, r2 * np.sin(theta) / AU_TO_M,
                     color=PLANET_INFO[target_planet]["color"],
                     label=f"{target_planet} Orbit", **orbit_style)

        # Transfer ellipse
        a_t = results["a_transfer"]
        self.ax.plot(a_t * np.cos(theta) / AU_TO_M, a_t * np.sin(theta) / AU_TO_M,
                     color="cyan", label="Transfer Orbit", linewidth=2)

        # Bodies
        self.ax.scatter(0, 0, color="yellow", s=200, label="Sun", zorder=3)
        self.ax.scatter(r1 / AU_TO_M, 0, color=PLANET_INFO[start_planet]["color"],
                        s=100, label=start_planet, zorder=3)
        self.ax.scatter(r2 / AU_TO_M, 0, color=PLANET_INFO[target_planet]["color"],
                        s=100, label=target_planet, zorder=3)

        self.ax.set_title(f"{start_planet} → {target_planet} Hohmann Transfer")
        self.ax.set_xlabel("X (AU)")
        self.ax.set_ylabel("Y (AU)")
        self.ax.grid(True, alpha=0.3)
        self.ax.legend(loc="upper right")
        self.ax.set_aspect("equal")

        max_r = max(r1, r2, a_t) / AU_TO_M
        self.ax.set_xlim(-max_r * PLOT_MARGIN_FACTOR, max_r * PLOT_MARGIN_FACTOR)
        self.ax.set_ylim(-max_r * PLOT_MARGIN_FACTOR, max_r * PLOT_MARGIN_FACTOR)
        self.canvas.draw()

    def plot_bi_elliptic_transfer(self, r1: float, r2: float, results: dict) -> None:
        """Plot a bi-elliptic transfer orbit."""
        self.ax.clear()
        orbit_style = {"linestyle": "--", "alpha": 0.5, "linewidth": 1.5}
        theta = np.linspace(0, 2 * np.pi, ORBIT_PLOT_POINTS)

        start_name = self.start_var.get()
        target_name = self.target_var.get()

        self.ax.plot(r1 * np.cos(theta) / AU_TO_M, r1 * np.sin(theta) / AU_TO_M,
                     color=PLANET_INFO[start_name]["color"],
                     label=f"{start_name} Orbit", **orbit_style)
        self.ax.plot(r2 * np.cos(theta) / AU_TO_M, r2 * np.sin(theta) / AU_TO_M,
                     color=PLANET_INFO[target_name]["color"],
                     label=f"{target_name} Orbit", **orbit_style)

        theta1 = np.linspace(0, np.pi, ORBIT_PLOT_POINTS // 2)
        theta2 = np.linspace(np.pi, 2 * np.pi, ORBIT_PLOT_POINTS // 2)

        a1 = results["a_transfer1"]
        self.ax.plot(a1 * np.cos(theta1) / AU_TO_M, a1 * np.sin(theta1) / AU_TO_M,
                     color="#5ce6e6", linewidth=2, label="First Transfer")

        a2 = results["a_transfer2"]
        self.ax.plot(a2 * np.cos(theta2) / AU_TO_M, a2 * np.sin(theta2) / AU_TO_M,
                     color="#e6a55c", linewidth=2, label="Second Transfer")

        self.plot_celestial_bodies(r1, r2, start_name, target_name)
        self._apply_dark_theme("Bi-elliptic Transfer Orbit")

        if "r_infinity" in results:
            max_r = max(abs(results["r_infinity"]), r1, r2) / AU_TO_M
        else:
            max_r = max(r1, r2) / AU_TO_M * 1.5
        self.ax.set_xlim(-max_r * PLOT_MARGIN_FACTOR_WIDE, max_r * PLOT_MARGIN_FACTOR_WIDE)
        self.ax.set_ylim(-max_r * PLOT_MARGIN_FACTOR_WIDE, max_r * PLOT_MARGIN_FACTOR_WIDE)
        self.canvas.draw()

    def plot_gravity_assist_transfer(self, r1: float, r2: float, results: dict) -> None:
        """Plot a gravity-assist transfer orbit."""
        self.ax.clear()
        orbit_style = {"linestyle": "--", "alpha": 0.5, "linewidth": 1.5}
        theta = np.linspace(0, 2 * np.pi, ORBIT_PLOT_POINTS)

        start_name = self.start_var.get()
        target_name = self.target_var.get()

        self.ax.plot(r1 * np.cos(theta) / AU_TO_M, r1 * np.sin(theta) / AU_TO_M,
                     color=PLANET_INFO[start_name]["color"],
                     label=f"{start_name} Orbit", **orbit_style)
        self.ax.plot(r2 * np.cos(theta) / AU_TO_M, r2 * np.sin(theta) / AU_TO_M,
                     color=PLANET_INFO[target_name]["color"],
                     label=f"{target_name} Orbit", **orbit_style)

        r_assist = PLANETS[results["assist_planet"]]
        self.ax.plot(r_assist * np.cos(theta) / AU_TO_M, r_assist * np.sin(theta) / AU_TO_M,
                     color=PLANET_INFO[results["assist_planet"]]["color"],
                     label=results["assist_planet"], linestyle="--", alpha=0.7, linewidth=2)

        self.plot_celestial_bodies(r1, r2, start_name, target_name, results["assist_planet"])
        self._apply_dark_theme("Gravity Assist Transfer Orbit")

        if "r_infinity" in results:
            max_r = max(abs(results["r_infinity"]), r1, r2) / AU_TO_M
        else:
            max_r = max(r1, r2) / AU_TO_M * 1.5
        self.ax.set_xlim(-max_r * PLOT_MARGIN_FACTOR_WIDE, max_r * PLOT_MARGIN_FACTOR_WIDE)
        self.ax.set_ylim(-max_r * PLOT_MARGIN_FACTOR_WIDE, max_r * PLOT_MARGIN_FACTOR_WIDE)
        self.canvas.draw()

    def plot_orbit(self, radius: float, color: str, label: str, **kwargs) -> None:
        """Helper: draw a circular orbit."""
        theta = np.linspace(0, 2 * np.pi, ORBIT_PLOT_POINTS)
        self.ax.plot(radius * np.cos(theta) / AU_TO_M,
                     radius * np.sin(theta) / AU_TO_M,
                     color=color, label=label, **kwargs)

    def plot_celestial_bodies(
        self, r1: float, r2: float,
        start_planet: str, target_planet: str,
        assist_planet: str | None = None,
    ) -> None:
        """Draw Sun and planet markers."""
        sun = plt.Circle((0, 0), SUN_PLOT_RADIUS, color="yellow", alpha=0.8)
        self.ax.add_patch(sun)

        start = plt.Circle((r1 / AU_TO_M, 0), PLANET_PLOT_SCALE,
                           color=PLANET_INFO[start_planet]["color"],
                           alpha=0.8, label=start_planet)
        self.ax.add_patch(start)

        target = plt.Circle((r2 / AU_TO_M, 0), PLANET_PLOT_SCALE,
                            color=PLANET_INFO[target_planet]["color"],
                            alpha=0.8, label=target_planet)
        self.ax.add_patch(target)

        if assist_planet:
            r_a = PLANETS[assist_planet]
            assist = plt.Circle((r_a / AU_TO_M, 0), PLANET_PLOT_SCALE,
                                color=PLANET_INFO[assist_planet]["color"],
                                alpha=0.8, label=assist_planet)
            self.ax.add_patch(assist)

    def _apply_dark_theme(self, title: str) -> None:
        """Apply dark-theme styling to the current axes."""
        self.ax.set_facecolor(STYLES["plot_bg"])
        self.ax.grid(True, linestyle="--", alpha=0.3, color="white")
        self.ax.set_title(title, color="white", pad=20)
        self.ax.set_xlabel("X (AU)", color="white")
        self.ax.set_ylabel("Y (AU)", color="white")
        self.ax.set_aspect("equal")
        for spine in self.ax.spines.values():
            spine.set_color("white")
        self.ax.tick_params(axis="both", colors="white")
        self.ax.legend(loc="upper right", facecolor=STYLES["plot_bg"],
                       edgecolor="white", labelcolor="white")

    def customize_plot(self) -> None:
        """Apply styling and redraw."""
        self._apply_dark_theme("")
        max_r = max(abs(self.ax.get_xlim()[0]), abs(self.ax.get_xlim()[1]))
        self.ax.set_xlim(-max_r * PLOT_MARGIN_FACTOR_WIDE, max_r * PLOT_MARGIN_FACTOR_WIDE)
        self.ax.set_ylim(-max_r * PLOT_MARGIN_FACTOR_WIDE, max_r * PLOT_MARGIN_FACTOR_WIDE)
        self.canvas.draw()

    # ------------------------------------------------------------------ #
    #  Animation
    # ------------------------------------------------------------------ #

    def animate_transfer(self, r1: float, r2: float, results: dict) -> None:
        """Animate the spacecraft moving along the transfer orbit."""
        self.ax.clear()
        t = np.linspace(0, results["transfer_time"], ANIMATION_FRAMES)
        start_angles = 2 * np.pi * t / (EARTH_ORBITAL_PERIOD_DAYS * SECONDS_PER_DAY)
        target_angles = 2 * np.pi * t / (MARS_ORBITAL_PERIOD_DAYS * SECONDS_PER_DAY)

        def update(frame):
            self.ax.clear()
            self.plot_orbit(r1, "#00ff00", "Start Orbit")
            self.plot_orbit(r2, "#ff3333", "Target Orbit")

            x_s = r1 * np.cos(start_angles[frame]) / AU_TO_M
            y_s = r1 * np.sin(start_angles[frame]) / AU_TO_M
            x_t = r2 * np.cos(target_angles[frame]) / AU_TO_M
            y_t = r2 * np.sin(target_angles[frame]) / AU_TO_M

            self.ax.scatter(x_s, y_s, color="blue", s=100)
            self.ax.scatter(x_t, y_t, color="red", s=100)
            self.customize_plot()

        self._anim = FuncAnimation(self.fig, update,
                                   frames=ANIMATION_FRAMES,
                                   interval=ANIMATION_INTERVAL_MS)
        self.canvas.draw()

    def start_animation(self) -> None:
        """Start the transfer animation from the GUI button."""
        try:
            start_planet = self.start_var.get()
            target_planet = self.target_var.get()

            if start_planet == target_planet:
                self.show_error("Please select different planets!")
                return

            r1 = PLANETS[start_planet]
            r2 = PLANETS[target_planet]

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

            self.animate_transfer(r1, r2, results)

        except (ValueError, KeyError) as exc:
            self.show_error(f"Animation error: {exc}")

    # ------------------------------------------------------------------ #
    #  2D / 3D Toggle
    # ------------------------------------------------------------------ #

    def toggle_view_mode(self) -> None:
        """Switch between 2D and 3D visualisation."""
        if self.view_mode.get() == "3D":
            self.show_3d_visualization()
        else:
            self.show_2d_visualization()

    def show_3d_visualization(self) -> None:
        """Render a 3D view of the selected orbits."""
        try:
            self.fig.clear()
            self.ax = self.fig.add_subplot(111, projection="3d")
            self.ax.set_facecolor(STYLES["plot_bg"])

            start_planet = self.start_var.get()
            target_planet = self.target_var.get()

            r1 = PLANETS[start_planet] / AU_TO_M
            r2 = PLANETS[target_planet] / AU_TO_M

            theta = np.linspace(0, 2 * np.pi, ORBIT_3D_POINTS)

            x1 = r1 * np.cos(theta)
            y1 = r1 * np.sin(theta)
            z1 = np.zeros_like(theta)
            self.ax.plot(x1, y1, z1, color=PLANET_INFO[start_planet]["color"],
                         label=f"{start_planet} Orbit", linestyle="--", alpha=0.7)

            incl = VISUAL_INCLINATION_3D
            x2 = r2 * np.cos(theta)
            y2 = r2 * np.sin(theta) * np.cos(incl)
            z2 = r2 * np.sin(theta) * np.sin(incl)
            self.ax.plot(x2, y2, z2, color=PLANET_INFO[target_planet]["color"],
                         label=f"{target_planet} Orbit", linestyle="--", alpha=0.7)

            self.ax.scatter([0], [0], [0], color="yellow", s=200, label="Sun")
            self.ax.scatter([r1], [0], [0], color=PLANET_INFO[start_planet]["color"],
                            s=100, label=start_planet)
            self.ax.scatter([r2], [0], [0], color=PLANET_INFO[target_planet]["color"],
                            s=100, label=target_planet)

            self.ax.set_xlabel("X (AU)", color="white")
            self.ax.set_ylabel("Y (AU)", color="white")
            self.ax.set_zlabel("Z (AU)", color="white")
            self.ax.set_title("3D Orbit Visualization", color="white")
            self.ax.tick_params(colors="white")
            self.ax.legend(loc="upper right")
            self.ax.grid(True, alpha=0.3)

            self.canvas.draw()

        except Exception as exc:
            self.show_error(f"3D visualization error: {exc}")

    def show_2d_visualization(self) -> None:
        """Switch back to 2D and recalculate."""
        try:
            self.fig.clear()
            self.ax = self.fig.add_subplot(111)
            self.ax.set_facecolor(STYLES["plot_bg"])
            self.calculate()
        except Exception as exc:
            self.show_error(f"2D visualization error: {exc}")

    # ------------------------------------------------------------------ #
    #  Mission Planner UI
    # ------------------------------------------------------------------ #

    def create_new_mission(self) -> None:
        """Create a new mission from the planner panel inputs."""
        try:
            name = self.mission_name_var.get()
            desc = self.mission_desc_var.get()

            if not name:
                self.show_error("Please enter a mission name!")
                return

            mission = self.mission_planner.create_mission(name, desc)

            self.mission_phases_text.delete(1.0, END)
            self.mission_phases_text.insert(END, f"Mission Created: {name}\n")
            self.mission_phases_text.insert(END, f"Description: {desc}\n")
            self.mission_phases_text.insert(END, f"Status: {mission['status']}\n")
            self.mission_phases_text.insert(END, "-" * 40 + "\n")
            self.mission_phases_text.insert(END, "Phases: (none yet)\n")

            messagebox.showinfo("Success", f"Mission '{name}' created successfully!")

        except Exception as exc:
            self.show_error(f"Mission creation error: {exc}")

    def add_transfer_as_phase(self) -> None:
        """Add the current transfer calculation as a mission phase."""
        try:
            mission_name = self.mission_name_var.get()

            if mission_name not in self.mission_planner.missions:
                self.show_error("Please create a mission first!")
                return

            start_planet = self.start_var.get()
            target_planet = self.target_var.get()
            transfer_type = self.transfer_type.get()

            r1 = PLANETS[start_planet]
            r2 = PLANETS[target_planet]

            if transfer_type == "Hohmann":
                results = calculate_hohmann(r1, r2)
            elif transfer_type == "Bi-elliptic":
                results = calculate_bi_elliptic(r1, r2)
            elif transfer_type == "Gravity Assist":
                assist_planet = self.assist_var.get()
                results = calculate_gravity_assist(r1, r2, assist_planet)

            payload_mass = float(self.payload_var.get())
            engine_name = self.engine_var.get()
            stages = int(self.stages_var.get())
            rocket = calculate_fuel_requirements(engine_name, results["delta_v"],
                                                  payload_mass, stages)

            phase = {
                "name": f"{start_planet} to {target_planet} ({transfer_type})",
                "duration": results["transfer_time"] / (24 * 3600),
                "delta_v": results["delta_v"] / 1000,
                "fuel_required": rocket["total_fuel_mass"],
                "success_probability": DEFAULT_SUCCESS_PROBABILITY,
                "contingency_plans": ["Abort to origin", "Use backup trajectory"],
                "dependencies": [],
            }

            self.mission_planner.add_mission_phase(mission_name, phase)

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

        except (ValueError, KeyError) as exc:
            self.show_error(f"Add phase error: {exc}")

    def calculate_mission_requirements(self) -> None:
        """Calculate and display aggregate mission requirements."""
        try:
            mission_name = self.mission_name_var.get()

            if mission_name not in self.mission_planner.missions:
                self.show_error("Please create a mission first!")
                return

            if len(self.mission_planner.missions[mission_name]["phases"]) == 0:
                self.show_error("Please add at least one phase!")
                return

            reqs = self.mission_planner.calculate_mission_requirements(mission_name)

            self.mission_phases_text.delete(1.0, END)
            self.mission_phases_text.insert(END, f"=== {mission_name} Summary ===\n\n")
            self.mission_phases_text.insert(END, f"Total Duration: {reqs['total_duration']:.1f} days\n")
            self.mission_phases_text.insert(END, f"Total Delta-V: {reqs['total_delta_v']:.2f} km/s\n")
            self.mission_phases_text.insert(END, f"Total Fuel: {reqs['total_fuel']:,.0f} kg\n")
            self.mission_phases_text.insert(END, f"Success Probability: {reqs['success_probability'] * 100:.1f}%\n")
            self.mission_phases_text.insert(END, f"Estimated Cost: ${reqs['estimated_cost']:,.0f}\n")

        except Exception as exc:
            self.show_error(f"Calculation error: {exc}")

    # ------------------------------------------------------------------ #
    #  Error Handling
    # ------------------------------------------------------------------ #

    def show_error(self, message: str) -> None:
        """Display an error in a dialog and in the results text area."""
        logger.error("GUI Error: %s", message)
        messagebox.showerror("Error", message)
        self.results_text.delete(1.0, END)
        self.results_text.insert(END, f"Error: {message}")
        self.ax.clear()
        self.ax.set_title(f"Error: {message}")
        self.canvas.draw()

    def update_plot(self, fig) -> None:
        """Redraw the canvas."""
        self.canvas.draw()
