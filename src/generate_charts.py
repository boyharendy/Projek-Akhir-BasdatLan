"""Generate publication-quality benchmark comparison charts from raw experiment JSON."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

from src.metrics import format_id_number

ROOT_DIR = Path(__file__).resolve().parents[1]
RESULTS_FILE = ROOT_DIR / "results" / "raw_benchmark_results.json"
CHARTS_DIR = ROOT_DIR / "artifacts" / "charts"

VALKEY_COLOR = "#1B4965"
DFLY_COLOR = "#E76F51"


def _setup_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.edgecolor": "#CBD5E1",
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.alpha": 0.75,
            "figure.facecolor": "white",
            "axes.facecolor": "#F8FAFC",
        }
    )


def _id_axis_formatter(decimals: int = 0) -> FuncFormatter:
    return FuncFormatter(lambda val, _pos: format_id_number(val, decimals))


def _annotate_bars(
    ax: Any,
    bars: Any,
    decimals: int = 0,
    pad: float = 0.025,
    errs: list[float] | None = None,
    suffixes: list[str] | None = None,
) -> None:
    ylim = ax.get_ylim()
    span = ylim[1] - ylim[0]
    for idx, bar in enumerate(bars):
        h = bar.get_height()
        err_h = errs[idx] if errs is not None else 0.0
        suffix = suffixes[idx] if suffixes is not None else ""
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            h + err_h + span * pad,
            f"{format_id_number(h, decimals)}{suffix}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#1E293B",
        )


def plot_throughput(summary: dict[str, Any]) -> Path:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12, 5.0), gridspec_kw={"width_ratios": [3.2, 1.2]}
    )
    fig.suptitle(
        "Perbandingan Throughput Valkey vs DragonflyDB (Rata-rata ± Simpangan Baku, 3 Pengulangan)",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )

    main_wls = [
        ("bulk_insert", "Bulk Insert\n(100K Rec)"),
        ("read_by_key", "Read by Key\n(15K Ops)"),
        ("update", "Update\n(15K Ops)"),
        ("concurrent_ai_mixed", "AI Mixed\n(16 Thread)"),
    ]
    x = np.arange(len(main_wls))
    width = 0.36

    v_means = [summary["Valkey"]["workloads"][k]["throughput_ops_s"]["mean"] for k, _ in main_wls]
    v_stds = [summary["Valkey"]["workloads"][k]["throughput_ops_s"]["std"] for k, _ in main_wls]
    d_means = [summary["DragonflyDB"]["workloads"][k]["throughput_ops_s"]["mean"] for k, _ in main_wls]
    d_stds = [summary["DragonflyDB"]["workloads"][k]["throughput_ops_s"]["std"] for k, _ in main_wls]

    b1 = ax1.bar(x - width / 2, v_means, width, yerr=v_stds, capsize=4, label="Valkey v9.2.2", color=VALKEY_COLOR)
    b2 = ax1.bar(x + width / 2, d_means, width, yerr=d_stds, capsize=4, label="DragonflyDB v2.2.0", color=DFLY_COLOR)

    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for _, lbl in main_wls])
    ax1.set_ylabel("Throughput (operasi / detik)")
    ax1.set_title("Operasi Insert, Read, Update, & Konkurensi")
    top1 = max([m + s for m, s in zip(v_means, v_stds)] + [m + s for m, s in zip(d_means, d_stds)])
    ax1.set_ylim(0, top1 * 1.18)
    ax1.yaxis.set_major_formatter(_id_axis_formatter(0))
    ax1.legend(frameon=True, facecolor="white")
    _annotate_bars(ax1, b1, decimals=0, errs=v_stds)
    _annotate_bars(ax1, b2, decimals=0, errs=d_stds)

    # Secondary subplot for analytical filter & aggregation queries
    xq = np.arange(1)
    vq = [summary["Valkey"]["workloads"]["query_filter_agg"]["throughput_ops_s"]["mean"]]
    vqs = [summary["Valkey"]["workloads"]["query_filter_agg"]["throughput_ops_s"]["std"]]
    dq = [summary["DragonflyDB"]["workloads"]["query_filter_agg"]["throughput_ops_s"]["mean"]]
    dqs = [summary["DragonflyDB"]["workloads"]["query_filter_agg"]["throughput_ops_s"]["std"]]

    bq1 = ax2.bar(xq - width / 2, vq, width, yerr=vqs, capsize=4, label="Valkey", color=VALKEY_COLOR)
    bq2 = ax2.bar(xq + width / 2, dq, width, yerr=dqs, capsize=4, label="DragonflyDB", color=DFLY_COLOR)
    ax2.set_xticks(xq)
    ax2.set_xticklabels(["Query Filter &\nAgregasi (100 doc/q)"])
    ax2.set_ylabel("Query / detik (QPS)")
    ax2.set_title("Filter & Agregasi")
    top2 = max([m + s for m, s in zip(vq, vqs)] + [m + s for m, s in zip(dq, dqs)])
    ax2.set_ylim(0, top2 * 1.22)
    ax2.yaxis.set_major_formatter(_id_axis_formatter(0))
    _annotate_bars(ax2, bq1, decimals=1, errs=vqs)
    _annotate_bars(ax2, bq2, decimals=1, errs=dqs)

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    out = CHARTS_DIR / "01_throughput_comparison.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_latency_percentiles(summary: dict[str, Any]) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.0))
    fig.suptitle(
        "Perbandingan Latensi Rata-rata, p95, dan p99 (ms — Lebih Rendah Lebih Baik)",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )

    panels = [
        ("read_by_key", "(a) Read by Key (15.000 Ops)"),
        ("update", "(b) Update Metadata & Indeks (15.000 Ops)"),
        ("query_filter_agg", "(c) Query Filter & Agregasi (200 Query)"),
        ("concurrent_ai_mixed", "(d) AI Feature Store Konkuren (16 Thread)"),
    ]
    metrics = [("latency_mean_ms", "Rata-rata"), ("latency_p95_ms", "p95"), ("latency_p99_ms", "p99")]
    x = np.arange(len(metrics))
    width = 0.36

    for ax, (wl_key, title) in zip(axes.flat, panels):
        v_vals = [summary["Valkey"]["workloads"][wl_key][m]["mean"] for m, _ in metrics]
        d_vals = [summary["DragonflyDB"]["workloads"][wl_key][m]["mean"] for m, _ in metrics]

        b1 = ax.bar(x - width / 2, v_vals, width, label="Valkey v9.2.2", color=VALKEY_COLOR)
        b2 = ax.bar(x + width / 2, d_vals, width, label="DragonflyDB v2.2.0", color=DFLY_COLOR)

        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl in metrics])
        ax.set_ylabel("Latensi (ms)")
        ax.set_title(title)
        ax.set_ylim(0, max(v_vals + d_vals) * 1.24)
        ax.yaxis.set_major_formatter(_id_axis_formatter(1 if max(v_vals + d_vals) < 5 else 0))
        ax.legend(frameon=True, facecolor="white", fontsize=8.5)
        _annotate_bars(ax, b1, decimals=2)
        _annotate_bars(ax, b2, decimals=2)

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    out = CHARTS_DIR / "02_latency_percentiles.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_memory_and_disk(summary: dict[str, Any]) -> Path:
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    metrics = [
        ("used_memory_mb", "Used Memory\n(Internal)"),
        ("used_memory_rss_mb", "Resident Memory\n(OS RSS)"),
        ("used_memory_peak_mb", "Peak Memory\n(Tertinggi)"),
        ("disk_snapshot_mb", "Ukuran Disk\n(/data Snapshot)"),
    ]
    x = np.arange(len(metrics))
    width = 0.36

    v_means = [summary["Valkey"]["memory_and_storage"][m]["mean"] for m, _ in metrics]
    v_stds = [summary["Valkey"]["memory_and_storage"][m]["std"] for m, _ in metrics]
    d_means = [summary["DragonflyDB"]["memory_and_storage"][m]["mean"] for m, _ in metrics]
    d_stds = [summary["DragonflyDB"]["memory_and_storage"][m]["std"] for m, _ in metrics]

    b1 = ax.bar(x - width / 2, v_means, width, yerr=v_stds, capsize=4, label="Valkey v9.2.2", color=VALKEY_COLOR)
    b2 = ax.bar(x + width / 2, d_means, width, yerr=d_stds, capsize=4, label="DragonflyDB v2.2.0", color=DFLY_COLOR)

    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in metrics])
    ax.set_ylabel("Ukuran (MB)")
    ax.set_title("Konsumsi Memori (RAM) & Disk — 100.000 Record AI (Lebih Rendah Lebih Efisien)")
    top_m = max([m + s for m, s in zip(v_means, v_stds)] + [m + s for m, s in zip(d_means, d_stds)])
    ax.set_ylim(0, top_m * 1.20)
    ax.yaxis.set_major_formatter(_id_axis_formatter(0))
    ax.legend(frameon=True, facecolor="white")
    _annotate_bars(ax, b1, decimals=1, errs=v_stds)
    _annotate_bars(ax, b2, decimals=1, errs=d_stds, suffixes=["", "", "", "*"])

    fig.text(
        0.5,
        0.015,
        "*Catatan: DragonflyDB menyimpan file .dfs ber-timestamp baru per run (36,4 → 72,8 → 109,0 MB);\n"
        "nilai 72,7 MB adalah rerata akumulasi folder /data (ukuran 1 snapshot tunggal = 36,45 MB).",
        ha="center",
        va="bottom",
        fontsize=8.3,
        style="italic",
        color="#475569",
    )

    fig.tight_layout(rect=[0, 0.085, 1, 1])
    out = CHARTS_DIR / "03_memory_and_disk.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_run_stability(raw_runs: dict[str, list[dict[str, Any]]]) -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.5))
    fig.suptitle("Konsistensi Hasil Antar 3 Pengulangan Eksperimen (Reproduksibilitas)", fontsize=12, fontweight="bold", y=0.98)

    runs_x = [1, 2, 3]
    v_bulk = [r["workloads"]["bulk_insert"]["duration_s"] for r in raw_runs["Valkey"]]
    d_bulk = [r["workloads"]["bulk_insert"]["duration_s"] for r in raw_runs["DragonflyDB"]]
    ax1.plot(runs_x, v_bulk, marker="o", linewidth=2.2, label="Valkey v9.2.2", color=VALKEY_COLOR)
    ax1.plot(runs_x, d_bulk, marker="s", linewidth=2.2, label="DragonflyDB v2.2.0", color=DFLY_COLOR)
    ax1.set_xticks(runs_x)
    ax1.set_xticklabels(["Run 1", "Run 2", "Run 3"])
    ax1.set_ylabel("Durasi Bulk Insert 100K Record (detik)")
    ax1.set_title("Stabilitas Waktu Bulk Insert")
    ax1.set_ylim(0, max(v_bulk + d_bulk) * 1.3)
    ax1.yaxis.set_major_formatter(_id_axis_formatter(1))
    ax1.legend(frameon=True, facecolor="white")

    v_conc = [r["workloads"]["concurrent_ai_mixed"]["throughput_ops_s"] for r in raw_runs["Valkey"]]
    d_conc = [r["workloads"]["concurrent_ai_mixed"]["throughput_ops_s"] for r in raw_runs["DragonflyDB"]]
    ax2.plot(runs_x, v_conc, marker="o", linewidth=2.2, label="Valkey v9.2.2", color=VALKEY_COLOR)
    ax2.plot(runs_x, d_conc, marker="s", linewidth=2.2, label="DragonflyDB v2.2.0", color=DFLY_COLOR)
    ax2.set_xticks(runs_x)
    ax2.set_xticklabels(["Run 1", "Run 2", "Run 3"])
    ax2.set_ylabel("Throughput Konkuren 16 Thread (ops/detik)")
    ax2.set_title("Stabilitas Throughput AI Mixed (16 Thread)")
    ax2.set_ylim(0, max(v_conc + d_conc) * 1.25)
    ax2.yaxis.set_major_formatter(_id_axis_formatter(0))
    ax2.legend(frameon=True, facecolor="white")

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    out = CHARTS_DIR / "04_run_stability.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def generate_all_charts() -> list[Path]:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    _setup_style()
    payload = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
    summary = payload["summary"]
    raw_runs = payload["raw_runs"]
    return [
        plot_throughput(summary),
        plot_latency_percentiles(summary),
        plot_memory_and_disk(summary),
        plot_run_stability(raw_runs),
    ]


if __name__ == "__main__":
    paths = generate_all_charts()
    for p in paths:
        print("Generated chart:", p)
