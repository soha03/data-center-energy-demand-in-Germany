import unittest
from datetime import datetime

from src.analysis.data_centre_operational_flexibility import schedule


class OperationalFlexibilityTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"date": "2025-01-01", "hour": i, "price": float(24 - i),
             "timestamp": datetime(2025, 1, 1, i)}
            for i in range(24)
        ]
        self.base = [100.0] * 24

    def test_deadline_capacity_and_energy_conservation(self):
        loads, requested, moved, _ = schedule(
            self.rows, self.base, 0.5, 0.2, 2
        )
        self.assertAlmostEqual(sum(loads), sum(self.base))
        self.assertGreater(requested, 0)
        self.assertLessEqual(moved, requested + 1e-8)
        self.assertTrue(all(load <= 120.0 + 1e-8 for load in loads))

    def test_lowest_published_price_receives_shifted_load(self):
        rows = [
            {"date": "2025-01-01", "hour": i, "price": price}
            for i, price in enumerate([50, 40, 30, 20, 10, 0])
        ]
        base = [100.0] * 6
        loads, _, moved, _ = schedule(rows, base, 0.5, 0.5, 2)
        self.assertGreater(moved, 0)
        self.assertAlmostEqual(sum(loads), sum(base))
        self.assertTrue(any(loads[i] > base[i] for i in range(1, len(base))))
        self.assertTrue(all(load <= base[i] * 1.5 + 1e-8
                            for i, load in enumerate(loads)))


    def test_does_not_shift_work_into_more_expensive_hours(self):
        rows = [
            {"date": "2025-01-01", "hour": i, "price": float(i)}
            for i in range(6)
        ]
        base = [100.0] * 6
        loads, requested, moved, covered = schedule(rows, base, 0.5, 0.5, 3)
        self.assertEqual(loads, base)
        self.assertEqual(requested, 0)
        self.assertEqual(moved, 0)
        self.assertEqual(covered, 0)

    def test_zero_headroom_prevents_deferral(self):
        loads, requested, moved, _ = schedule(
            self.rows, self.base, 0.3, 0.0, 4
        )
        self.assertEqual(loads, self.base)
        self.assertGreater(requested, 0)
        self.assertEqual(moved, 0)

    def test_zero_deadline_prevents_deferral(self):
        loads, _, moved, _ = schedule(
            self.rows, self.base, 0.3, 0.5, 0
        )
        self.assertEqual(loads, self.base)
        self.assertEqual(moved, 0)

    def test_jobs_do_not_cross_delivery_day(self):
        rows = [
            {"date": "2025-01-01", "hour": 23, "price": 50.0},
            {"date": "2025-01-02", "hour": 0, "price": 0.0},
        ]
        loads, requested, moved, _ = schedule(rows, [100.0, 100.0], 0.5, 1.0, 2)
        self.assertEqual(loads, [100.0, 100.0])
        self.assertEqual(requested, 0)
        self.assertEqual(moved, 0)


if __name__ == "__main__":
    unittest.main()
