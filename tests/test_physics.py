"""
Orbital Mission Planner - Transfer Orbit Tests

Validates Hohmann, bi-elliptic, and gravity-assist transfer calculations
against known orbital mechanics values and edge cases.
"""

import unittest

from constants import AU_TO_M, SECONDS_PER_DAY, PLANETS
from physics import (
    calculate_hohmann,
    calculate_bi_elliptic,
    calculate_gravity_assist,
)


class TestHohmannTransfer(unittest.TestCase):
    """Test Hohmann transfer calculations against known orbital mechanics values."""

    def test_earth_to_mars(self) -> None:
        """Hohmann Earth→Mars should give ~258 days and ~5.6 km/s delta-v."""
        r1 = 1.0 * AU_TO_M  # Earth
        r2 = 1.524 * AU_TO_M  # Mars
        result = calculate_hohmann(r1, r2)

        transfer_days = result["transfer_time"] / (SECONDS_PER_DAY)
        delta_v_km_s = result["delta_v"] / 1000

        # Theoretical Hohmann: ~259 days, ~5.6 km/s
        self.assertAlmostEqual(transfer_days, 259, delta=5,
                               msg=f"Expected ~259 days, got {transfer_days:.1f}")
        self.assertAlmostEqual(delta_v_km_s, 5.6, delta=0.5,
                               msg=f"Expected ~5.6 km/s, got {delta_v_km_s:.2f}")

    def test_same_orbit_gives_zero_dv(self) -> None:
        """Transfer between identical orbits should yield delta-v ≈ 0."""
        r = 1.0 * AU_TO_M
        result = calculate_hohmann(r, r)
        self.assertAlmostEqual(result["delta_v"], 0.0, places=2)

    def test_transfer_time_positive(self) -> None:
        """Transfer time must always be positive."""
        result = calculate_hohmann(1.0 * AU_TO_M, 5.204 * AU_TO_M)
        self.assertGreater(result["transfer_time"], 0)

    def test_a_transfer_is_average(self) -> None:
        """Semi-major axis of the transfer orbit should be (r1 + r2) / 2."""
        r1 = 1.0 * AU_TO_M
        r2 = 1.524 * AU_TO_M
        result = calculate_hohmann(r1, r2)
        self.assertAlmostEqual(result["a_transfer"], (r1 + r2) / 2)

    def test_negative_radius_raises(self) -> None:
        """Negative radius should raise ValueError."""
        with self.assertRaises(ValueError):
            calculate_hohmann(-1.0, 1.524 * AU_TO_M)

    def test_zero_radius_raises(self) -> None:
        """Zero radius should raise ValueError."""
        with self.assertRaises(ValueError):
            calculate_hohmann(0, 1.524 * AU_TO_M)


class TestBiEllipticTransfer(unittest.TestCase):
    """Test bi-elliptic transfer calculations."""

    def test_basic_bi_elliptic(self) -> None:
        """Bi-elliptic transfer should produce valid results."""
        r1 = 1.0 * AU_TO_M
        r2 = 1.524 * AU_TO_M
        result = calculate_bi_elliptic(r1, r2)

        self.assertIn("transfer_time", result)
        self.assertIn("delta_v", result)
        self.assertIn("a_transfer1", result)
        self.assertIn("a_transfer2", result)
        self.assertGreater(result["transfer_time"], 0)
        self.assertGreater(result["delta_v"], 0)

    def test_bi_elliptic_longer_than_hohmann(self) -> None:
        """Bi-elliptic should take longer than Hohmann for the same endpoints."""
        r1 = 1.0 * AU_TO_M
        r2 = 1.524 * AU_TO_M
        hohmann = calculate_hohmann(r1, r2)
        biellip = calculate_bi_elliptic(r1, r2)
        self.assertGreater(biellip["transfer_time"], hohmann["transfer_time"])

    def test_custom_r_max(self) -> None:
        """Specifying a custom r_max should be used in the calculation."""
        r1 = 1.0 * AU_TO_M
        r2 = 1.524 * AU_TO_M
        r_max = 5.0 * AU_TO_M
        result = calculate_bi_elliptic(r1, r2, r_max=r_max)
        self.assertEqual(result["r_max"], r_max)


class TestGravityAssist(unittest.TestCase):
    """Test gravity assist transfer calculations."""

    def test_gravity_assist_basic(self) -> None:
        """Gravity assist should return valid results."""
        r1 = 1.0 * AU_TO_M
        r2 = 5.204 * AU_TO_M
        result = calculate_gravity_assist(r1, r2, "Venus")

        self.assertIn("delta_v", result)
        self.assertIn("velocity_boost", result)
        self.assertGreater(result["velocity_boost"], 0)
        self.assertEqual(result["assist_planet"], "Venus")

    def test_gravity_assist_reduces_delta_v(self) -> None:
        """Gravity assist delta-v should be less than two Hohmann legs combined."""
        r1 = 1.0 * AU_TO_M
        r2 = 5.204 * AU_TO_M
        ga = calculate_gravity_assist(r1, r2, "Mars")

        r_assist = PLANETS["Mars"]
        leg1 = calculate_hohmann(r1, r_assist)
        leg2 = calculate_hohmann(r_assist, r2)
        combined = leg1["delta_v"] + leg2["delta_v"]

        self.assertLess(ga["delta_v"], combined)

    def test_unknown_planet_raises(self) -> None:
        """Unknown assist planet should raise KeyError."""
        with self.assertRaises(KeyError):
            calculate_gravity_assist(1.0 * AU_TO_M, 5.204 * AU_TO_M, "Pluto")


if __name__ == "__main__":
    unittest.main()
