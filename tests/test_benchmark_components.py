"""Unit tests for dataset generation and benchmark statistics (TDD)."""

from __future__ import annotations

import struct
import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.dataset import (
    CATEGORIES,
    EMBEDDING_DIM,
    FACULTIES,
    build_record,
    generate_dataset_batches,
)
from src.metrics import (
    aggregate_metric_values,
    compute_latency_stats,
    format_id_number,
)


def test_build_record_is_deterministic_and_valid() -> None:
    rec_a = build_record(42, seed=20261212)
    rec_b = build_record(42, seed=20261212)

    assert rec_a == rec_b
    assert rec_a["doc_id"] == "doc:000042"
    assert rec_a["faculty"] in FACULTIES
    assert rec_a["category"] in CATEGORIES
    assert 0.0 <= float(rec_a["relevance_score"]) <= 1.0
    assert 128 <= int(rec_a["token_count"]) <= 2048
    assert isinstance(rec_a["embedding"], bytes)
    assert len(rec_a["embedding"]) == EMBEDDING_DIM * 4

    vec = struct.unpack(f"<{EMBEDDING_DIM}f", rec_a["embedding"])
    norm_sq = sum(v * v for v in vec)
    assert pytest.approx(norm_sq, rel=1e-3) == 1.0


def test_generate_dataset_batches_exact_count_and_unique_keys() -> None:
    batches = list(generate_dataset_batches(total_records=250, batch_size=100, seed=20261212))
    assert [len(b) for b in batches] == [100, 100, 50]

    all_ids = [rec["doc_id"] for batch in batches for rec in batch]
    assert len(all_ids) == 250
    assert len(set(all_ids)) == 250


def test_generate_dataset_batches_rejects_invalid_args() -> None:
    with pytest.raises(ValueError):
        list(generate_dataset_batches(total_records=0, batch_size=10))
    with pytest.raises(ValueError):
        list(generate_dataset_batches(total_records=10, batch_size=0))


def test_compute_latency_stats_percentiles_and_immutability() -> None:
    raw = [10.0, 2.0, 5.0, 1.0, 8.0, 4.0, 9.0, 3.0, 7.0, 6.0]
    snapshot = list(raw)
    stats = compute_latency_stats(raw)

    assert raw == snapshot  # Must not mutate caller input
    assert pytest.approx(stats["mean_ms"], rel=1e-4) == 5.5
    assert pytest.approx(stats["min_ms"], rel=1e-4) == 1.0
    assert pytest.approx(stats["max_ms"], rel=1e-4) == 10.0
    assert stats["p50_ms"] <= stats["p95_ms"] <= stats["p99_ms"]


def test_compute_latency_stats_rejects_empty() -> None:
    with pytest.raises(ValueError):
        compute_latency_stats([])


def test_aggregate_metric_values_mean_and_std() -> None:
    values = [100.0, 110.0, 120.0]
    summary = aggregate_metric_values(values)

    assert pytest.approx(summary["mean"], rel=1e-4) == 110.0
    assert pytest.approx(summary["std"], rel=1e-4) == 10.0
    assert summary["min"] == 100.0
    assert summary["max"] == 120.0
    assert summary["runs"] == 3


def test_format_id_number_uses_dot_thousands_and_comma_decimal() -> None:
    assert format_id_number(13962.75, 0) == "13.963"
    assert format_id_number(13962.75, 1) == "13.962,8"
    assert format_id_number(109.0867, 2) == "109,09"
    assert format_id_number(0.7647, 3) == "0,765"
    assert format_id_number(1388889.0, 2) == "1.388.889,00"
    assert format_id_number(-1234.5, 1) == "-1.234,5"


def test_format_id_number_rejects_negative_decimals() -> None:
    with pytest.raises(ValueError):
        format_id_number(10.0, -1)


def test_repository_output_paths_follow_clean_layout() -> None:
    from src import build_report, capture_screenshots, generate_charts

    assert generate_charts.CHARTS_DIR == ROOT_DIR / "artifacts" / "charts"
    assert capture_screenshots.SCREENSHOTS_DIR == ROOT_DIR / "artifacts" / "screenshots"
    assert build_report.CHARTS_DIR == ROOT_DIR / "artifacts" / "charts"
    assert build_report.SCREENSHOTS_DIR == ROOT_DIR / "artifacts" / "screenshots"
    assert build_report.DOCX_OUT == ROOT_DIR / "docs" / "BDL_Kelompok2_Laporan.docx"
    assert build_report.PDF_OUT == ROOT_DIR / "docs" / "BDL_Kelompok2_Laporan.pdf"
