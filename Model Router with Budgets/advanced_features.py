"""Advanced Features - Meta-Learning & Task Embeddings"""
import numpy as np
from typing import List, Dict


class TaskEmbedder:
    """Generate task embeddings for routing"""
    
    def embed(self, prompt: str) -> np.ndarray:
        """Simple embedding using TF-IDF-like features"""
        words = prompt.lower().split()
        
        # Feature vector
        features = [
            len(words),
            len(set(words)) / max(len(words), 1),
            sum(1 for w in words if len(w) > 8),
            sum(1 for w in words if w in ['why', 'how', 'explain']),
            sum(1 for w in words if w in ['code', 'function', 'algorithm']),
        ]
        
        return np.array(features)


class MetaLearner:
    """Learn routing policies from experience"""
    
    def __init__(self):
        self.experience_buffer = []
    
    def add_experience(self, features: Dict, model: str, quality: float, cost: float):
        """Store experience for learning"""
        self.experience_buffer.append({
            'features': features,
            'model': model,
            'quality': quality,
            'cost': cost,
            'efficiency': quality / max(cost, 0.0001)
        })
    
    def get_best_model_for_task(self, features: Dict) -> str:
        """Recommend model based on similar past tasks"""
        if not self.experience_buffer:
            return None
        
        # Find similar tasks
        similarities = []
        for exp in self.experience_buffer:
            sim = self._similarity(features, exp['features'])
            similarities.append((sim, exp))
        
        # Get top-k similar
        top_k = sorted(similarities, reverse=True)[:5]
        
        # Return model with best efficiency
        best = max(top_k, key=lambda x: x[1]['efficiency'])
        return best[1]['model']
    
    def _similarity(self, f1: Dict, f2: Dict) -> float:
        """Compute feature similarity"""
        score = 0.0
        if abs(f1['complexity_score'] - f2['complexity_score']) < 50:
            score += 0.5
        if f1.get('task_type') == f2.get('task_type'):
            score += 0.5
        return score
