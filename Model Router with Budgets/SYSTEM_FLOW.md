# System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER REQUEST                                 │
│                    "Explain quantum computing"                       │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SECURITY VALIDATION                               │
│  • Prompt injection check  • Length validation  • Rate limiting     │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   COMPLEXITY ANALYZER                                │
│  Input: "Explain quantum computing"                                 │
│  Output: {                                                           │
│    complexity_score: 180,                                            │
│    task_type: "reasoning",                                           │
│    estimated_tokens: 250                                             │
│  }                                                                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      ROUTER CORE                                     │
│  1. Get feasible candidates (budget check)                           │
│     ✓ small_fast (cost: 0.025, latency: 50ms)                      │
│     ✓ medium_balanced (cost: 0.25, latency: 200ms)                 │
│     ✓ large_quality (cost: 1.25, latency: 500ms)                   │
│                                                                      │
│  2. Apply routing strategy (learned)                                 │
│     Complexity: 180 → Predicted tier: 2                             │
│     Selected: medium_balanced                                        │
│                                                                      │
│  3. Build fallback chain                                             │
│     [medium_balanced, large_quality, small_fast]                    │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   CASCADED ROUTER (Optional)                         │
│  Stage 1: Try small_fast first                                      │
│    → Response: "Quantum computing uses qubits..."                   │
│    → Quality: 55/100 (below threshold)                              │
│                                                                      │
│  Stage 2: Escalate to medium_balanced                                │
│    → Response: "Quantum computing leverages superposition..."       │
│    → Quality: 85/100 (above threshold) ✓                            │
│    → Early exit: No need for large model                            │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     MODEL ADAPTER                                    │
│  Model: mistralai/Mistral-7B-v0.1                                   │
│  • Load model (lazy)                                                 │
│  • Tokenize input                                                    │
│  • Generate response                                                 │
│  • Track resources (CPU, memory, tokens)                             │
│  Output: InferenceResult {                                           │
│    response: "Quantum computing leverages...",                       │
│    actual_cost: 0.23,                                                │
│    actual_latency_ms: 187,                                           │
│    tokens_used: 230                                                  │
│  }                                                                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   QUALITY ESTIMATOR                                  │
│  • Length ratio: 3.2 (appropriate)                                   │
│  • Unique ratio: 0.78 (low repetition)                               │
│  • Sentence structure: Good                                          │
│  • Completeness: Yes                                                 │
│  • Uncertainty markers: 0                                            │
│  Quality Score: 85/100                                               │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    BUDGET MANAGER                                    │
│  • Record usage: 0.23 cost units                                     │
│  • Update daily total: 0.45 / 1.0                                    │
│  • Remaining budget: 0.55                                            │
│  • Violations: 0 ✓                                                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    METRICS LOGGER                                    │
│  Log: {                                                              │
│    timestamp: 1735689600,                                            │
│    model: "medium_balanced",                                         │
│    cost: 0.23,                                                       │
│    latency: 187,                                                     │
│    quality: 85,                                                      │
│    complexity: 180                                                   │
│  }                                                                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      RESPONSE TO USER                                │
│  {                                                                   │
│    response: "Quantum computing leverages...",                       │
│    model_used: "medium_balanced",                                    │
│    cost: 0.23,                                                       │
│    latency_ms: 187,                                                  │
│    quality_score: 85,                                                │
│    routing_reason: "Strategy: learned, Complexity: 180.0",          │
│    budget_remaining: 0.55                                            │
│  }                                                                   │
└─────────────────────────────────────────────────────────────────────┘
```

## Key Decision Points

1. **Security Gate**: Reject malicious inputs
2. **Complexity Analysis**: Understand task difficulty
3. **Budget Check**: Only consider affordable models
4. **Routing Strategy**: Select optimal model
5. **Cascading**: Try cheap first, escalate if needed
6. **Quality Check**: Validate output quality
7. **Budget Recording**: Track usage, prevent violations
8. **Metrics Logging**: Learn from every request

## Cost Savings Example

**Without Router** (always use large model):
- Cost: 1.25 per request
- Latency: 500ms

**With Router** (intelligent selection):
- Cost: 0.23 per request (82% savings)
- Latency: 187ms (63% faster)
- Quality: 85/100 (sufficient for task)

## Budget Enforcement

```
Daily Budget: 1.0
├─ Request 1: 0.23 (remaining: 0.77) ✓
├─ Request 2: 0.22 (remaining: 0.55) ✓
├─ Request 3: 0.30 (remaining: 0.25) ✓
├─ Request 4: 0.15 (remaining: 0.10) ✓
└─ Request 5: 0.50 (would exceed) ✗ REJECTED
```

Zero violations guaranteed.
