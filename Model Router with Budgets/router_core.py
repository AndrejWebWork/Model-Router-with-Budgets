"""Router Core - Intelligent Model Selection"""
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass
import pickle
import os


@dataclass
class ModelProfile:
    name: str
    cost_per_token: float
    avg_latency_ms: float
    quality_tier: int
    max_context: int
    type: str = "causal_lm"


@dataclass
class RoutingDecision:
    selected_model: str
    reason: str
    estimated_cost: float
    estimated_latency: float
    fallback_chain: List[str]


class RouterCore:
    def __init__(self, model_configs: Dict, routing_config: Dict):
        self.models = {name: ModelProfile(**{k: v for k, v in cfg.items()}) for name, cfg in model_configs.items()}
        self.config = routing_config
        self.strategy = routing_config.get('strategy', 'rule_based')
        self.learned_policy = None
        
        if self.strategy in ['learned', 'hybrid']:
            self._load_learned_policy()
    
    def route(self, complexity_features: Dict, budget_manager, 
              budget_name: str = "default") -> RoutingDecision:
        complexity = complexity_features['complexity_score']
        estimated_tokens = complexity_features.get('estimated_tokens', 100)
        
        candidates = self._get_feasible_candidates(
            estimated_tokens, budget_manager, budget_name
        )
        
        if not candidates:
            fallback = self.config.get('fallback_model', 'small_fast')
            return RoutingDecision(
                selected_model=fallback,
                reason="No feasible candidates - using fallback",
                estimated_cost=0.0,
                estimated_latency=0.0,
                fallback_chain=[fallback]
            )
        
        if self.strategy == 'rule_based':
            selected = self._rule_based_selection(complexity, candidates)
        elif self.strategy == 'learned':
            selected = self._learned_selection(complexity_features, candidates)
        else:
            selected = self._hybrid_selection(complexity_features, candidates)
        
        model_profile = self.models[selected]
        estimated_cost = model_profile.cost_per_token * estimated_tokens
        
        fallback_chain = [selected] + [c for c in candidates if c != selected][:2]
        
        return RoutingDecision(
            selected_model=selected,
            reason=f"Strategy: {self.strategy}, Complexity: {complexity:.1f}",
            estimated_cost=estimated_cost,
            estimated_latency=model_profile.avg_latency_ms,
            fallback_chain=fallback_chain
        )
    
    def _get_feasible_candidates(self, estimated_tokens: int, 
                                 budget_manager, budget_name: str) -> List[str]:
        candidates = []
        
        for model_name, profile in self.models.items():
            estimated_cost = profile.cost_per_token * estimated_tokens
            
            if budget_manager.check_request_feasible(
                estimated_cost, profile.avg_latency_ms, 
                profile.quality_tier, budget_name
            ):
                candidates.append(model_name)
        
        candidates.sort(key=lambda m: self.models[m].cost_per_token)
        return candidates
    
    def _rule_based_selection(self, complexity: float, candidates: List[str]) -> str:
        threshold_simple = self.config.get('complexity_threshold_simple', 50)
        threshold_medium = self.config.get('complexity_threshold_medium', 200)
        
        if complexity < threshold_simple:
            return candidates[0]
        elif complexity < threshold_medium:
            for model in candidates:
                if self.models[model].quality_tier >= 2:
                    return model
            return candidates[-1]
        else:
            return candidates[-1]
    
    def _learned_selection(self, features: Dict, candidates: List[str]) -> str:
        if self.learned_policy is None:
            return self._rule_based_selection(features['complexity_score'], candidates)
        
        feature_vec = np.array([
            features['complexity_score'],
            features['length'],
            features['word_count'],
            features['unique_ratio'],
            features['reasoning_indicators'],
        ]).reshape(1, -1)
        
        try:
            predicted_tier = self.learned_policy.predict(feature_vec)[0]
            
            for model in reversed(candidates):
                if self.models[model].quality_tier <= predicted_tier:
                    return model
            return candidates[-1]
        except:
            return self._rule_based_selection(features['complexity_score'], candidates)
    
    def _hybrid_selection(self, features: Dict, candidates: List[str]) -> str:
        rule_choice = self._rule_based_selection(features['complexity_score'], candidates)
        learned_choice = self._learned_selection(features, candidates)
        
        if learned_choice in candidates[:len(candidates)//2]:
            return learned_choice
        return rule_choice
    
    def _load_learned_policy(self):
        policy_path = 'routing_policy.pkl'
        if os.path.exists(policy_path):
            try:
                with open(policy_path, 'rb') as f:
                    self.learned_policy = pickle.load(f)
            except:
                self.learned_policy = None
    
    def train_policy(self, training_data: List[Tuple[Dict, str, float]]):
        from sklearn.ensemble import RandomForestClassifier
        
        X = []
        y = []
        
        for features, model, quality in training_data:
            X.append([
                features['complexity_score'],
                features['length'],
                features['word_count'],
                features['unique_ratio'],
                features['reasoning_indicators'],
            ])
            y.append(self.models[model].quality_tier)
        
        self.learned_policy = RandomForestClassifier(n_estimators=50, random_state=42)
        self.learned_policy.fit(X, y)
        
        with open('routing_policy.pkl', 'wb') as f:
            pickle.dump(self.learned_policy, f)
