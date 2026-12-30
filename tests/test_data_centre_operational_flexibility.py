import unittest
from src.analysis.data_centre_operational_flexibility import forecast_prices, schedule

class OperationalFlexibilityTests(unittest.TestCase):
    def setUp(self):
        self.rows=[{"date":"2025-01-01","hour":i,"price":float(24-i)} for i in range(24)]
        self.base=[100.0]*24

    def test_forecast_excludes_current_price(self):
        rows=[{"hour":0,"price":10.0},{"hour":1,"price":20.0},{"hour":0,"price":30.0}]
        self.assertEqual(forecast_prices(rows,1),[None,None,10.0])

    def test_deadline_and_capacity_are_respected(self):
        forecasts=[float(24-i) for i in range(24)]
        loads,requested,moved,_=schedule(self.rows,self.base,forecasts,0.5,0.2,2)
        self.assertAlmostEqual(sum(loads),sum(self.base))
        self.assertGreater(requested,0)
        self.assertLessEqual(moved,requested+1e-8)
        self.assertLessEqual(loads[1],120.0+1e-8)

    def test_zero_headroom_prevents_deferral(self):
        forecasts=[float(i) for i in range(24)]
        loads,requested,moved,_=schedule(self.rows,self.base,forecasts,0.3,0.0,4)
        self.assertEqual(loads,self.base)
        self.assertGreater(requested,0)
        self.assertEqual(moved,0)

    def test_zero_deadline_prevents_deferral(self):
        forecasts=[float(24-i) for i in range(24)]
        loads,_,moved,_=schedule(self.rows,self.base,forecasts,0.3,0.5,0)
        self.assertEqual(loads,self.base)
        self.assertEqual(moved,0)

if __name__=="__main__": unittest.main()
