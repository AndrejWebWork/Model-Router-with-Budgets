"""Budget Manager - Hard Constraint Enforcement"""
import time
from dataclasses import dataclass
from typing import Dict, Optional
import threading


@dataclass
class Budget:
    max_cost_per_request: float
    max_latency_ms: float
    min_quality_tier: int
    daily_cost_limit: float


class BudgetManager:
    def __init__(self, budget_config: Dict):
        self.budgets = {name: Budget(**cfg) for name, cfg in budget_config.items()}
        self.daily_costs = {}
        self.lock = threading.Lock()
        self.reset_time = time.time()
        
    def check_request_feasible(self, model_cost: float, model_latency: float, 
                               model_quality: int, budget_name: str = "default") -> bool:
        budget = self.budgets[budget_name]
        
        if model_cost > budget.max_cost_per_request:
            return False
        if model_latency > budget.max_latency_ms:
            return False
        if model_quality < budget.min_quality_tier:
            return False
            
        with self.lock:
            self._reset_if_new_day()
            current_daily = self.daily_costs.get(budget_name, 0.0)
            if current_daily + model_cost > budget.daily_cost_limit:
                return False
                
        return True
    
    def record_usage(self, cost: float, budget_name: str = "default"):
        with self.lock:
            self._reset_if_new_day()
            self.daily_costs[budget_name] = self.daily_costs.get(budget_name, 0.0) + cost
    
    def get_remaining_budget(self, budget_name: str = "default") -> float:
        with self.lock:
            self._reset_if_new_day()
            budget = self.budgets[budget_name]
            used = self.daily_costs.get(budget_name, 0.0)
            return max(0.0, budget.daily_cost_limit - used)
    
    def _reset_if_new_day(self):
        current_time = time.time()
        if current_time - self.reset_time > 86400:
            self.daily_costs.clear()
            self.reset_time = current_time
