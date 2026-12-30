import unittest

from src.analysis.day_ahead_price_forecast_evaluation import evaluate, make_forecasts, score


class ForecastEvaluationTests(unittest.TestCase):
    def test_forecasts_use_only_prior_observations(self):
        rows = [
            {"date": "2025-01-01", "hour": 0, "year": 2025, "price": 10.0,
             "timestamp": __import__("datetime").datetime(2025, 1, 1, 0)},
            {"date": "2025-01-01", "hour": 1, "year": 2025, "price": 20.0,
             "timestamp": __import__("datetime").datetime(2025, 1, 1, 1)},
            {"date": "2025-01-02", "hour": 0, "year": 2025, "price": 30.0,
             "timestamp": __import__("datetime").datetime(2025, 1, 2, 0)},
        ]
        result = make_forecasts(rows, lookback=1)
        self.assertEqual(result["hourly_persistence"], [None, 10.0, 20.0])
        self.assertEqual(result["previous_day_same_hour"], [None, None, 10.0])
        self.assertEqual(result["trailing_same_hour_mean"], [None, None, 10.0])

    def test_score_metrics(self):
        result = score([10.0, 20.0], [12.0, 17.0])
        self.assertEqual(result["observations"], 2)
        self.assertAlmostEqual(result["mae_eur_mwh"], 2.5)
        self.assertAlmostEqual(result["rmse_eur_mwh"], (13 / 2) ** 0.5)
        self.assertAlmostEqual(result["mean_error_eur_mwh"], -0.5)

    def test_evaluation_reports_each_model(self):
        from datetime import datetime
        rows = []
        prices = [10.0, 12.0, 14.0, 13.0]
        for i, price in enumerate(prices):
            rows.append({"date": f"2025-01-0{i+1}", "hour": 8, "year": 2025,
                         "price": price, "timestamp": datetime(2025, 1, i+1, 8)})
        result = evaluate(rows, lookback=2)
        self.assertEqual({r["forecast_model"] for r in result},
                         {"hourly_persistence", "previous_day_same_hour",
                          "trailing_same_hour_mean"})
        self.assertTrue(all(r["observations"] > 0 for r in result))


if __name__ == "__main__":
    unittest.main()
