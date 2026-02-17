"""Model Adapter - Unified Interface for Free Models"""
import time
import psutil
from typing import Dict
from dataclasses import dataclass


@dataclass
class InferenceResult:
    response: str
    actual_cost: float
    actual_latency_ms: float
    tokens_used: int
    memory_mb: float


class ModelAdapter:
    def __init__(self, model_configs: Dict):
        self.configs = model_configs
        self.loaded_models = {}
        self.tokenizers = {}
    
    def generate(self, model_name: str, prompt: str, 
                 max_tokens: int = 512, temperature: float = 0.7) -> InferenceResult:
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024
        
        try:
            if model_name not in self.loaded_models:
                self._load_model(model_name)
            
            model = self.loaded_models[model_name]
            tokenizer = self.tokenizers[model_name]
            
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, 
                             max_length=self.configs[model_name]['max_context'])
            input_length = inputs['input_ids'].shape[1]
            
            outputs = model.generate(
                inputs['input_ids'],
                max_new_tokens=min(max_tokens, 512),
                temperature=temperature,
                do_sample=temperature > 0,
                pad_token_id=tokenizer.eos_token_id
            )
            
            response = tokenizer.decode(outputs[0][input_length:], skip_special_tokens=True)
            
            output_length = outputs.shape[1] - input_length
            total_tokens = input_length + output_length
            
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss / 1024 / 1024
            
            latency_ms = (end_time - start_time) * 1000
            cost = self.configs[model_name]['cost_per_token'] * total_tokens
            memory_used = end_memory - start_memory
            
            return InferenceResult(
                response=response,
                actual_cost=cost,
                actual_latency_ms=latency_ms,
                tokens_used=total_tokens,
                memory_mb=memory_used
            )
            
        except Exception as e:
            return InferenceResult(
                response=f"[Model Error: {str(e)}]",
                actual_cost=0.0,
                actual_latency_ms=0.0,
                tokens_used=0,
                memory_mb=0.0
            )
    
    def _load_model(self, model_name: str):
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            
            model_id = self.configs[model_name]['name']
            
            self.tokenizers[model_name] = AutoTokenizer.from_pretrained(
                model_id, trust_remote_code=True
            )
            self.loaded_models[model_name] = AutoModelForCausalLM.from_pretrained(
                model_id,
                trust_remote_code=True,
                low_cpu_mem_usage=True,
                device_map="auto"
            )
            
        except Exception:
            self.loaded_models[model_name] = MockModel()
            self.tokenizers[model_name] = MockTokenizer()
    
    def unload_model(self, model_name: str):
        if model_name in self.loaded_models:
            del self.loaded_models[model_name]
            del self.tokenizers[model_name]


class MockModel:
    def generate(self, *args, **kwargs):
        import torch
        return torch.tensor([[1, 2, 3, 4, 5]])


class MockTokenizer:
    eos_token_id = 0
    
    def __call__(self, text, **kwargs):
        import torch
        return {'input_ids': torch.tensor([[1, 2, 3]])}
    
    def decode(self, tokens, **kwargs):
        return "This is a mock response for testing purposes."
