"""Metrics with error bars."""

from __future__ import annotations

import numpy as np


def first_hit(relevant: list[bool]) -> int | None:
    """Rank of the first relevant result, counted from 1."""
    return next((i for i, hit in enumerate(relevant, 1) if hit), None)


def recall_at(rank: int | None, k: int) -> float:
    return float(rank is not None and rank <= k)


def reciprocal(rank: int | None) -> float:
    return 1 / rank if rank else 0.0


def interval(values: list[float], seed: int = 0, rounds: int = 2000) -> tuple[float, float]:
    """95 percent bootstrap interval of the mean."""
    x = np.array(values, float)
    picks = np.random.default_rng(seed).integers(0, len(x), (rounds, len(x)))
    low, high = np.percentile(x[picks].mean(1), [2.5, 97.5])
    return float(low), float(high)
