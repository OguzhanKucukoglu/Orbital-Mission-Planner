"""
Orbital Mission Planner - Visualization Module

Contains the OrbitVisualizer3D class for 3D orbit rendering using
Keplerian orbital elements.
"""

import logging

import numpy as np
import matplotlib.pyplot as plt

from constants import ORBIT_3D_POINTS

logger = logging.getLogger(__name__)


class OrbitVisualizer3D:
    """Renders 3D orbits from Keplerian elements on a Matplotlib Axes3D.

    Args:
        figure: A ``matplotlib.figure.Figure`` to draw on.
    """

    def __init__(self, figure: plt.Figure) -> None:
        self.fig = figure
        self.ax = self.fig.add_subplot(111, projection="3d")

    def plot_orbit_3d(
        self,
        a: float,
        e: float,
        i: float,
        omega: float,
        w: float,
    ):
        """Draw a 3D orbit from classical orbital elements.

        Args:
            a: Semi-major axis (any consistent length unit).
            e: Eccentricity (0 ≤ e < 1 for ellipses).
            i: Inclination (radians).
            omega: Longitude of ascending node (radians).
            w: Argument of periapsis (radians).

        Returns:
            The Axes3D object for further customisation.
        """
        theta = np.linspace(0, 2 * np.pi, ORBIT_3D_POINTS)
        r = a * (1 - e**2) / (1 + e * np.cos(theta))

        x_orbit = r * np.cos(theta)
        y_orbit = r * np.sin(theta)
        z_orbit = np.zeros_like(theta)

        # Rotation matrices for the three Euler angles
        R_w = np.array([
            [np.cos(w), -np.sin(w), 0],
            [np.sin(w), np.cos(w), 0],
            [0, 0, 1],
        ])

        R_i = np.array([
            [1, 0, 0],
            [0, np.cos(i), -np.sin(i)],
            [0, np.sin(i), np.cos(i)],
        ])

        R_omega = np.array([
            [np.cos(omega), -np.sin(omega), 0],
            [np.sin(omega), np.cos(omega), 0],
            [0, 0, 1],
        ])

        # Apply rotations
        points = np.vstack((x_orbit, y_orbit, z_orbit)).T
        points = points @ R_w.T
        points = points @ R_i.T
        points = points @ R_omega.T

        self.ax.plot(points[:, 0], points[:, 1], points[:, 2], "b-", alpha=0.8)

        self.ax.set_xlabel("X (AU)")
        self.ax.set_ylabel("Y (AU)")
        self.ax.set_zlabel("Z (AU)")
        self.ax.set_title("3D Orbit Visualization")

        self.ax.set_box_aspect([1, 1, 1])
        self.ax.grid(True)

        return self.ax
