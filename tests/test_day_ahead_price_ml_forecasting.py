import unittest
from datetime import datetime, timedelta

from src.analysis.day_ahead_price_ml_forecasting import (\n    build_daily_samples, diagnostics_by_month_and_spikes\n)


class DayAheadMLForecastTests(unittest.TestCase):
    def make_rows(self, days=40):
        start = datetime(2024, 1, 1)
        rows = []
        for day in range(days):
            for hour in range(24):
                stamp = start + timedelta(days=day, hours=hour)
                price = 50 + 0.1 * day + 8 * (hour / 24)
                rows.append({"timestamp": stamp, "date": stamp.date(),
                             "hour": stamp.hour, "price": price})
        return rows

    def test_features_use_only_prior_delivery_days(self):
        rows = self.make_rows(20)
        samples = build_daily_samples(rows)
        first = samples[0]
        self.assertEqual(first["target_date"], datetime(2024, 1, 15).date())
        self.assertEqual(first["timestamp"].hour, 0)
        # Same-hour lag 1 is the price at hour 00 on the preceding delivery day.
        self.assertAlmostEqual(first["features"][0], 51.3)

        changed_target = [
            {**row, "price": row["price"] + 1000}
            if row["date"] == first["target_date"] else row
            for row in rows
        ]
        changed_samples = build_daily_samples(changed_target)
        changed_first = changed_samples[0]
        self.assertEqual(first["features"], changed_first["features"])

    def test_monthly_and_spike_diagnostics_cover_models(self):
        rows = []
        for day in range(1, 11):
            for hour in range(24):
                actual = float(day * 10 + hour)
                rows.append({
                    "delivery_date": f"2025-01-{day:02d}",
                    "actual_price_eur_mwh": actual,
                    "previous_same_hour_eur_mwh": actual + 1,
                    "trailing_same_hour_mean_eur_mwh": actual + 2,
                    "ridge_forecast_eur_mwh": actual + 3,
                    "hist_gradient_boosting_forecast_eur_mwh": actual + 4,
                })
        result = diagnostics_by_month_and_spikes(rows)
        self.assertEqual(len(result), 2 * 4)
        self.assertEqual({row["group_type"] for row in result},
                         {"month", "top_decile_price_hours"})
        self.assertTrue(all(row["observations"] > 0 for row in result))

    def test_daily_samples_are_hourly_and_have_baselines(self):
        samples = build_daily_samples(self.make_rows(25))
        self.assertTrue(samples)
        self.assertEqual(len({s["timestamp"] for s in samples}), len(samples))
        self.assertTrue(all(s["baseline_previous_same_hour"] is not None
                            for s in samples))
        self.assertTrue(all(len(s["features"]) == 18 for s in samples))


if __name__ == "__main__":
    unittest.main()
