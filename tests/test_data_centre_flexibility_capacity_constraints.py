import unittest

from src.analysis.data_centre_flexibility_capacity_constraints import (
    constrained_shift,
)


class CapacityConstraintTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"date": "2025-01-01", "price": float(i)}
            for i in range(24)
        ]
        self.base = [100.0] * 24

    def test_energy_is_conserved(self):
        shifted, requested, moved = constrained_shift(
            self.rows, self.base, 0.20, 0.10
        )
        self.assertAlmostEqual(sum(shifted), sum(self.base))
        self.assertGreater(requested, 0)
        self.assertGreater(moved, 0)

    def test_receiver_cap_is_respected(self):
        shifted, _, _ = constrained_shift(
            self.rows, self.base, 0.30, 0.05
        )
        for i in range(6):
            self.assertLessEqual(shifted[i], self.base[i] * 1.05 + 1e-8)

    def test_unavailable_headroom_prevents_shift(self):
        shifted, requested, moved = constrained_shift(
            self.rows, self.base, 0.30, 0.0
        )
        self.assertEqual(shifted, self.base)
        self.assertGreater(requested, 0)
        self.assertEqual(moved, 0)

    def test_incomplete_day_is_not_shifted(self):
        rows = self.rows[:23]
        base = self.base[:23]
        shifted, _, moved = constrained_shift(rows, base, 0.20, 0.20)
        self.assertEqual(shifted, base)
        self.assertEqual(moved, 0)


if __name__ == "__main__":
    unittest.main()
