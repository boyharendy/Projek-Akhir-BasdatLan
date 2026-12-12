"""Fair, reproducible benchmark runner comparing Valkey and DragonflyDB on 100,000 AI records."""

from __future__ import annotations

import csv
import json
import os
import platform
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import redis

from src.dataset import (
    CATEGORIES,
    DEFAULT_SEED,
    DEFAULT_TOTAL_RECORDS,
    EMBEDDING_DIM,
    FACULTIES,
    generate_dataset_batches,
)
from src.metrics import aggregate_metric_values, compute_latency_stats

ROOT_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT_DIR / "results"


@dataclass(frozen=True)
class DatabaseTarget:
    name: str
    container_name: str
    host: str
    port: int


TARGETS: tuple[DatabaseTarget, ...] = (
    DatabaseTarget(name="Valkey", container_name="valkey", host="127.0.0.1", port=6379),
    DatabaseTarget(name="DragonflyDB", container_name="dragonfly", host="127.0.0.1", port=6380),
)


def _create_client(target: DatabaseTarget, max_connections: int = 32) -> redis.Redis:
    pool = redis.ConnectionPool(
        host=target.host,
        port=target.port,
        max_connections=max_connections,
        socket_timeout=30.0,
        socket_connect_timeout=10.0,
        decode_responses=False,
    )
    return redis.Redis(connection_pool=pool)


def _get_disk_usage_bytes(container_name: str) -> int:
    """Measure persisted /data directory size inside the container in bytes."""
    cmd = ["docker", "exec", container_name, "du", "-sb", "/data"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=20)
    if proc.returncode == 0 and proc.stdout.strip():
        return int(proc.stdout.strip().split()[0])
    # BusyBox du fallback (-sk -> kilobytes)
    cmd_kb = ["docker", "exec", container_name, "du", "-sk", "/data"]
    proc_kb = subprocess.run(cmd_kb, capture_output=True, text=True, check=True, timeout=20)
    return int(proc_kb.stdout.strip().split()[0]) * 1024


def _collect_memory_metrics(client: redis.Redis, container_name: str) -> dict[str, float]:
    info_mem = client.info("memory")
    used_bytes = int(info_mem.get("used_memory", 0))
    rss_bytes = int(info_mem.get("used_memory_rss", used_bytes))
    peak_bytes = int(info_mem.get("used_memory_peak", used_bytes))

    client.save()
    disk_bytes = _get_disk_usage_bytes(container_name)
    return {
        "used_memory_mb": round(used_bytes / (1024 * 1024), 3),
        "used_memory_rss_mb": round(rss_bytes / (1024 * 1024), 3),
        "used_memory_peak_mb": round(peak_bytes / (1024 * 1024), 3),
        "disk_snapshot_mb": round(disk_bytes / (1024 * 1024), 3),
    }


def _run_bulk_insert(
    client: redis.Redis,
    total_records: int,
    batch_size: int,
    seed: int,
) -> dict[str, Any]:
    batch_latencies_ms: list[float] = []
    t0 = time.perf_counter()

    for batch in generate_dataset_batches(total_records=total_records, batch_size=batch_size, seed=seed):
        bt0 = time.perf_counter()
        pipe = client.pipeline(transaction=False)
        for rec in batch:
            doc_id = rec["doc_id"]
            pipe.hset(
                doc_id,
                mapping={
                    "title": rec["title"],
                    "faculty": rec["faculty"],
                    "category": rec["category"],
                    "year": rec["year"],
                    "relevance_score": rec["relevance_score"],
                    "token_count": rec["token_count"],
                    "snippet": rec["snippet"],
                    "updated_at": rec["updated_at"],
                    "embedding": rec["embedding"],
                },
            )
            pipe.zadd("idx:relevance", {doc_id: float(rec["relevance_score"])})
            pipe.sadd(f"idx:cat:{rec['category']}", doc_id)
        pipe.execute()
        batch_latencies_ms.append((time.perf_counter() - bt0) * 1000.0)

    elapsed = time.perf_counter() - t0
    stats = compute_latency_stats(batch_latencies_ms)
    return {
        "operation": "bulk_insert",
        "records": total_records,
        "batch_size": batch_size,
        "duration_s": round(elapsed, 4),
        "throughput_ops_s": round(total_records / elapsed, 2),
        "latency_ms": stats,
    }


def _run_read_by_key(
    client: redis.Redis,
    total_records: int,
    num_reads: int,
    seed: int,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed + 101)
    # 70% Zipfian-like hot keys (top 10%) + 30% uniform random keys, typical for AI cache/feature store
    hot_count = int(num_reads * 0.7)
    cold_count = num_reads - hot_count
    hot_ids = rng.integers(0, max(1, total_records // 10), size=hot_count)
    cold_ids = rng.integers(0, total_records, size=cold_count)
    query_ids = np.concatenate([hot_ids, cold_ids])
    rng.shuffle(query_ids)

    latencies_ms: list[float] = []
    hits = 0
    t0 = time.perf_counter()
    for doc_idx in query_ids:
        key = f"doc:{int(doc_idx):06d}"
        op_t0 = time.perf_counter()
        res = client.hgetall(key)
        latencies_ms.append((time.perf_counter() - op_t0) * 1000.0)
        if res:
            hits += 1
    elapsed = time.perf_counter() - t0

    return {
        "operation": "read_by_key",
        "ops": num_reads,
        "hits": hits,
        "duration_s": round(elapsed, 4),
        "throughput_ops_s": round(num_reads / elapsed, 2),
        "latency_ms": compute_latency_stats(latencies_ms),
    }


def _run_query_filter_agg(
    client: redis.Redis,
    num_queries: int,
    seed: int,
) -> dict[str, Any]:
    """Filter top documents by relevance score range via ZRANGEBYSCORE and aggregate by category."""
    rng = np.random.default_rng(seed + 202)
    thresholds = np.round(rng.uniform(0.55, 0.90, size=num_queries), 3)

    latencies_ms: list[float] = []
    total_matched_docs = 0
    t0 = time.perf_counter()
    for low in thresholds:
        high = min(1.0, float(low) + 0.08)
        op_t0 = time.perf_counter()
        doc_keys = client.zrangebyscore("idx:relevance", float(low), high, start=0, num=100)
        if doc_keys:
            pipe = client.pipeline(transaction=False)
            for k in doc_keys:
                pipe.hmget(k, ["category", "faculty", "token_count", "relevance_score"])
            rows = pipe.execute()
            agg_tokens: dict[bytes, list[int]] = {}
            for row in rows:
                if row and row[0] is not None and row[2] is not None:
                    cat = row[0]
                    agg_tokens.setdefault(cat, []).append(int(row[2]))
            _ = {cat: (sum(vals) / len(vals)) for cat, vals in agg_tokens.items()}
            total_matched_docs += len(rows)
        latencies_ms.append((time.perf_counter() - op_t0) * 1000.0)
    elapsed = time.perf_counter() - t0

    return {
        "operation": "query_filter_agg",
        "ops": num_queries,
        "docs_aggregated": total_matched_docs,
        "duration_s": round(elapsed, 4),
        "throughput_ops_s": round(num_queries / elapsed, 2),
        "latency_ms": compute_latency_stats(latencies_ms),
    }


def _run_update(
    client: redis.Redis,
    total_records: int,
    num_updates: int,
    seed: int,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed + 303)
    target_ids = rng.integers(0, total_records, size=num_updates)
    new_scores = np.round(rng.random(size=num_updates), 4)
    ts_str = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    latencies_ms: list[float] = []
    t0 = time.perf_counter()
    for idx_val, score_val in zip(target_ids, new_scores):
        key = f"doc:{int(idx_val):06d}"
        op_t0 = time.perf_counter()
        pipe = client.pipeline(transaction=False)
        pipe.hset(key, mapping={"relevance_score": f"{float(score_val):.4f}", "updated_at": ts_str})
        pipe.zadd("idx:relevance", {key: float(score_val)})
        pipe.execute()
        latencies_ms.append((time.perf_counter() - op_t0) * 1000.0)
    elapsed = time.perf_counter() - t0

    return {
        "operation": "update",
        "ops": num_updates,
        "duration_s": round(elapsed, 4),
        "throughput_ops_s": round(num_updates / elapsed, 2),
        "latency_ms": compute_latency_stats(latencies_ms),
    }


def _run_concurrent_mixed(
    target: DatabaseTarget,
    total_records: int,
    total_ops: int,
    workers: int,
    seed: int,
) -> dict[str, Any]:
    """Simulate concurrent AI inference feature store workload (80% read, 20% write, 16 threads)."""
    client = _create_client(target, max_connections=workers * 2)
    ops_per_worker = total_ops // workers

    def worker_fn(worker_id: int) -> list[float]:
        rng = np.random.default_rng(seed + 404 + worker_id)
        ids = rng.integers(0, total_records, size=ops_per_worker)
        is_write = rng.random(size=ops_per_worker) < 0.20
        local_lat: list[float] = []
        for idx_val, write_flag in zip(ids, is_write):
            key = f"doc:{int(idx_val):06d}"
            op_t0 = time.perf_counter()
            if write_flag:
                client.hset(key, "updated_at", "2026-12-12T23:30:00Z")
            else:
                client.hmget(key, ["relevance_score", "token_count", "embedding"])
            local_lat.append((time.perf_counter() - op_t0) * 1000.0)
        return local_lat

    t0 = time.perf_counter()
    all_latencies: list[float] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(worker_fn, w) for w in range(workers)]
        for fut in futures:
            all_latencies.extend(fut.result())
    elapsed = time.perf_counter() - t0
    client.close()

    actual_ops = len(all_latencies)
    return {
        "operation": "concurrent_ai_mixed",
        "workers": workers,
        "ops": actual_ops,
        "duration_s": round(elapsed, 4),
        "throughput_ops_s": round(actual_ops / elapsed, 2),
        "latency_ms": compute_latency_stats(all_latencies),
    }


def collect_environment_info() -> dict[str, Any]:
    valkey_client = _create_client(TARGETS[0])
    dfly_client = _create_client(TARGETS[1])
    v_info = valkey_client.info("server")
    d_info = dfly_client.info("server")
    valkey_client.close()
    dfly_client.close()

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "host_os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "python_version": platform.python_version(),
        "redis_py_version": redis.__version__,
        "cpu_logical_cores": os.cpu_count(),
        "valkey_version": str(v_info.get("valkey_version", v_info.get("redis_version", "unknown"))),
        "dragonfly_version": str(d_info.get("dragonfly_version", d_info.get("redis_version", "unknown"))),
        "dataset_records": DEFAULT_TOTAL_RECORDS,
        "embedding_dim": EMBEDDING_DIM,
        "faculties": list(FACULTIES),
        "categories": list(CATEGORIES),
    }


def run_full_benchmark(
    total_records: int = DEFAULT_TOTAL_RECORDS,
    repetitions: int = 3,
    batch_size: int = 1000,
    num_reads: int = 15_000,
    num_queries: int = 200,
    num_updates: int = 15_000,
    concurrent_ops: int = 32_000,
    concurrent_workers: int = 16,
) -> dict[str, Any]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    env_info = collect_environment_info()
    (RESULTS_DIR / "environment_info.json").write_text(
        json.dumps(env_info, indent=2), encoding="utf-8"
    )

    # Save a 100-record inspectable JSON sample of the dataset
    first_batch = next(generate_dataset_batches(total_records=100, batch_size=100, seed=DEFAULT_SEED))
    sample_serializable = [
        {k: (f"<float32[{EMBEDDING_DIM}] ({len(v)} bytes)>" if k == "embedding" else v) for k, v in rec.items()}
        for rec in first_batch
    ]
    (RESULTS_DIR / "dataset_sample_100.json").write_text(
        json.dumps(sample_serializable, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    raw_results: dict[str, list[dict[str, Any]]] = {t.name: [] for t in TARGETS}

    for target in TARGETS:
        print(f"\n================ BENCHMARKING {target.name} ({target.host}:{target.port}) ================", flush=True)
        client = _create_client(target)
        for rep in range(1, repetitions + 1):
            rep_seed = DEFAULT_SEED + (rep - 1) * 1000
            print(f"[{target.name}] Run {rep}/{repetitions} - Flushing DB...", flush=True)
            client.flushall()
            time.sleep(1.0)

            bulk_res = _run_bulk_insert(client, total_records, batch_size, rep_seed)
            print(
                f"  bulk_insert : {bulk_res['duration_s']:.2f}s | {bulk_res['throughput_ops_s']:,.1f} rec/s",
                flush=True,
            )

            mem_res = _collect_memory_metrics(client, target.container_name)
            print(
                f"  storage     : RAM={mem_res['used_memory_mb']:.2f} MB (RSS={mem_res['used_memory_rss_mb']:.2f} MB) | Disk={mem_res['disk_snapshot_mb']:.2f} MB",
                flush=True,
            )

            read_res = _run_read_by_key(client, total_records, num_reads, rep_seed)
            print(
                f"  read_by_key : {read_res['throughput_ops_s']:,.1f} ops/s | avg={read_res['latency_ms']['mean_ms']:.3f}ms p95={read_res['latency_ms']['p95_ms']:.3f}ms p99={read_res['latency_ms']['p99_ms']:.3f}ms",
                flush=True,
            )

            query_res = _run_query_filter_agg(client, num_queries, rep_seed)
            print(
                f"  query_agg   : {query_res['throughput_ops_s']:,.1f} qps   | avg={query_res['latency_ms']['mean_ms']:.3f}ms p95={query_res['latency_ms']['p95_ms']:.3f}ms p99={query_res['latency_ms']['p99_ms']:.3f}ms",
                flush=True,
            )

            upd_res = _run_update(client, total_records, num_updates, rep_seed)
            print(
                f"  update      : {upd_res['throughput_ops_s']:,.1f} ops/s | avg={upd_res['latency_ms']['mean_ms']:.3f}ms p95={upd_res['latency_ms']['p95_ms']:.3f}ms p99={upd_res['latency_ms']['p99_ms']:.3f}ms",
                flush=True,
            )

            conc_res = _run_concurrent_mixed(target, total_records, concurrent_ops, concurrent_workers, rep_seed)
            print(
                f"  concurrent  : {conc_res['throughput_ops_s']:,.1f} ops/s ({concurrent_workers} threads) | avg={conc_res['latency_ms']['mean_ms']:.3f}ms p95={conc_res['latency_ms']['p95_ms']:.3f}ms p99={conc_res['latency_ms']['p99_ms']:.3f}ms",
                flush=True,
            )

            raw_results[target.name].append(
                {
                    "run": rep,
                    "seed": rep_seed,
                    "memory_and_storage": mem_res,
                    "workloads": {
                        "bulk_insert": bulk_res,
                        "read_by_key": read_res,
                        "query_filter_agg": query_res,
                        "update": upd_res,
                        "concurrent_ai_mixed": conc_res,
                    },
                }
            )
        client.close()

    summary = _build_summary(raw_results)
    payload = {"environment": env_info, "raw_runs": raw_results, "summary": summary}
    (RESULTS_DIR / "raw_benchmark_results.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )
    _write_summary_csv(summary, RESULTS_DIR / "summary_benchmark.csv")
    return payload


def _build_summary(raw_results: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    workload_names = ("bulk_insert", "read_by_key", "query_filter_agg", "update", "concurrent_ai_mixed")
    for db_name, runs in raw_results.items():
        db_summary: dict[str, Any] = {
            "memory_and_storage": {
                metric: aggregate_metric_values([r["memory_and_storage"][metric] for r in runs])
                for metric in ("used_memory_mb", "used_memory_rss_mb", "used_memory_peak_mb", "disk_snapshot_mb")
            },
            "workloads": {},
        }
        for wl in workload_names:
            db_summary["workloads"][wl] = {
                "duration_s": aggregate_metric_values([r["workloads"][wl]["duration_s"] for r in runs]),
                "throughput_ops_s": aggregate_metric_values([r["workloads"][wl]["throughput_ops_s"] for r in runs]),
                "latency_mean_ms": aggregate_metric_values([r["workloads"][wl]["latency_ms"]["mean_ms"] for r in runs]),
                "latency_p50_ms": aggregate_metric_values([r["workloads"][wl]["latency_ms"]["p50_ms"] for r in runs]),
                "latency_p95_ms": aggregate_metric_values([r["workloads"][wl]["latency_ms"]["p95_ms"] for r in runs]),
                "latency_p99_ms": aggregate_metric_values([r["workloads"][wl]["latency_ms"]["p99_ms"] for r in runs]),
            }
        summary[db_name] = db_summary
    return summary


def _write_summary_csv(summary: dict[str, Any], out_path: Path) -> None:
    fieldnames = [
        "database",
        "workload",
        "throughput_mean_ops_s",
        "throughput_std_ops_s",
        "duration_mean_s",
        "duration_std_s",
        "latency_mean_ms",
        "latency_mean_std_ms",
        "latency_p95_ms",
        "latency_p95_std_ms",
        "latency_p99_ms",
        "latency_p99_std_ms",
    ]
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for db_name, db_data in summary.items():
            for wl_name, wl_data in db_data["workloads"].items():
                writer.writerow(
                    {
                        "database": db_name,
                        "workload": wl_name,
                        "throughput_mean_ops_s": round(wl_data["throughput_ops_s"]["mean"], 2),
                        "throughput_std_ops_s": round(wl_data["throughput_ops_s"]["std"], 2),
                        "duration_mean_s": round(wl_data["duration_s"]["mean"], 4),
                        "duration_std_s": round(wl_data["duration_s"]["std"], 4),
                        "latency_mean_ms": round(wl_data["latency_mean_ms"]["mean"], 4),
                        "latency_mean_std_ms": round(wl_data["latency_mean_ms"]["std"], 4),
                        "latency_p95_ms": round(wl_data["latency_p95_ms"]["mean"], 4),
                        "latency_p95_std_ms": round(wl_data["latency_p95_ms"]["std"], 4),
                        "latency_p99_ms": round(wl_data["latency_p99_ms"]["mean"], 4),
                        "latency_p99_std_ms": round(wl_data["latency_p99_ms"]["std"], 4),
                    }
                )


if __name__ == "__main__":
    run_full_benchmark()
    print("\nBenchmark completed successfully! Results saved to:", RESULTS_DIR)
