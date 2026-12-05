"""Small, dependency-free statistics used by the gate and the reports."""
from __future__ import annotations

import math
import random
from typing import Callable, Sequence


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n. Unlike the normal approximation it behaves at 0, 1 and small n."""
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else float("nan")


def percentile(xs: Sequence[float], q: float) -> float:
    if not xs:
        return float("nan")
    s = sorted(xs)
    pos = (len(s) - 1) * q
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def bootstrap_ci(values: Sequence[float], stat: Callable[[Sequence[float]], float] = mean,
                 B: int = 2000, alpha: float = 0.05, seed: int = 0) -> tuple[float, float]:
    """Percentile bootstrap CI for `stat` over items (resampling items, not attempts)."""
    if not values:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    n = len(values)
    stats = sorted(stat([values[rng.randrange(n)] for _ in range(n)]) for _ in range(B))
    return (stats[int((alpha / 2) * B)], stats[min(B - 1, int((1 - alpha / 2) * B))])


def paired_bootstrap_diff(a: Sequence[float], b: Sequence[float], B: int = 2000, alpha: float = 0.05, seed: int = 0) -> tuple[float, float, float]:
    """Mean of (a - b) over matched items with a percentile bootstrap CI. If the CI excludes 0 the runs differ beyond item sampling noise."""
    if len(a) != len(b):
        raise ValueError("paired samples must have equal length")
    d = [x - y for x, y in zip(a, b)]
    lo, hi = bootstrap_ci(d, mean, B, alpha, seed)
    return (mean(d), lo, hi)


def cohen_kappa(a: Sequence, b: Sequence) -> float:
    """Cohen's kappa for two raters over categorical labels. 1 = perfect, 0 = chance level."""
    if len(a) != len(b) or not a:
        raise ValueError("need two equal-length, non-empty label lists")
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    cats = set(a) | set(b)
    pe = sum((sum(x == c for x in a) / n) * (sum(y == c for y in b) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def pass_at_k(successes_per_item: Sequence[Sequence[bool]]) -> float:
    """Fraction of items where at least one of the k attempts succeeded."""
    return mean([1.0 if any(s) else 0.0 for s in successes_per_item])


def pass_hat_k(successes_per_item: Sequence[Sequence[bool]]) -> float:
    """Fraction of items where ALL k attempts succeeded (consistency). The right number when users need it to work every time."""
    return mean([1.0 if all(s) else 0.0 for s in successes_per_item])


def confusion(truth: Sequence[bool], pred: Sequence[bool]) -> dict:
    tp = sum(t and p for t, p in zip(truth, pred))
    tn = sum((not t) and (not p) for t, p in zip(truth, pred))
    fp = sum((not t) and p for t, p in zip(truth, pred))
    fn = sum(t and (not p) for t, p in zip(truth, pred))
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}
