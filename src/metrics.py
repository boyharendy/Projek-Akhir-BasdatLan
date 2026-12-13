"""Pure statistical helpers for benchmark latency and multi-run aggregation."""

from __future__ import annotations

from typing import Sequence

import numpy as np


def compute_latency_stats(latencies_ms: Sequence[float]) -> dict[str, float]:
    """Compute latency summary statistics in milliseconds without mutating input."""
    if not latencies_ms:
        raise ValueError("latencies_ms must not be empty")

    arr = np.array(latencies_ms, dtype=np.float64, copy=True)
    return {
        "count": float(arr.size),
        "mean_ms": float(np.mean(arr)),
        "std_ms": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
        "min_ms": float(np.min(arr)),
        "p50_ms": float(np.percentile(arr, 50)),
        "p95_ms": float(np.percentile(arr, 95)),
        "p99_ms": float(np.percentile(arr, 99)),
        "max_ms": float(np.max(arr)),
    }


def aggregate_metric_values(values: Sequence[float]) -> dict[str, float]:
    """Aggregate repeated experiment values into mean, sample std, min, and max."""
    if not values:
        raise ValueError("values must not be empty")

    arr = np.array(values, dtype=np.float64, copy=True)
    return {
        "runs": int(arr.size),
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }


def format_id_number(value: float, decimals: int = 0) -> str:
    """Format a numeric value using Indonesian separators ('.' thousands, ',' decimal)."""
    if decimals < 0:
        raise ValueError("decimals must be >= 0")
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")
