"""Complexity Analyzer - Free Task Complexity Estimation"""
import re
from typing import Dict


class ComplexityAnalyzer:
    def analyze(self, prompt: str) -> Dict[str, float]:
        length = len(prompt)
        word_count = len(prompt.split())
        
        words = prompt.lower().split()
        unique_ratio = len(set(words)) / max(word_count, 1)
        
        sentence_count = max(len(re.split(r'[.!?]+', prompt)), 1)
        avg_sentence_length = word_count / sentence_count
        
        task_indicators = {
            'reasoning': r'\b(why|how|explain|analyze|compare|evaluate)\b',
            'creative': r'\b(write|create|generate|imagine|story)\b',
            'factual': r'\b(what|when|where|who|list|define)\b',
            'code': r'\b(function|class|code|implement|debug|algorithm)\b',
        }
        
        task_scores = {}
        for task, pattern in task_indicators.items():
            task_scores[task] = len(re.findall(pattern, prompt.lower(), re.IGNORECASE))
        
        dominant_task = max(task_scores, key=task_scores.get) if any(task_scores.values()) else 'general'
        
        complexity = (
            length * 0.1 +
            avg_sentence_length * 2 +
            (1 - unique_ratio) * 50 +
            task_scores.get('reasoning', 0) * 20 +
            task_scores.get('code', 0) * 15
        )
        
        return {
            'complexity_score': min(complexity, 1000),
            'length': length,
            'word_count': word_count,
            'unique_ratio': unique_ratio,
            'avg_sentence_length': avg_sentence_length,
            'task_type': dominant_task,
            'reasoning_indicators': task_scores.get('reasoning', 0),
            'creative_indicators': task_scores.get('creative', 0),
        }
    
    def estimate_tokens(self, prompt: str, response_length_multiplier: float = 1.5) -> int:
        word_count = len(prompt.split())
        input_tokens = int(word_count / 0.75)
        output_tokens = int(input_tokens * response_length_multiplier)
        return input_tokens + output_tokens
