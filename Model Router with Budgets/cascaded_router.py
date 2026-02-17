"""Cascaded Router - Multi-Step Routing with Early Exit"""
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class CascadeResult:
    final_response: str
    models_used: List[str]
    total_cost: float
    total_latency: float
    early_exit: bool


class CascadedRouter:
    def __init__(self, router_core, model_adapter, quality_estimator):
        self.router = router_core
        self.adapter = model_adapter
        self.quality = quality_estimator
        
    def cascade_generate(self, prompt: str, complexity_features: Dict,
                         budget_manager, budget_name: str = "default",
                         quality_threshold: float = 60.0) -> CascadeResult:
        models_used = []
        total_cost = 0.0
        total_latency = 0.0
        
        decision = self.router.route(complexity_features, budget_manager, budget_name)
        first_model = decision.fallback_chain[0]
        
        result1 = self.adapter.generate(first_model, prompt)
        models_used.append(first_model)
        total_cost += result1.actual_cost
        total_latency += result1.actual_latency_ms
        budget_manager.record_usage(result1.actual_cost, budget_name)
        
        quality_metrics = self.quality.estimate(
            prompt, result1.response, 
            self.router.models[first_model].quality_tier
        )
        
        if quality_metrics['quality_score'] >= quality_threshold:
            return CascadeResult(
                final_response=result1.response,
                models_used=models_used,
                total_cost=total_cost,
                total_latency=total_latency,
                early_exit=True
            )
        
        if len(decision.fallback_chain) > 1:
            second_model = decision.fallback_chain[1]
            
            estimated_cost = self.router.models[second_model].cost_per_token * 200
            if budget_manager.check_request_feasible(
                estimated_cost,
                self.router.models[second_model].avg_latency_ms,
                self.router.models[second_model].quality_tier,
                budget_name
            ):
                result2 = self.adapter.generate(second_model, prompt)
                models_used.append(second_model)
                total_cost += result2.actual_cost
                total_latency += result2.actual_latency_ms
                budget_manager.record_usage(result2.actual_cost, budget_name)
                
                return CascadeResult(
                    final_response=result2.response,
                    models_used=models_used,
                    total_cost=total_cost,
                    total_latency=total_latency,
                    early_exit=False
                )
        
        return CascadeResult(
            final_response=result1.response,
            models_used=models_used,
            total_cost=total_cost,
            total_latency=total_latency,
            early_exit=False
        )
