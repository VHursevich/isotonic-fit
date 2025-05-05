from bisect import bisect_right
from itertools import groupby
from math import isfinite


def fit(pairs):
    blocks = []
    for score, rows in groupby(sorted(pairs), key=lambda p: p[0]):
        outcomes = [v for _, v in rows]
        if not isfinite(score) or any(v not in (0, 1) for v in outcomes):
            raise ValueError("expected finite scores and binary outcomes")
        blocks.append((score, sum(outcomes), len(outcomes)))
        while len(blocks) > 1:
            a, b = blocks[-2:]
            if a[1] * b[2] <= b[1] * a[2]:
                break
            blocks[-2:] = [(a[0], a[1] + b[1], a[2] + b[2])]
    if not blocks:
        raise ValueError("empty calibration data")
    starts = [b[0] for b in blocks]

    def predict(x):
        if not isfinite(x):
            raise ValueError("invalid score")
        _, positive, n = blocks[max(0, bisect_right(starts, x) - 1)]
        return positive / n

    return predict
