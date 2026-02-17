"""Test Suite"""
import unittest
from budget_manager import BudgetManager, Budget


class TestBudgetManager(unittest.TestCase):
    def test_budget_enforcement(self):
        config = {'default': {'max_cost_per_request': 0.01, 'max_latency_ms': 1000, 
                              'min_quality_tier': 1, 'daily_cost_limit': 1.0}}
        manager = BudgetManager(config)
        
        # Should pass
        self.assertTrue(manager.check_request_feasible(0.005, 500, 2, 'default'))
        
        # Should fail - cost too high
        self.assertFalse(manager.check_request_feasible(0.02, 500, 2, 'default'))
        
        # Should fail - latency too high
        self.assertFalse(manager.check_request_feasible(0.005, 2000, 2, 'default'))


if __name__ == '__main__':
    unittest.main()
