# API Reference

## ModelRouter

Main orchestrator class for intelligent model routing.

### Constructor

```python
ModelRouter(config_path: str = "config.yaml")
```

**Parameters:**
- `config_path`: Path to YAML configuration file

**Example:**
```python
router = ModelRouter("config.yaml")
```

### Methods

#### generate()

```python
generate(
    prompt: str,
    budget_name: str = "default",
    use_cascading: bool = True,
    max_tokens: int = 512
) -> RouterResponse
```

Generate response with intelligent routing.

**Parameters:**
- `prompt`: Input text
- `budget_name`: Budget profile to use
- `use_cascading`: Enable two-stage routing
- `max_tokens`: Maximum output tokens

**Returns:** `RouterResponse` object

**Example:**
```python
response = router.generate(
    prompt="Explain AI",
    budget_name="default",
    use_cascading=True
)
```

#### get_stats()

```python
get_stats() -> Dict
```

Get system statistics.

**Returns:** Dictionary with metrics

**Example:**
```python
stats = router.get_stats()
print(stats['total_cost'])
```

#### export_metrics()

```python
export_metrics(filepath: str = "metrics.json")
```

Export metrics to JSON file.

**Parameters:**
- `filepath`: Output file path

**Example:**
```python
router.export_metrics("my_metrics.json")
```

---

## RouterResponse

Response object returned by `generate()`.

### Attributes

- `response` (str): Generated text
- `model_used` (str): Model name
- `cost` (float): Actual cost
- `latency_ms` (float): Latency in milliseconds
- `quality_score` (float): Quality score (0-100)
- `routing_reason` (str): Explanation of routing decision
- `budget_remaining` (float): Remaining daily budget

**Example:**
```python
print(f"Response: {response.response}")
print(f"Model: {response.model_used}")
print(f"Cost: {response.cost:.4f}")
```

---

## BudgetManager

Hard budget enforcement.

### Constructor

```python
BudgetManager(budget_config: Dict)
```

### Methods

#### check_request_feasible()

```python
check_request_feasible(
    model_cost: float,
    model_latency: float,
    model_quality: int,
    budget_name: str = "default"
) -> bool
```

Check if request satisfies budget constraints.

#### record_usage()

```python
record_usage(cost: float, budget_name: str = "default")
```

Record actual usage after execution.

#### get_remaining_budget()

```python
get_remaining_budget(budget_name: str = "default") -> float
```

Get remaining daily budget.

---

## RouterCore

Intelligent routing logic.

### Methods

#### route()

```python
route(
    complexity_features: Dict,
    budget_manager: BudgetManager,
    budget_name: str = "default"
) -> RoutingDecision
```

Select optimal model under constraints.

#### train_policy()

```python
train_policy(training_data: List[Tuple[Dict, str, float]])
```

Train learned routing policy.

**Parameters:**
- `training_data`: List of (features, model, quality) tuples

**Example:**
```python
training_data = [
    ({'complexity_score': 50, ...}, 'small_fast', 75.0),
    ({'complexity_score': 200, ...}, 'large_quality', 90.0),
]
router.router_core.train_policy(training_data)
```

---

## ComplexityAnalyzer

Task complexity estimation.

### Methods

#### analyze()

```python
analyze(prompt: str) -> Dict[str, float]
```

Analyze task complexity.

**Returns:**
```python
{
    'complexity_score': float,
    'length': int,
    'word_count': int,
    'unique_ratio': float,
    'task_type': str,
    'reasoning_indicators': int,
}
```

#### estimate_tokens()

```python
estimate_tokens(
    prompt: str,
    response_length_multiplier: float = 1.5
) -> int
```

Estimate total token count.

---

## QualityEstimator

Output quality assessment.

### Methods

#### estimate()

```python
estimate(
    prompt: str,
    response: str,
    model_tier: int
) -> Dict[str, float]
```

Estimate response quality.

**Returns:**
```python
{
    'quality_score': float,  # 0-100
    'length_ratio': float,
    'unique_ratio': float,
    'confidence': str,  # 'high', 'medium', 'low'
}
```

#### self_consistency_check()

```python
self_consistency_check(responses: List[str]) -> float
```

Check consistency across multiple responses.

---

## ModelAdapter

Unified model interface.

### Methods

#### generate()

```python
generate(
    model_name: str,
    prompt: str,
    max_tokens: int = 512,
    temperature: float = 0.7
) -> InferenceResult
```

Generate response from specific model.

#### unload_model()

```python
unload_model(model_name: str)
```

Free memory by unloading model.

---

## SecurityValidator

Input validation and sanitization.

### Methods

#### validate_prompt()

```python
validate_prompt(prompt: str) -> Tuple[bool, Optional[str]]
```

Validate prompt for security issues.

**Returns:** (is_valid, error_message)

#### sanitize_response()

```python
sanitize_response(response: str) -> str
```

Remove harmful content from response.

---

## RateLimiter

Request rate limiting.

### Constructor

```python
RateLimiter(max_requests_per_minute: int = 60)
```

### Methods

#### check_rate_limit()

```python
check_rate_limit() -> Tuple[bool, Optional[str]]
```

Check if request is within rate limit.

---

## Configuration Format

### config.yaml Structure

```yaml
models:
  model_name:
    name: "org/model-id"
    type: "causal_lm"
    cost_per_token: float
    avg_latency_ms: float
    quality_tier: int (1-3)
    max_context: int

budgets:
  budget_name:
    max_cost_per_request: float
    max_latency_ms: float
    min_quality_tier: int
    daily_cost_limit: float

routing:
  strategy: "rule_based" | "learned" | "hybrid"
  complexity_threshold_simple: float
  complexity_threshold_medium: float
  enable_cascading: bool
  enable_early_exit: bool
  fallback_model: str
```

---

## Error Handling

All methods handle errors gracefully:

- Invalid inputs → Validation error
- Budget exceeded → Request rejected
- Model crash → Fallback model used
- Timeout → Partial response returned

**Example:**
```python
try:
    response = router.generate(prompt)
except Exception as e:
    print(f"Error: {e}")
    # System will use fallback
```

---

## Best Practices

1. **Initialize once**: Create `ModelRouter` once, reuse many times
2. **Choose budget wisely**: Use "strict" for cost, "quality_focused" for accuracy
3. **Enable cascading**: Saves cost on simple tasks
4. **Monitor metrics**: Export and analyze regularly
5. **Train policy**: Use historical data to improve routing

---

## Performance Tips

1. **Lazy loading**: Models load on first use
2. **Batch requests**: Process multiple prompts together
3. **Unload models**: Free memory when not needed
4. **Use mock mode**: Test without downloading models
5. **Adjust thresholds**: Tune complexity thresholds for your workload

---

## Complete Example

```python
from model_router import ModelRouter

# Initialize
router = ModelRouter("config.yaml")

# Generate with different budgets
responses = []
for prompt in prompts:
    response = router.generate(
        prompt=prompt,
        budget_name="default",
        use_cascading=True,
        max_tokens=512
    )
    responses.append(response)
    
    print(f"Model: {response.model_used}")
    print(f"Cost: {response.cost:.4f}")
    print(f"Quality: {response.quality_score:.1f}/100")
    print(f"Budget remaining: {response.budget_remaining:.4f}")

# Export metrics
router.export_metrics("metrics.json")

# Get statistics
stats = router.get_stats()
print(f"Total requests: {stats['total_requests']}")
print(f"Total cost: {stats['total_cost']:.4f}")
print(f"Avg quality: {stats['avg_quality']:.1f}")
```

---

## Version Information

- **Version**: 1.0.0
- **License**: MIT
- **Python**: 3.8+
- **Dependencies**: See `requirements.txt`
