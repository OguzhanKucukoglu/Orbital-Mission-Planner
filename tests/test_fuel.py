"""
Orbital Mission Planner - Fuel Calculation Tests

Validates fuel requirements, cost calculations, and stage
optimisation logic against expected values and edge cases.
"""

import unittest

from constants import FUEL_PRICES
from physics import (
    calculate_fuel_requirements,
    calculate_fuel_cost,
    optimize_stages,
)


class TestFuelCalculations(unittest.TestCase):
    """Test fuel requirement and cost calculations."""

    def test_fuel_requirements_positive(self) -> None:
        """Total fuel mass should always be positive."""
        result = calculate_fuel_requirements("Merlin 1D", 5000, 1000, 2)
        self.assertGreater(result["total_fuel_mass"], 0)
        self.assertGreater(result["total_cost"], 0)

    def test_fuel_stages_count(self) -> None:
        """Number of stage results should match requested stages."""
        for stages in range(1, 5):
            result = calculate_fuel_requirements("Merlin 1D", 3000, 500, stages)
            self.assertEqual(len(result["stages"]), stages)

    def test_fuel_cost_known_types(self) -> None:
        """Known fuel types should return correct cost."""
        for fuel_type, price in FUEL_PRICES.items():
            cost = calculate_fuel_cost(100, fuel_type)
            self.assertAlmostEqual(cost, 100 * price)

    def test_fuel_cost_unknown_type_raises(self) -> None:
        """Unknown fuel type should raise KeyError."""
        with self.assertRaises(KeyError):
            calculate_fuel_cost(100, "Hydrazine")

    def test_unknown_engine_raises(self) -> None:
        """Unknown engine should raise KeyError."""
        with self.assertRaises(KeyError):
            calculate_fuel_requirements("Unknown Engine", 5000, 1000, 1)

    def test_negative_payload_raises(self) -> None:
        """Negative payload mass should raise ValueError."""
        with self.assertRaises(ValueError):
            calculate_fuel_requirements("Merlin 1D", 5000, -100, 1)

    def test_zero_stages_raises(self) -> None:
        """Zero stages should raise ValueError."""
        with self.assertRaises(ValueError):
            calculate_fuel_requirements("Merlin 1D", 5000, 1000, 0)


class TestOptimizeStages(unittest.TestCase):
    """Test stage optimisation."""

    def test_returns_best_cost(self) -> None:
        """Optimised result should have the lowest cost among 1-4 stages."""
        opt = optimize_stages("Merlin 1D", 5000, 1000)
        self.assertIn("optimal_stages", opt)

        for stages in range(1, 5):
            other = calculate_fuel_requirements("Merlin 1D", 5000, 1000, stages)
            self.assertLessEqual(opt["total_cost"], other["total_cost"])


if __name__ == "__main__":
    unittest.main()
