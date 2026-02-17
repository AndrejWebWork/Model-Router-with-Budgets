# System Architecture - Technical Deep Dive

## Core Components

### 1. Budget Manager
**Purpose**: Hard constraint enforcement
**Guarantees**: Zero budget violations
**Features**:
- Per-request limits
- Daily budget tracking
- Thread-safe operations
- Automatic reset

### 2. Router Core
**Purpose**: Intelligent model selection
**Strategies**:
- Rule-based (complexity thresholds)
- Learned (Random Forest classifier)
- Hybrid (combines both)

**Decision Process**:
1. Get feasible candidates (budget check)
2. Apply routing strategy
3. Build fallback chain
4. Return decision with explanation

### 3. Model Adapter
**Purpose**: Unified interface for heterogeneous models
**Features**:
- Lazy loading
- Resource tracking
- Error handling
- Mock mode for testing

### 4. Complexity Analyzer
**Purpose**: Task complexity estimation
**Features**:
- Linguistic analysis
- Task type detection
- Token estimation
- Zero external dependencies

### 5. Quality Estimator
**Purpose**: Output quality assessment
**Metrics**:
- Length appropriateness
- Coherence (sentence structure)
- Repetition detection
- Completeness check
- Confidence heuristics

### 6. Cascaded Router
**Purpose**: Multi-step routing with early exit
**Strategy**:
1. Try cheap model first
2. Estimate quality
3. Early exit if sufficient
4. Escalate to better model if needed

## Data Flow

```
User Request
    ↓
Security Validation
    ↓
Complexity Analysis
    ↓
Router Core (Budget Check)
    ↓
Model Selection
    ↓
Model Adapter (Inference)
    ↓
Quality Estimation
    ↓
Budget Recording
    ↓
Response + Metrics
```

## Design Principles

1. **Fail-Safe**: Never exceed budgets
2. **Transparent**: Every decision is explainable
3. **Modular**: Easy to extend/replace components
4. **Free**: Zero paid dependencies
5. **Production-Ready**: Error handling, logging, monitoring

## Performance Optimizations

- Lazy model loading
- Request batching (future)
- Model caching
- Feature caching
- Efficient token counting

## Security Layers

1. Input validation
2. Prompt injection detection
3. Rate limiting
4. Response sanitization
5. Resource limits

## Extensibility Points

- Add new models (edit config.yaml)
- Custom routing strategies (extend RouterCore)
- New quality metrics (extend QualityEstimator)
- Custom budget policies (extend BudgetManager)
