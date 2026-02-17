"""Example Usage - Model Router with Budgets"""
from model_router import ModelRouter


def main():
    print("Initializing Model Router...")
    router = ModelRouter(config_path="config.yaml")
    
    print("\n=== Example 1: Simple Query ===")
    response1 = router.generate(
        prompt="What is the capital of France?",
        budget_name="default"
    )
    print(f"Response: {response1.response}")
    print(f"Model: {response1.model_used}")
    print(f"Cost: {response1.cost:.4f}")
    print(f"Latency: {response1.latency_ms:.1f}ms")
    print(f"Quality: {response1.quality_score:.1f}/100")
    print(f"Budget Remaining: {response1.budget_remaining:.4f}")
    
    print("\n=== Example 2: Complex Query ===")
    response2 = router.generate(
        prompt="Explain the philosophical implications of artificial consciousness.",
        budget_name="quality_focused"
    )
    print(f"Response: {response2.response[:200]}...")
    print(f"Model: {response2.model_used}")
    print(f"Cost: {response2.cost:.4f}")
    print(f"Routing: {response2.routing_reason}")
    
    print("\n=== Example 3: Strict Budget ===")
    response3 = router.generate(
        prompt="Write a short poem about AI",
        budget_name="strict"
    )
    print(f"Response: {response3.response}")
    print(f"Model: {response3.model_used}")
    print(f"Cost: {response3.cost:.4f}")
    
    print("\n=== System Statistics ===")
    stats = router.get_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    router.export_metrics("metrics.json")
    print("\nMetrics exported to metrics.json")


if __name__ == "__main__":
    main()
