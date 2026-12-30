import unittest

from src.analysis.data_centre_profile_sensitivity import (
    DIURNAL_PATTERNS,
    multiplier,
    normalise,
    shift_by_day,
)


class DataCentreSensitivityTests(unittest.TestCase):
    def test_normalisation_preserves_annual_energy(self):
        loads = normalise([1.0, 2.0, 1.0], 10.0)
        self.assertAlmostEqual(sum(loads), 10_000_000)

    def test_diurnal_patterns_have_expected_order(self):
        moderate = DIURNAL_PATTERNS["moderate"]
        pronounced = DIURNAL_PATTERNS["pronounced"]
        self.assertLess(multiplier(2, pronounced), multiplier(2, moderate))
        self.assertGreater(multiplier(12, pronounced), multiplier(12, moderate))

    def test_zero_flexibility_leaves_profile_unchanged(self):
        rows = [{"date": "2025-01-01", "price": float(i)} for i in range(24)]
        loads = [100.0] * 24
        self.assertEqual(shift_by_day(rows, loads, 0.0), loads)

    def test_shift_preserves_energy_and_nonnegative_load(self):
        rows = [{"date": "2025-01-01", "price": float(i)} for i in range(24)]
        loads = [100.0 + i for i in range(24)]
        shifted = shift_by_day(rows, loads, 0.30)
        self.assertAlmostEqual(sum(shifted), sum(loads))
        self.assertTrue(all(value >= 0 for value in shifted))
        self.assertLess(shifted[23], loads[23])
        self.assertGreater(shifted[0], loads[0])

    def test_incomplete_day_is_not_shifted(self):
        rows = [{"date": "2025-03-30", "price": float(i)} for i in range(23)]
        loads = [100.0] * 23
        self.assertEqual(shift_by_day(rows, loads, 0.20), loads)


if __name__ == "__main__":
    unittest.main()
