"""
Orbital Mission Planner - Perturbation Model Tests

Validates atmospheric drag, solar radiation, J2 geopotential, and
third-body gravitational perturbation calculations.
"""

import unittest
import numpy as np

from physics import OrbitalPerturbations


class TestOrbitalPerturbations(unittest.TestCase):
    """Test perturbation calculations."""

    def setUp(self) -> None:
        self.pert = OrbitalPerturbations()

    def test_atmospheric_drag_decreases_with_altitude(self) -> None:
        """Higher altitudes should produce less drag force."""
        low = self.pert.calculate_atmospheric_drag(
            altitude=200_000, velocity=7700, area=10, mass=1000,
        )
        high = self.pert.calculate_atmospheric_drag(
            altitude=500_000, velocity=7600, area=10, mass=1000,
        )
        self.assertGreater(low["drag_force"], high["drag_force"])

    def test_drag_requires_positive_mass(self) -> None:
        """Mass <= 0 should raise ValueError."""
        with self.assertRaises(ValueError):
            self.pert.calculate_atmospheric_drag(
                altitude=300_000, velocity=7700, area=10, mass=0,
            )

    def test_solar_radiation_positive(self) -> None:
        """Solar radiation acceleration should be positive."""
        acc = self.pert.calculate_solar_radiation(area=10, mass=1000, distance_from_sun=1.0)
        self.assertGreater(acc, 0)

    def test_j2_perturbation_symmetric(self) -> None:
        """J2 should give finite results for a non-zero position vector."""
        r = np.array([7e6, 0, 0])
        result = self.pert.calculate_J2_perturbation(r, inclination=0.5)
        self.assertTrue(np.isfinite(result["delta_omega"]))
        self.assertTrue(np.isfinite(result["delta_w"]))

    def test_third_body_zero_distance(self) -> None:
        """If the third body is at the same position, return zero acceleration."""
        r_sat = np.array([1e7, 0, 0])
        r_body = np.array([1e7, 0, 0])
        acc = self.pert.calculate_third_body_effect(r_sat, r_body, 5.97e24)
        np.testing.assert_array_almost_equal(acc, np.zeros(3))


if __name__ == "__main__":
    unittest.main()
