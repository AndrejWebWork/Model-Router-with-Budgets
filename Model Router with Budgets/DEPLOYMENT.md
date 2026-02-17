# Deployment Guide - 100% Free Options

## Option 1: Local Deployment

```bash
# Install
pip install -r requirements.txt

# Run
python example.py
```

## Option 2: Docker

```bash
# Build
docker build -t model-router .

# Run
docker run model-router
```

## Option 3: Free Cloud (Google Colab)

```python
!git clone <repo>
!pip install -r requirements.txt
!python example.py
```

## Option 4: Edge Device (Raspberry Pi)

```bash
# Use smaller models only
# Edit config.yaml to use phi-2 only
python example.py
```

## Hardware Requirements

- **Minimum**: 4GB RAM, 2 CPU cores
- **Recommended**: 8GB RAM, 4 CPU cores
- **GPU**: Optional (speeds up inference)

## Configuration

Edit `config.yaml` to:
- Add/remove models
- Adjust budgets
- Change routing strategy

## Monitoring

```python
router.export_metrics("metrics.json")
stats = router.get_stats()
```

## Production Checklist

- [ ] Set appropriate budgets
- [ ] Enable rate limiting
- [ ] Configure logging
- [ ] Test with real workload
- [ ] Monitor resource usage
- [ ] Set up alerts for budget violations
