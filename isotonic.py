"""Weighted pool-adjacent-violators regression for binary outcomes."""

from bisect import bisect_right
from dataclasses import dataclass, asdict
from itertools import groupby
from math import isfinite
import json
from pathlib import Path


@dataclass(frozen=True)
class Block:
    start: float
    end: float
    events: int
    count: int

    @property
    def rate(self):
        return self.events / self.count


class Curve:
    def __init__(self, blocks):
        self.blocks = tuple(blocks)
        if not self.blocks:
            raise ValueError("empty calibration data")
        prev = None
        for b in self.blocks:
            if (
                type(b.count) is not int
                or type(b.events) is not int
                or b.count < 1
                or not 0 <= b.events <= b.count
            ):
                raise ValueError("bad event counts")
            if (
                any(
                    type(x) not in (float, int) or not isfinite(x)
                    for x in (b.start, b.end)
                )
                or b.end < b.start
            ):
                raise ValueError("invalid score range")
            if prev and (
                prev.end >= b.start or prev.events * b.count > b.events * prev.count
            ):
                raise ValueError("overlapping or decreasing blocks")
            prev = b
        self.starts = tuple(b.start for b in self.blocks)

    def block(self, x):
        if not isfinite(x):
            raise ValueError("invalid score")
        return self.blocks[max(0, bisect_right(self.starts, x) - 1)]

    def __call__(self, x):
        return self.block(x).rate

    def extrapolates(self, x):
        return x < self.starts[0] or x > self.blocks[-1].end

    def save(self, path):
        Path(path).write_text(
            json.dumps(
                {"format": "pav/1", "blocks": [asdict(b) for b in self.blocks]},
                indent=2,
            )
            + "\n"
        )

    @classmethod
    def read(cls, path):
        info = json.loads(Path(path).read_text())
        if (
            not isinstance(info, dict)
            or info.get("format") != "pav/1"
            or not isinstance(info.get("blocks"), list)
        ):
            raise ValueError("invalid curve file")
        try:
            return cls(Block(**b) for b in info["blocks"])
        except TypeError as e:
            raise ValueError("invalid block schema") from e


def weighted(records):
    data = list(records)
    for x, y, n in data:
        if not isfinite(x) or y not in (0, 1) or type(n) is not int or n < 1:
            raise ValueError(
                "expected finite score, binary outcome and positive integer count"
            )
    blocks = []
    for score, rows in groupby(sorted(data), key=lambda p: p[0]):
        count = events = 0
        for _, y, n in rows:
            count += n
            events += int(y) * n
        blocks.append(Block(score, score, events, count))
        while len(blocks) > 1:
            a, b = blocks[-2:]
            if a.events * b.count < b.events * a.count:
                break
            blocks[-2:] = [
                Block(a.start, b.end, a.events + b.events, a.count + b.count)
            ]
    return Curve(blocks)


def fit(pairs):
    return weighted((s, y, 1) for s, y in pairs)
