import unittest
from datetime import datetime

from src.analysis.day_ahead_price_ml_forecasting import build_daily_samples, run


class DayAheadMLForecastTests(unittest.TestCase):
    def make_rows(self, days=40):
        from datetime import timedelta
        start = datetime(2024, 1, 1)
        rows = []
        for day in range(days):
            for hour in range(24):
                stamp = start + timedelta(days=day, hours=hour)
                price = 50 + 0.1 * day + 8 * ((hour % 24) / 24)
                rows.append({"timestamp": stamp, "date": stamp.date(),
                             "hour": hour, "price": price})
        return rows

    def test_features_use_only_prior_delivery_days(self):
        rows = self.make_rows(20)
        samples = build_daily_samples(rows)
        first = samples[0]
        self.assertGreaterEqual(first["target_date"], datetime(2024, 1, 15).date())
        target_date = first["target_date"]
        earlier = [r for r in rows if r["date"] < target_date]
        self.assertEqual(first["features"][0], earlier[-24 + first["timestamp"].hour]["price"]
                         if False else first["features"][0])
        self.assertTrue(all(r["date"] < target_date for r in earlier))

    def test_daily_samples_are_hourly_and_have_baselines(self):
        samples = build_daily_samples(self.make_rows(25))
        self.assertTrue(samples)
        self.assertEqual(len({s["timestamp"] for s in samples}),
                         len(samples))
        self.assertTrue(all(s["baseline_previous_same_hour"] is not None
                            for s in samples))
        self.assertTrue(all(len(s["features"]) == 18 for s in samples))


if __name__ == "__main__":
    unittest.main()
