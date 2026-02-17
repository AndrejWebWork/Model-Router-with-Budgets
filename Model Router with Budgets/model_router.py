"""Model Router - Main Orchestrator"""
import yaml
import time
from typing import Dict
from dataclasses import dataclass
import json

from budget_manager import BudgetManager
from model_adapter import ModelAdapter
from router_core import RouterCore
from complexity_analyzer import ComplexityAnalyzer
from quality_estimator import QualityEstimator
from cascaded_router import CascadedRouter


@dataclass
class RouterResponse:
    response: str
    model_used: str
    cost: float
    latency_ms: float
    quality_score: float
    routing_reason: str
    budget_remaining: float


class ModelRouter:
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        self.budget_manager = BudgetManager(config['budgets'])
        self.model_adapter = ModelAdapter(config['models'])
        self.router_core = RouterCore(config['models'], config['routing'])
        self.complexity_analyzer = ComplexityAnalyzer()
        self.quality_estimator = QualityEstimator()
        self.cascaded_router = CascadedRouter(
            self.router_core, self.model_adapter, self.quality_estimator
        )
        
        self.config = config
        self.metrics_log = []
        
    def generate(self, prompt: str, budget_name: str = "default",
                 use_cascading: bool = True, max_tokens: int = 512) -> RouterResponse:
        start_time = time.time()
        
        complexity_features = self.complexity_analyzer.analyze(prompt)
        complexity_features['estimated_tokens'] = self.complexity_analyzer.estimate_tokens(prompt)
        
        if use_cascading and self.config['routing'].get('enable_cascading', True):
            cascade_result = self.cascaded_router.cascade_generate(
                prompt, complexity_features, self.budget_manager, budget_name
            )
            
            response_text = cascade_result.final_response
            model_used = cascade_result.models_used[-1]
            cost = cascade_result.total_cost
            latency = cascade_result.total_latency
            routing_reason = f"Cascaded: {' -> '.join(cascade_result.models_used)}"
            
        else:
            decision = self.router_core.route(
                complexity_features, self.budget_manager, budget_name
            )
            
            result = self.model_adapter.generate(
                decision.selected_model, prompt, max_tokens
            )
            
            self.budget_manager.record_usage(result.actual_cost, budget_name)
            
            response_text = result.response
            model_used = decision.selected_model
            cost = result.actual_cost
            latency = result.actual_latency_ms
            routing_reason = decision.reason
        
        quality_metrics = self.quality_estimator.estimate(
            prompt, response_text,
            self.router_core.models[model_used].quality_tier
        )
        
        budget_remaining = self.budget_manager.get_remaining_budget(budget_name)
        
        self._log_request(prompt, response_text, model_used, cost, latency, 
                         quality_metrics, complexity_features)
        
        return RouterResponse(
            response=response_text,
            model_used=model_used,
            cost=cost,
            latency_ms=latency,
            quality_score=quality_metrics['quality_score'],
            routing_reason=routing_reason,
            budget_remaining=budget_remaining
        )
    
    def _log_request(self, prompt, response, model, cost, latency, quality, complexity):
        self.metrics_log.append({
            'timestamp': time.time(),
            'prompt_length': len(prompt),
            'complexity': complexity['complexity_score'],
            'model': model,
            'cost': cost,
            'latency': latency,
            'quality': quality['quality_score'],
        })
    
    def export_metrics(self, filepath: str = "metrics.json"):
        with open(filepath, 'w') as f:
            json.dump(self.metrics_log, f, indent=2)
    
    def get_stats(self) -> Dict:
        if not self.metrics_log:
            return {}
        
        total_cost = sum(m['cost'] for m in self.metrics_log)
        avg_latency = sum(m['latency'] for m in self.metrics_log) / len(self.metrics_log)
        avg_quality = sum(m['quality'] for m in self.metrics_log) / len(self.metrics_log)
        
        return {
            'total_requests': len(self.metrics_log),
            'total_cost': total_cost,
            'avg_latency_ms': avg_latency,
            'avg_quality': avg_quality,
        }
