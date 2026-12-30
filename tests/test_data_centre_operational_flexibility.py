import unittest
from datetime import datetime

from src.analysis.data_centre_operational_flexibility import (
    forecast_by_hour_at_release,
    schedule,
)


class OperationalFlexibilityTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"date": "2025-01-01", "hour": i, "price": float(24 - i),
             "timestamp": datetime(2025, 1, 1, i)}
            for i in range(24)
        ]
        self.base = [100.0] * 24
        self.forecasts = [{hour: float(hour) for hour in range(24)}
                          for _ in self.rows]

    def test_forecast_snapshot_excludes_current_and_future_prices(self):
        rows = [
            {"hour": 0, "price": 10.0},
            {"hour": 1, "price": 20.0},
            {"hour": 0, "price": 30.0},
        ]
        forecasts = forecast_by_hour_at_release(rows, 1)
        self.assertEqual(forecasts[0], {})
        self.assertEqual(forecasts[1], {0: 10.0})
        self.assertEqual(forecasts[2], {0: 10.0, 1: 20.0})

    def test_deadline_capacity_and_energy_conservation(self):
        loads, requested, moved, _ = schedule(
            self.rows, self.base, self.forecasts, 0.5, 0.2, 2
        )
        self.assertAlmostEqual(sum(loads), sum(self.base))
        self.assertGreater(requested, 0)
        self.assertLessEqual(moved, requested + 1e-8)
        self.assertTrue(all(load <= 120.0 + 1e-8 for load in loads))

    def test_zero_headroom_prevents_deferral(self):
        loads, requested, moved, _ = schedule(
            self.rows, self.base, self.forecasts, 0.3, 0.0, 4
        )
        self.assertEqual(loads, self.base)
        self.assertGreater(requested, 0)
        self.assertEqual(moved, 0)

    def test_zero_deadline_prevents_deferral(self):
        loads, _, moved, _ = schedule(
            self.rows, self.base, self.forecasts, 0.3, 0.5, 0
        )
        self.assertEqual(loads, self.base)
        self.assertEqual(moved, 0)

    def test_no_future_forecast_means_no_deferral(self):
        empty = [{} for _ in self.rows]
        loads, requested, moved, covered = schedule(
            self.rows, self.base, empty, 0.3, 0.5, 4
        )
        self.assertEqual(loads, self.base)
        self.assertEqual(requested, 0)
        self.assertEqual(moved, 0)
        self.assertEqual(covered, 0)


if __name__ == "__main__":
    unittest.main()
