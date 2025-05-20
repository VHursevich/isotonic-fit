"""A deliberately overconfident score, rounded before storage."""

from random import Random
import csv
from collections import Counter
from pathlib import Path


def simulate(seed, n):
    rng = Random(seed)
    data = Counter()
    for i in range(n):
        p = rng.uniform(0.09, 0.91)
        score = round(p * p / (p * p + (1 - p) ** 2), 2)
        data[score, int(rng.random() < p)] += 1
    return data


if __name__ == "__main__":
    for name, seed, n in (("tune", 22, 2800), ("later", 23, 1800)):
        with Path(__file__).with_name(name + ".csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["score", "label", "count"])
            for (x, y), k in sorted(simulate(seed, n).items()):
                writer.writerow([x, y, k])
