import unittest
from datetime import datetime, timedelta

from src.analysis.forecast_driven_scheduling_sensitivity import run_sensitivity


class ForecastSchedulingSensitivityTests(unittest.TestCase):
    def make_rows(self, days=3):
        rows = []
        start = datetime(2025, 1, 1)
        for day in range(days):
            for hour in range(24):
                stamp = start + timedelta(days=day, hours=hour)
                actual = 100.0 if hour == 12 else 50.0
                rows.append({
                    "timestamp": stamp,
                    "date": stamp.date().isoformat(),
                    "hour": hour,
                    "actual": actual,
                    "previous_same_hour": actual,
                    "trailing_same_hour_mean": actual,
                    "ridge": actual,
                    "hist_gradient_boosting": actual,
                })
        return rows

    def test_grid_contains_all_strategies_and_parameter_combinations(self):
        results = run_sensitivity(
            self.make_rows(),
            flex_values=(0.05, 0.10),
            headroom_values=(0.05, 0.20),
            deadline_values=(2, 4),
        )
        self.assertEqual(len(results), 2 * 2 * 2 * 5)
        self.assertEqual(
            {row["scheduling_strategy"] for row in results},
            {
                "previous_same_hour", "trailing_same_hour_mean", "ridge",
                "hist_gradient_boosting", "published_price_perfect_information",
            },
        )

    def test_zero_flexibility_produces_no_shift(self):
        results = run_sensitivity(
            self.make_rows(),
            flex_values=(0.0,),
            headroom_values=(0.10,),
            deadline_values=(4,),
        )
        self.assertTrue(all(row["scheduled_energy_mwh"] == 0 for row in results))
        self.assertTrue(all(
            row["realised_weighted_price_eur_mwh"]
            == row["baseline_no_shift_weighted_price_eur_mwh"]
            for row in results
        ))

    def test_empty_input_is_rejected(self):
        with self.assertRaises(ValueError):
            run_sensitivity([])


if __name__ == "__main__":
    unittest.main()
