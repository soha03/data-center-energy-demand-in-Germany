import unittest
from datetime import datetime

from src.analysis.data_centre_operational_flexibility_optimised import (
    optimise_schedule,
)


class OptimisedOperationalFlexibilityTests(unittest.TestCase):
    def test_energy_conservation_and_receiver_capacity(self):
        rows = [
            {"date": "2025-01-01", "hour": i, "price": float(30 - i),
             "timestamp": datetime(2025, 1, 1, i)}
            for i in range(6)
        ]
        base = [100.0] * 6
        loads, requested, moved, covered = optimise_schedule(
            rows, base, 0.5, 0.2, 2
        )
        self.assertAlmostEqual(sum(loads), sum(base), places=7)
        self.assertGreater(requested, 0)
        self.assertGreater(moved, 0)
        self.assertLessEqual(moved, requested + 1e-8)
        self.assertTrue(all(load <= 120.0 + 1e-8 for load in loads))
        self.assertGreater(covered, 0)

    def test_never_moves_to_equal_or_more_expensive_hour(self):
        rows = [
            {"date": "2025-01-01", "hour": i, "price": float(i)}
            for i in range(6)
        ]
        base = [100.0] * 6
        loads, requested, moved, covered = optimise_schedule(
            rows, base, 0.5, 0.5, 3
        )
        self.assertEqual(loads, base)
        self.assertEqual(requested, 0)
        self.assertEqual(moved, 0)
        self.assertEqual(covered, 0)

    def test_jobs_do_not_cross_local_day_boundary(self):
        rows = [
            {"date": "2025-01-01", "hour": 23, "price": 50.0},
            {"date": "2025-01-02", "hour": 0, "price": 0.0},
        ]
        loads, requested, moved, covered = optimise_schedule(
            rows, [100.0, 100.0], 0.5, 1.0, 2
        )
        self.assertEqual(loads, [100.0, 100.0])
        self.assertEqual(requested, 0)
        self.assertEqual(moved, 0)
        self.assertEqual(covered, 0)

    def test_global_solution_is_at_least_as_good_as_greedy_example(self):
        # Both release jobs compete for the same cheap receiver. The LP assigns
        # the scarce capacity to the release with the larger price difference.
        rows = [
            {"date": "2025-01-01", "hour": 0, "price": 20.0},
            {"date": "2025-01-01", "hour": 1, "price": 100.0},
            {"date": "2025-01-01", "hour": 2, "price": 0.0},
        ]
        base = [100.0, 100.0, 100.0]
        loads, requested, moved, _ = optimise_schedule(
            rows, base, 0.5, 0.5, 2
        )
        # The 100 EUR/MWh release receives the full 50 MWh of headroom.
        self.assertAlmostEqual(loads[0], 100.0)
        self.assertAlmostEqual(loads[1], 50.0)
        self.assertAlmostEqual(loads[2], 150.0)
        self.assertAlmostEqual(moved, 50.0)
        self.assertAlmostEqual(sum(loads), sum(base))
        self.assertGreater(requested, moved)

    def test_zero_flexibility_returns_baseline(self):
        rows = [
            {"date": "2025-01-01", "hour": i, "price": float(10 - i)}
            for i in range(4)
        ]
        base = [100.0] * 4
        loads, requested, moved, covered = optimise_schedule(
            rows, base, 0.0, 0.5, 2
        )
        self.assertEqual(loads, base)
        self.assertEqual(requested, 0)
        self.assertEqual(moved, 0)
        self.assertEqual(covered, 0)


if __name__ == "__main__":
    unittest.main()
