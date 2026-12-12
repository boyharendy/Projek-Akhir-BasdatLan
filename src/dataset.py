"""Deterministic AI-relevant dataset generator (100,000 academic & RAG feature records)."""

from __future__ import annotations

from typing import Any, Iterator

import numpy as np

EMBEDDING_DIM = 64
DEFAULT_SEED = 20261212
DEFAULT_TOTAL_RECORDS = 100_000

FACULTIES: tuple[str, ...] = ("FITE", "FTI", "FB", "Vokasi")
CATEGORIES: tuple[str, ...] = (
    "machine_learning",
    "database_nosql",
    "nlp_rag",
    "computer_vision",
    "data_engineering",
    "cloud_systems",
    "cybersecurity",
    "information_systems",
)

_TOPIC_TITLES: dict[str, tuple[str, ...]] = {
    "machine_learning": (
        "Optimasi Inferensi Feature Store Real-Time Berbasis Memori",
        "Evaluasi Latency Serving Model Prediktif Skala Besar",
    ),
    "database_nosql": (
        "Analisis Arsitektur Shared-Nothing vs Event-Loop pada In-Memory NoSQL",
        "Benchmark Struktur Hash Table dan Persistensi Snapshot NoSQL",
    ),
    "nlp_rag": (
        "Peningkatan Akurasi Retrieval-Augmented Generation untuk Dokumen Akademik",
        "Caching Embedding Vektor pada Pipeline Chatbot Kampus",
    ),
    "computer_vision": (
        "Indeksasi Metadata dan Vektor Fitur Citra Medis Berdimensi Tinggi",
        "Pipeline Ekstraksi Embedding Visual Berlatensi Rendah",
    ),
    "data_engineering": (
        "Arsitektur Streaming Pipeline dan Sinkronisasi Cache Fitur AI",
        "Pengelolaan Data Semi-Terstruktur untuk Pelatihan Model",
    ),
    "cloud_systems": (
        "Skalabilitas Vertikal dan Horizontal Kontainer Basis Data di Kubernetes",
        "Isolasi Sumber Daya Memori dan I/O pada Layanan Cloud Native",
    ),
    "cybersecurity": (
        "Deteksi Anomali Trafik Jaringan Real-Time dengan Penyimpanan Key-Value",
        "Audit Akses dan Enkripsi Koneksi TLS pada Layanan In-Memory Store",
    ),
    "information_systems": (
        "Integrasi Sistem Informasi Akademik dengan Asisten Cerdas Berbasis AI",
        "Evaluasi Kinerja Basis Data Pendukung Pengambilan Keputusan",
    ),
}


def build_record(idx: int, seed: int = DEFAULT_SEED) -> dict[str, Any]:
    """Build a single deterministic AI document + embedding record."""
    if idx < 0:
        raise ValueError("idx must be non-negative")

    rng = np.random.default_rng(seed + idx)
    faculty = FACULTIES[int(rng.integers(0, len(FACULTIES)))]
    category = CATEGORIES[int(rng.integers(0, len(CATEGORIES)))]
    year = int(rng.integers(2020, 2027))
    relevance_score = round(float(rng.random()), 4)
    token_count = int(rng.integers(128, 2049))

    title_options = _TOPIC_TITLES[category]
    base_title = title_options[idx % len(title_options)]
    title = f"{base_title} #{idx:06d}"
    snippet = (
        f"Dokumen {idx:06d} fakultas {faculty} kategori {category} tahun {year}. "
        f"Memuat ringkasan riset, metadata fitur AI, dan representasi vektor {EMBEDDING_DIM}D."
    )

    raw_vec = rng.standard_normal(EMBEDDING_DIM).astype(np.float32)
    norm = float(np.linalg.norm(raw_vec))
    norm_vec = (raw_vec / (norm if norm > 0.0 else 1.0)).astype("<f4")

    return {
        "doc_id": f"doc:{idx:06d}",
        "title": title,
        "faculty": faculty,
        "category": category,
        "year": str(year),
        "relevance_score": f"{relevance_score:.4f}",
        "token_count": str(token_count),
        "snippet": snippet,
        "updated_at": "2026-12-12T00:00:00Z",
        "embedding": norm_vec.tobytes(),
    }


def generate_dataset_batches(
    total_records: int = DEFAULT_TOTAL_RECORDS,
    batch_size: int = 1000,
    seed: int = DEFAULT_SEED,
) -> Iterator[list[dict[str, Any]]]:
    """Yield batches of deterministic AI records using fast vectorized NumPy generation."""
    if total_records <= 0:
        raise ValueError("total_records must be positive")
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")

    for start in range(0, total_records, batch_size):
        end = min(start + batch_size, total_records)
        count = end - start
        rng = np.random.default_rng(seed + start)

        fac_indices = rng.integers(0, len(FACULTIES), size=count)
        cat_indices = rng.integers(0, len(CATEGORIES), size=count)
        years = rng.integers(2020, 2027, size=count)
        scores = np.round(rng.random(size=count), 4)
        tokens = rng.integers(128, 2049, size=count)

        vecs = rng.standard_normal((count, EMBEDDING_DIM)).astype(np.float32)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms = np.where(norms > 0.0, norms, 1.0)
        unit_vecs = (vecs / norms).astype("<f4")

        batch: list[dict[str, Any]] = []
        for offset in range(count):
            idx = start + offset
            faculty = FACULTIES[int(fac_indices[offset])]
            category = CATEGORIES[int(cat_indices[offset])]
            year = int(years[offset])
            title_options = _TOPIC_TITLES[category]
            title = f"{title_options[idx % len(title_options)]} #{idx:06d}"
            snippet = (
                f"Dokumen {idx:06d} fakultas {faculty} kategori {category} tahun {year}. "
                f"Memuat ringkasan riset, metadata fitur AI, dan representasi vektor {EMBEDDING_DIM}D."
            )
            batch.append(
                {
                    "doc_id": f"doc:{idx:06d}",
                    "title": title,
                    "faculty": faculty,
                    "category": category,
                    "year": str(year),
                    "relevance_score": f"{float(scores[offset]):.4f}",
                    "token_count": str(int(tokens[offset])),
                    "snippet": snippet,
                    "updated_at": "2026-12-12T00:00:00Z",
                    "embedding": unit_vecs[offset].tobytes(),
                }
            )
        yield batch
