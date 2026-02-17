"""Quality Estimator - Free Output Quality Assessment"""
import re
from typing import Dict


class QualityEstimator:
    def estimate(self, prompt: str, response: str, model_tier: int) -> Dict[str, float]:
        response_length = len(response)
        prompt_length = len(prompt)
        length_ratio = response_length / max(prompt_length, 1)
        
        sentences = re.split(r'[.!?]+', response)
        valid_sentences = [s for s in sentences if len(s.strip()) > 10]
        avg_sentence_length = sum(len(s.split()) for s in valid_sentences) / max(len(valid_sentences), 1)
        
        words = response.lower().split()
        unique_ratio = len(set(words)) / max(len(words), 1)
        
        uncertainty_markers = len(re.findall(
            r'\b(maybe|perhaps|possibly|might|could be|not sure|unclear)\b', 
            response.lower()
        ))
        
        is_truncated = response.endswith('..') or len(response) < 20
        
        quality_score = (
            min(length_ratio * 20, 30) +
            min(unique_ratio * 40, 40) +
            min(avg_sentence_length / 20 * 20, 20) +
            (10 if not is_truncated else 0) -
            (uncertainty_markers * 2)
        )
        
        quality_score *= (0.7 + model_tier * 0.15)
        
        return {
            'quality_score': max(0, min(quality_score, 100)),
            'length_ratio': length_ratio,
            'unique_ratio': unique_ratio,
            'avg_sentence_length': avg_sentence_length,
            'uncertainty_markers': uncertainty_markers,
            'is_complete': not is_truncated,
            'confidence': 'high' if uncertainty_markers == 0 else 'medium' if uncertainty_markers < 3 else 'low'
        }
    
    def self_consistency_check(self, responses: list) -> float:
        if len(responses) < 2:
            return 1.0
        
        word_sets = [set(r.lower().split()) for r in responses]
        
        similarities = []
        for i in range(len(word_sets)):
            for j in range(i + 1, len(word_sets)):
                intersection = len(word_sets[i] & word_sets[j])
                union = len(word_sets[i] | word_sets[j])
                similarities.append(intersection / max(union, 1))
        
        return sum(similarities) / max(len(similarities), 1)
