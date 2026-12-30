import unittest

from src.analysis.data_centre_hourly_profiles import (
    normalise_to_annual_energy,
    diurnal_multiplier,
    shift_daily_load,
)


class HourlyProfileTests(unittest.TestCase):
    def test_normalisation_preserves_annual_energy(self):
        loads = normalise_to_annual_energy([1, 2, 1], 12.0)
        self.assertAlmostEqual(sum(loads), 12_000_000)

    def test_diurnal_multiplier_order(self):
        self.assertLess(diurnal_multiplier(2), diurnal_multiplier(12))
        self.assertEqual(diurnal_multiplier(7), 1.0)

    def test_price_shift_preserves_daily_energy(self):
        rows = [
            {"date": "2025-01-01", "day_ahead_price": float(i)}
            for i in range(24)
        ]
        baseline = [100.0] * 24
        shifted = shift_daily_load(rows, baseline, 0.10)
        self.assertAlmostEqual(sum(shifted), sum(baseline))
        self.assertTrue(all(value >= 0 for value in shifted))
        self.assertLess(shifted[23], baseline[23])
        self.assertGreater(shifted[0], baseline[0])

    def test_incomplete_day_is_not_shifted(self):
        rows = [
            {"date": "2025-01-01", "day_ahead_price": float(i)}
            for i in range(23)
        ]
        baseline = [100.0] * 23
        self.assertEqual(shift_daily_load(rows, baseline), baseline)

