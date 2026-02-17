# Quick Start Guide - 5 Minutes to Running

## Step 1: Install (30 seconds)

```bash
pip install torch transformers scikit-learn numpy psutil pyyaml
```

## Step 2: Run Example (1 minute)

```bash
python example.py
```

Expected output:
```
Initializing Model Router...

=== Example 1: Simple Query ===
Response: This is a mock response for testing purposes.
Model: small_fast
Cost: 0.0003
Latency: 12.5ms
Quality: 72.3/100
Budget Remaining: 0.9997

=== Example 2: Complex Query ===
Response: This is a mock response for testing purposes...
Model: medium_balanced
Cost: 0.0025
Routing: Strategy: learned, Complexity: 245.8

=== Example 3: Strict Budget ===
Response: This is a mock response for testing purposes.
Model: small_fast
Cost: 0.0002

=== System Statistics ===
total_requests: 3
total_cost: 0.003
avg_latency_ms: 15.2
avg_quality: 75.8

Metrics exported to metrics.json
```

## Step 3: Customize Configuration (2 minutes)

Edit `config.yaml`:

```yaml
# Add your own models
models:
  my_custom_model:
    name: "your-org/your-model"
    cost_per_token: 0.0002
    avg_latency_ms: 100
    quality_tier: 2
    max_context: 4096

# Adjust budgets
budgets:
  my_budget:
    max_cost_per_request: 0.05
    max_latency_ms: 2000
    min_quality_tier: 1
    daily_cost_limit: 5.0
```

## Step 4: Use in Your Code (1 minute)

```python
from model_router import ModelRouter

# Initialize once
router = ModelRouter()

# Use many times
response = router.generate(
    prompt="Your question here",
    budget_name="default",
    use_cascading=True
)

print(response.response)
print(f"Cost: {response.cost}, Quality: {response.quality_score}")
```

## Step 5: Run Benchmark (30 seconds)

```bash
python benchmark.py
```

See cost savings, latency improvements, and quality retention.

## Common Use Cases

### Use Case 1: Cost-Optimized Chatbot
```python
router = ModelRouter()

while True:
    user_input = input("You: ")
    response = router.generate(user_input, budget_name="strict")
    print(f"Bot: {response.response}")
```

### Use Case 2: Quality-Focused Analysis
```python
router = ModelRouter()

analysis = router.generate(
    prompt="Analyze this complex dataset...",
    budget_name="quality_focused",
    use_cascading=False  # Always use best model
)
```

### Use Case 3: Batch Processing
```python
router = ModelRouter()

for task in tasks:
    response = router.generate(task, budget_name="default")
    results.append(response)

# Export metrics
router.export_metrics("batch_metrics.json")
stats = router.get_stats()
print(f"Total cost: {stats['total_cost']}")
```

## Troubleshooting

### Issue: Models not downloading
**Solution**: System uses mock models by default for testing. To use real models, ensure you have internet connection and sufficient disk space.

### Issue: Out of memory
**Solution**: Use smaller models only. Edit `config.yaml` to remove large models.

### Issue: Budget violations
**Solution**: This should never happen! If it does, please report as a bug.

## Next Steps

1. ✅ Read `README.md` for full documentation
2. ✅ Check `ARCHITECTURE.md` for technical details
3. ✅ Review `WORLD_CLASS_SUMMARY.md` for complete overview
4. ✅ Explore `advanced_features.py` for meta-learning
5. ✅ Run `test_router.py` for unit tests

## Support

- Documentation: See `README.md`
- Examples: See `example.py`
- Benchmarks: See `benchmark.py`
- Architecture: See `ARCHITECTURE.md`

**You're ready to use the world's most advanced free model router!**
