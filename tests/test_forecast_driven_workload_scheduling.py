import unittest
from datetime import datetime, timedelta

from src.analysis.forecast_driven_workload_scheduling import realised_metrics, run


class ForecastDrivenSchedulingTests(unittest.TestCase):
    def make_rows(self, days=3):
        rows = []
        start = datetime(2025, 1, 1)
        for day in range(days):
            for hour in range(24):
                stamp = start + timedelta(days=day, hours=hour)
                actual = 100.0 if hour == 12 else 50.0
                rows.append({
                    "timestamp": stamp, "date": stamp.date().isoformat(),
                    "hour": hour, "actual": actual,
                    "previous_same_hour": actual,
                    "trailing_same_hour_mean": actual,
                    "ridge": actual, "hist_gradient_boosting": actual,
                })
        return rows

    def test_realised_metrics_equal_baseline_without_shift(self):
        rows = self.make_rows()
        base = [100.0] * len(rows)
        metrics = realised_metrics(rows, base, base)
        self.assertAlmostEqual(
            metrics["realised_load_weighted_price_eur_mwh"], 52.0833333333
        )
        self.assertAlmostEqual(metrics["realised_cost_reduction_vs_no_shift_eur"], 0.0)
        self.assertEqual(metrics["maximum_hourly_load_mw"], 100.0)

    def test_run_reports_forecasts_and_perfect_information(self):
        rows = self.make_rows()
        results = run(rows)
        names = {row["scheduling_strategy"] for row in results}
        self.assertEqual(names, {
            "previous_same_hour", "trailing_same_hour_mean", "ridge",
            "hist_gradient_boosting", "published_price_perfect_information",
        })
        self.assertTrue(all(row["year"] == 2025 for row in results))


if __name__ == "__main__":
    unittest.main()
