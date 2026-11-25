import unittest
from market_intelligence.cost_model import estimate_round_trip_cost_r,CostModelError
class CostTests(unittest.TestCase):
 def test_cost_calculation(self):
  x=estimate_round_trip_cost_r(stop_distance=10,tick_size=1,tick_value_per_lot=2,volume=1,spread_ticks=1,slippage_ticks=2,commission_round_trip=4)
  self.assertEqual(x["risk_cash"],"20");self.assertEqual(x["estimated_cost_cash"],"10");self.assertEqual(x["estimated_cost_r"],"0.5")
 def test_reject_bad_input(self):
  with self.assertRaises(CostModelError):estimate_round_trip_cost_r(stop_distance=0,tick_size=1,tick_value_per_lot=1,volume=1,spread_ticks=1,slippage_ticks=0,commission_round_trip=0)
if __name__=="__main__":unittest.main()
