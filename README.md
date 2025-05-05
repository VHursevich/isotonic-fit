# Isotonic calibration

Four score groups have observed rates of 0%, 80%, 20% and 100%. A higher score should never predict a lower rate. Pooling the middle two groups gives a flat stretch at 50% when their weights match.

```python
from isotonic import fit

curve = fit([(1, 0), (2, 1), (3, 0), (4, 1)])
print(curve(2.4))  # 0.5
```

Pass finite (score, binary outcome) pairs from a separate calibration set. Tied scores share one estimate. Predictions use a right-continuous step function, clamped outside the sample range. Run `python3 -m unittest` for uneven block sizes and boundary cases.
