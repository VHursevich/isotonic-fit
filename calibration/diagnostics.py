from bisect import bisect_right
from math import sqrt


def wilson(events, total):
    if not 0 <= events <= total or total <= 0:
        raise ValueError("bad support")
    z = 1.959963984540054
    p = events / total
    denom = 1 + z * z / total
    center = p + z * z / (2 * total)
    half = z * sqrt((p * (1 - p) + z * z / (4 * total)) / total)
    return max(0, (center - half) / denom), min(1, (center + half) / denom)


def diagnostic(rows, bins=10):
    if not 2 <= bins <= 100:
        raise ValueError("use 2 to 100 bins")
    data = [[0, 0, 0.0] for _ in range(bins)]
    edges = [i / bins for i in range(1, bins)]
    brier = 0
    for p, y, count in rows:
        if not 0 <= p <= 1 or y not in (0, 1) or type(count) is not int or count < 1:
            raise ValueError("expected probabilities and binary labels")
        b = data[bisect_right(edges, p)]
        b[0] += count
        b[1] += y * count
        b[2] += p * count
        brier += count * (p - y) ** 2
    total = sum(b[0] for b in data)
    if not total:
        raise ValueError("empty evaluation")
    points = []
    for i, (n, events, expected) in enumerate(data):
        if n:
            low, high = wilson(events, n)
            points.append(
                dict(
                    bin=i,
                    n=n,
                    mean=expected / n,
                    observed=events / n,
                    low=low,
                    high=high,
                )
            )
    return dict(
        n=total,
        brier=brier / total,
        ece=sum(abs(s - y) for n, y, s in data) / total,
        points=points,
    )


def compare(model, rows, bins=10):
    rows = list(rows)
    return dict(
        before=diagnostic(rows, bins),
        after=diagnostic(((model(x), y, n) for x, y, n in rows), bins),
        outside=sum(n for x, y, n in rows if model.extrapolates(x)),
    )


def figure(report):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="450" viewBox="0 0 810 450" role="img" aria-label="Reliability before and after calibration">',
        '<rect width="810" height="450" fill="#ffffff"/>',
        '<g font-family="sans-serif" fill="#22292d">',
    ]
    for offset, key, color in [(54, "before", "#99541f"), (456, "after", "#076654")]:
        stats = report[key]
        parts.append(f'<g transform="translate({offset},58)">')
        parts.append(
            f'<text font-size="21" y="-25">{key.title()} · Brier {stats["brier"]:.4f}</text>'
        )
        for t in (0, 80, 160, 240, 320):
            parts.append(f'<path d="M{t} 0v320 M0 {t}h320" stroke="#dededc"/>')
            parts.append(
                f'<text x="{t}" y="341" text-anchor="middle" font-size="13">{t / 320:g}</text>'
            )
            parts.append(
                f'<text x="-9" y="{324 - t}" text-anchor="end" font-size="13">{t / 320:g}</text>'
            )
        parts.append('<path d="M0 320L320 0" stroke="#4a5357" stroke-dasharray="5 6"/>')
        for p in stats["points"]:
            x = 320 * p["mean"]
            y = 320 * (1 - p["observed"])
            radius = 3 + 12 * sqrt(p["n"] / stats["n"])
            parts.append(
                f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{320 * (1 - p["low"]):.2f}" y2="{320 * (1 - p["high"]):.2f}" stroke="{color}" stroke-width="2"/>'
            )
            parts.append(
                f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{color}"><title>{p["n"]} outcomes</title></circle>'
            )
        parts.append("</g>")
    parts.append(
        '<text x="405" y="431" text-anchor="middle" font-size="16">Mean forecast →    /    Observed fraction ↑    /    95% Wilson intervals</text></g></svg>'
    )
    return "\n".join(parts) + "\n"
