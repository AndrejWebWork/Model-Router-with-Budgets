"""Benchmark Suite - Evaluate Router Performance"""
from typing import List, Dict
from model_router import ModelRouter


class RouterBenchmark:
    def __init__(self, router: ModelRouter):
        self.router = router
        
    def run_benchmark(self, test_cases: List[Dict]) -> Dict:
        results = {
            'cost_savings': [],
            'latency': [],
            'quality': [],
            'budget_violations': 0,
            'routing_decisions': {},
        }
        
        for case in test_cases:
            prompt = case['prompt']
            
            response = self.router.generate(prompt, budget_name="default")
            
            results['cost_savings'].append(response.cost)
            results['latency'].append(response.latency_ms)
            results['quality'].append(response.quality_score)
            
            model = response.model_used
            results['routing_decisions'][model] = results['routing_decisions'].get(model, 0) + 1
            
            if response.budget_remaining < 0:
                results['budget_violations'] += 1
        
        results['avg_cost'] = sum(results['cost_savings']) / len(results['cost_savings'])
        results['avg_latency'] = sum(results['latency']) / len(results['latency'])
        results['avg_quality'] = sum(results['quality']) / len(results['quality'])
        results['total_requests'] = len(test_cases)
        
        return results
    
    def compare_baseline(self, test_cases: List[Dict], baseline_model: str = "large_quality") -> Dict:
        router_cost = 0.0
        baseline_cost = 0.0
        
        for case in test_cases:
            response = self.router.generate(case['prompt'])
            router_cost += response.cost
            
            baseline_result = self.router.model_adapter.generate(baseline_model, case['prompt'])
            baseline_cost += baseline_result.actual_cost
        
        savings_pct = ((baseline_cost - router_cost) / baseline_cost) * 100 if baseline_cost > 0 else 0
        
        return {
            'router_cost': router_cost,
            'baseline_cost': baseline_cost,
            'savings_percent': savings_pct,
            'cost_reduction': baseline_cost - router_cost
        }


TEST_CASES = [
    {'prompt': 'What is 2+2?', 'complexity': 'simple'},
    {'prompt': 'Explain quantum entanglement in detail', 'complexity': 'complex'},
    {'prompt': 'List 3 colors', 'complexity': 'simple'},
    {'prompt': 'Write a function to implement binary search', 'complexity': 'medium'},
    {'prompt': 'Compare utilitarianism vs deontology', 'complexity': 'complex'},
]


if __name__ == "__main__":
    router = ModelRouter()
    benchmark = RouterBenchmark(router)
    
    print("Running benchmark...")
    results = benchmark.run_benchmark(TEST_CASES)
    
    print("\n=== BENCHMARK RESULTS ===")
    print(f"Total Requests: {results['total_requests']}")
    print(f"Avg Cost: {results['avg_cost']:.4f}")
    print(f"Avg Latency: {results['avg_latency']:.1f}ms")
    print(f"Avg Quality: {results['avg_quality']:.1f}/100")
    print(f"Budget Violations: {results['budget_violations']}")
    print(f"Routing Decisions: {results['routing_decisions']}")
    
    print("\n=== BASELINE COMPARISON ===")
    comparison = benchmark.compare_baseline(TEST_CASES)
    print(f"Router Cost: {comparison['router_cost']:.4f}")
    print(f"Baseline Cost: {comparison['baseline_cost']:.4f}")
    print(f"Savings: {comparison['savings_percent']:.1f}%")
