"""Assemble Deliverable 1 Word (.docx) report from live benchmark data and export to PDF."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from src.metrics import format_id_number
from src.report_content import (
    AI_NEEDS_ROWS,
    APA_REFERENCES,
    COMPARISON_8_DIM_HEADERS,
    DRAGONFLY_PROFILES,
    VALKEY_PROFILES,
)
from src.report_styles import (
    NAVY_RGB,
    SLATE_RGB,
    add_apa_reference,
    add_body_paragraph,
    add_bullet_item,
    add_code_block,
    add_figure,
    add_heading_1,
    add_heading_2,
    add_heading_3,
    add_styled_table,
    create_a4_document,
)

ROOT_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT_DIR / "results"
CHARTS_DIR = ROOT_DIR / "artifacts" / "charts"
SCREENSHOTS_DIR = ROOT_DIR / "artifacts" / "screenshots"
DOCS_DIR = ROOT_DIR / "docs"

DOCX_OUT = DOCS_DIR / "BDL_Kelompok2_Laporan.docx"
PDF_OUT = DOCS_DIR / "BDL_Kelompok2_Laporan.pdf"
GITHUB_URL = "https://github.com/boyharendy/Projek-Akhir-BasdatLan"


def _add_cover_page(doc) -> None:
    for _ in range(2):
        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_after = Pt(6)

    p_label = doc.add_paragraph()
    p_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rl = p_label.add_run("LAPORAN TUGAS AKHIR — DELIVERABLE 1\nMATA KULIAH 12S3102 BASIS DATA LANJUT")
    rl.font.name = "Times New Roman"
    rl.font.size = Pt(12)
    rl.font.bold = True
    rl.font.color.rgb = SLATE_RGB

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    p_title.paragraph_format.space_after = Pt(10)
    p_title.paragraph_format.line_spacing = 1.25
    rt = p_title.add_run(
        "BENCHMARK DAN ANALISIS KOMPARATIF BASIS DATA NoSQL\n"
        "VALKEY DAN DRAGONFLYDB UNTUK KEBUTUHAN SISTEM AI"
    )
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(17)
    rt.font.bold = True
    rt.font.color.rgb = NAVY_RGB

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(24)
    rs = p_sub.add_run(
        "Evaluasi Arsitektur, Performansi 100.000 Record AI, dan Pemetaan Pipeline AI\n"
        "pada Lingkungan Kontainer Docker Desktop (WSL2)"
    )
    rs.font.name = "Times New Roman"
    rs.font.size = Pt(12)
    rs.font.italic = True
    rs.font.color.rgb = SLATE_RGB

    p_grp = doc.add_paragraph()
    p_grp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_grp.paragraph_format.space_after = Pt(10)
    rg = p_grp.add_run("Disusun Oleh: Kelompok 2")
    rg.font.name = "Times New Roman"
    rg.font.size = Pt(13)
    rg.font.bold = True
    rg.font.color.rgb = NAVY_RGB

    add_styled_table(
        doc,
        headers=["No", "Nama Lengkap", "NIM", "Penanggung Jawab Utama & Peran"],
        rows=[
            [
                "1",
                "Boy Simamora",
                "12S24016",
                "PIC Utama Valkey: instalasi Docker & Valkey, kajian literatur Valkey (Dimensi 1–7), "
                "eksperimen Valkey, dan analisis perbandingan bersama.",
            ],
            [
                "2",
                "Maxwell Rumahorbo",
                "12S24037",
                "PIC Utama DragonflyDB: perancangan image & konfigurasi DragonflyDB, kajian literatur "
                "DragonflyDB (Dimensi 1–7), eksperimen DragonflyDB, dan analisis perbandingan bersama.",
            ],
        ],
        col_widths_cm=[1.2, 4.0, 3.8, 6.9],
        font_size_pt=10.5,
    )

    p_repo = doc.add_paragraph()
    p_repo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_repo.paragraph_format.space_before = Pt(14)
    p_repo.paragraph_format.space_after = Pt(36)
    rr1 = p_repo.add_run("Repositori GitHub: ")
    rr1.font.name = "Times New Roman"
    rr1.font.size = Pt(11.5)
    rr1.font.bold = True
    rr2 = p_repo.add_run(GITHUB_URL)
    rr2.font.name = "Times New Roman"
    rr2.font.size = Pt(11.5)
    rr2.font.color.rgb = NAVY_RGB

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.line_spacing = 1.35
    ri = p_inst.add_run(
        "PROGRAM STUDI S1 SISTEM INFORMASI\n"
        "FAKULTAS INFORMATIKA DAN TEKNIK ELEKTRO (FITE)\n"
        "INSTITUT TEKNOLOGI DEL\n"
        "LAGUBOTI — DESEMBER 2026"
    )
    ri.font.name = "Times New Roman"
    ri.font.size = Pt(12.5)
    ri.font.bold = True
    ri.font.color.rgb = NAVY_RGB

    doc.add_page_break()


def _build_8dim_rows(summary: dict[str, Any]) -> list[list[str]]:
    v_w = summary["Valkey"]["workloads"]
    d_w = summary["DragonflyDB"]["workloads"]
    v_m = summary["Valkey"]["memory_and_storage"]
    d_m = summary["DragonflyDB"]["memory_and_storage"]

    return [
        [
            "1",
            "Tujuan & Latar Belakang",
            "Fork open-source komunitas dari Redis 7.2.4 (Maret 2024) di bawah Linux Foundation "
            "untuk menjaga ekosistem in-memory store terbuka bebas vendor lock-in.",
            "Dibangun dari nol sejak 2022 (C++20) sebagai drop-in replacement Redis/Memcached "
            "untuk memaksimalkan server multi-core modern tanpa penalti fork().",
        ],
        [
            "2",
            "Model Data",
            "Key-value multi-struktur schema-less (String, Hash + Field TTL, List, Set, ZSET, Stream, "
            "JSON & Vector via modul resmi valkey-json / valkey-search).",
            "Key-value multi-struktur schema-less kompatibel protokol Redis & Memcached; indeks "
            "dokumen & vektor HNSW terintegrasi native di mesin inti.",
        ],
        [
            "3",
            "Struktur Penyimpanan & Arsitektur",
            "Single-threaded eksekusi perintah + multi-threaded I/O asinkron; cache-line aligned "
            "hash table & inlined keys; persistensi RDB (fork) + AOF; sharding 16.384 hash slots.",
            "Shared-nothing thread-per-core dengan fiber/coroutine; Dash Table (Lu et al., 2020); "
            "I/O Linux io_uring (fallback epoll); fork-less snapshot (.dfs).",
        ],
        [
            "4",
            "Bahasa Query & API",
            "RESP2/RESP3 command-based API, Lua scripting, Valkey Functions, serta FT.CREATE / "
            "FT.SEARCH / FT.HYBRID lewat modul valkey-search.",
            "RESP2/RESP3 + Memcached protocol, Lua scripting lintas-shard, serta subset FT.CREATE / "
            "FT.SEARCH native di core engine.",
        ],
        [
            "5",
            "Konsistensi & Transaksi",
            "CAP: condong AP pada replikasi asinkron default (eventual consistency); transaksi "
            "MULTI/EXEC + WATCH (atomik tanpa rollback penuh RDBMS).",
            "CAP: condong AP pada replikasi asinkron; transaksi lintas-shard MULTI/EXEC & Lua "
            "memakai algoritma VLL (Ren et al., 2015) yang deadlock-free.",
        ],
        [
            "6",
            "Skalabilitas & Ketersediaan",
            "Unggul pada skala horizontal matang (Valkey Cluster hingga 2.000 node, atomic slot "
            "migration) & HA via Valkey Sentinel.",
            "Unggul pada skala vertikal satu node (jutaan ops/s per mesin besar), HA primary-replica "
            "& Dragonfly Operator Kubernetes, serta klaster opsional.",
        ],
        [
            "7",
            "Ekosistem & Operasional",
            "Lisensi BSD-3-Clause murni open-source; dukungan luas cloud (AWS ElastiCache, GCP "
            "Memorystore, Aiven); kompatibel penuh redis-py, LangChain, Feast.",
            "Lisensi source-available DSAL (gratis self-hosted <=100 vCPU, sebelumnya BSL 1.1); "
            "Dragonfly Cloud; kompatibel penuh klien protokol Redis.",
        ],
        [
            "8",
            "Performansi (Eksperimen 100K Record AI, 3 Run)",
            f"Bulk Insert: {format_id_number(v_w['bulk_insert']['throughput_ops_s']['mean'], 0)} rec/s "
            f"({format_id_number(v_w['bulk_insert']['duration_s']['mean'], 2)} s); "
            f"Read: {format_id_number(v_w['read_by_key']['throughput_ops_s']['mean'], 0)} ops/s "
            f"(avg {format_id_number(v_w['read_by_key']['latency_mean_ms']['mean'], 2)} ms, "
            f"p99 {format_id_number(v_w['read_by_key']['latency_p99_ms']['mean'], 2)} ms); "
            f"Concurrent 16T: {format_id_number(v_w['concurrent_ai_mixed']['throughput_ops_s']['mean'], 0)} ops/s; "
            f"RAM: {format_id_number(v_m['used_memory_mb']['mean'], 1)} MB; "
            f"Disk: {format_id_number(v_m['disk_snapshot_mb']['mean'], 1)} MB; "
            f"Native GET: 1.388.889 req/s.",
            f"Bulk Insert: {format_id_number(d_w['bulk_insert']['throughput_ops_s']['mean'], 0)} rec/s "
            f"({format_id_number(d_w['bulk_insert']['duration_s']['mean'], 2)} s); "
            f"Read: {format_id_number(d_w['read_by_key']['throughput_ops_s']['mean'], 0)} ops/s "
            f"(avg {format_id_number(d_w['read_by_key']['latency_mean_ms']['mean'], 2)} ms, "
            f"p99 {format_id_number(d_w['read_by_key']['latency_p99_ms']['mean'], 2)} ms); "
            f"Concurrent 16T: {format_id_number(d_w['concurrent_ai_mixed']['throughput_ops_s']['mean'], 0)} ops/s; "
            f"RAM: {format_id_number(d_m['used_memory_mb']['mean'], 1)} MB; "
            f"Disk: 36,5 MB/snapshot; "
            f"Native SET p50: 0,559 ms (GET: 787.402 req/s).",
        ],
    ]


def build_docx_report() -> Path:
    payload = json.loads((RESULTS_DIR / "raw_benchmark_results.json").read_text(encoding="utf-8"))
    env = payload["environment"]
    raw_runs = payload["raw_runs"]
    summary = payload["summary"]

    doc = create_a4_document()
    _add_cover_page(doc)

    # ==================== BAB 1 ====================
    add_heading_1(doc, "1. Pendahuluan dan Tujuan")
    add_body_paragraph(
        doc,
        "Perkembangan sistem kecerdasan buatan (Artificial Intelligence / AI) modern—mulai dari sistem rekomendasi "
        "real-time, feature store untuk inferensi model machine learning, hingga aplikasi Retrieval-Augmented "
        "Generation (RAG) berbasis Large Language Model (LLM)—menuntut infrastruktur penyimpanan data berlatensi "
        "sangat rendah dan berdaya tampung tinggi (Lewis et al., 2020; Pan et al., 2024). Basis data relasional "
        "(RDBMS) tradisional yang berbasis penyimpanan disk dan penguncian transaksi ketat kerap menjadi titik "
        "hambatan (bottleneck) ketika aplikasi AI harus melayani ribuan pembacaan fitur, riwayat percakapan agen, "
        "dan semantic cache dalam hitungan milidetik.",
    )
    add_body_paragraph(
        doc,
        "Dalam kategori basis data NoSQL Key-Value In-Memory, lanskap teknologi mengalami pergeseran besar sejak "
        "tahun 2024. Pemilihan pasangan Valkey dan DragonflyDB pada penelitian ini sangat strategis karena "
        "keduanya berbicara menggunakan protokol identik (RESP), namun merepresentasikan dua filosofi arsitektur "
        "yang kontras: Valkey melanjutkan evolusi arsitektur event-loop dengan multi-threaded I/O dan struktur "
        "hash table cache-line aligned di bawah lisensi open-source BSD-3-Clause, sedangkan DragonflyDB merancang "
        "ulang mesin penyimpanan in-memory dengan paradigma shared-nothing thread-per-core, Dash Table, dan "
        "snapshot tanpa fork().",
    )
    add_body_paragraph(doc, "Tujuan utama penyusunan laporan tugas benchmark ini adalah:", bold_prefix=None)
    add_bullet_item(doc, "Menganalisis profil arsitektur, model data, konsistensi, skalabilitas, dan ekosistem Valkey serta DragonflyDB secara setara berdasarkan tujuh dimensi kajian literatur.")
    add_bullet_item(doc, "Merancang dan menjalankan eksperimen benchmark yang adil dan dapat direproduksi menggunakan 100.000 record dataset relevan AI (metadata dokumen akademik beserta vektor embedding float32) dengan 3 kali pengulangan.")
    add_bullet_item(doc, "Membandingkan secara kritis hasil eksperimen lokal pada lingkungan Docker/WSL2 dengan temuan benchmark literatur pada server bare-metal Linux.")
    add_bullet_item(doc, "Memetakan kecocokan kedua basis data terhadap lima tahapan pipeline AI serta merancang rekomendasi arsitektur studi kasus Chatbot Layanan Akademik Institut Teknologi Del berbasis RAG.")

    # ==================== BAB 2 ====================
    add_heading_1(doc, "2. Profil Lengkap Basis Data (Dimensi 1–7)")
    add_heading_2(doc, "2.1 Profil Valkey (v9.2.2) — PIC: Boy Simamora")
    for title, desc in VALKEY_PROFILES:
        add_heading_3(doc, title)
        add_body_paragraph(doc, desc)

    add_heading_2(doc, "2.2 Profil DragonflyDB (v2.2.0) — PIC: Maxwell Rumahorbo")
    for title, desc in DRAGONFLY_PROFILES:
        add_heading_3(doc, title)
        add_body_paragraph(doc, desc)

    # ==================== BAB 3 ====================
    add_heading_1(doc, "3. Tabel Perbandingan Kedua Basis Data (8 Dimensi)")
    add_body_paragraph(
        doc,
        "Tabel 1 merangkum perbandingan sistematis antara Valkey v9.2.2 dan DragonflyDB v2.2.0 pada seluruh "
        "delapan dimensi evaluasi yang ditetapkan, menggabungkan sintesis literatur (Dimensi 1–7) dengan temuan "
        "empiris hasil eksperimen (Dimensi 8).",
    )
    add_styled_table(
        doc,
        headers=COMPARISON_8_DIM_HEADERS,
        rows=_build_8dim_rows(summary),
        col_widths_cm=[0.9, 3.2, 5.9, 5.9],
        font_size_pt=9.5,
    )

    # ==================== BAB 4 ====================
    add_heading_1(doc, "4. Dokumentasi Eksperimen Performansi (Dimensi 8)")

    add_heading_2(doc, "4.1 Spesifikasi Lingkungan Pengujian")
    add_body_paragraph(
        doc,
        "Untuk menjaga keadilan pengujian (fairness) sebagaimana prinsip metodologi benchmark sistem cloud "
        "(Cooper et al., 2010), kedua basis data dijalankan secara berdampingan pada mesin fisik, sistem operasi, "
        "versi Docker, dan konfigurasi jaringan virtual yang identik. Spesifikasi lengkap tercatat pada Tabel 2.",
    )
    add_styled_table(
        doc,
        headers=["Komponen Lingkungan", "Spesifikasi Aktual"],
        rows=[
            ["Sistem Operasi Host", "Microsoft Windows 11 Home Single Language (Build 26300)"],
            ["Prosesor (CPU)", "12th Gen Intel(R) Core(TM) i5-12450HX (8 Core Fisik, 12 Logical Threads)"],
            ["Memori Utama (RAM)", "19,78 GB DDR (~8,88 GiB dialokasikan ke WSL2 Linux VM)"],
            ["Subsystem & Kernel", "WSL 3.0.5.0 — Linux 6.18.58.1-microsoft-standard-WSL2 x86_64"],
            ["Runtime Kontainer", "Docker Desktop v4.102.0 | Docker Engine v29.10.1 | Compose v5.8.1"],
            ["Image & Versi Valkey", f"public.ecr.aws/valkey/valkey:alpine — Valkey Server v{env['valkey_version']}"],
            ["Image & Versi DragonflyDB", f"dragonflydb/dragonfly:v2.2.0 — Dragonfly v{env['dragonfly_version']} (12 I/O threads)"],
            ["Alat Uji & Klien", f"Python {env['python_version']} (redis-py {env['redis_py_version']}, numpy) & valkey-benchmark (C native)"],
        ],
        col_widths_cm=[5.2, 10.7],
        font_size_pt=10.0,
    )

    add_heading_2(doc, "4.2 Instalasi dan Konfigurasi Docker Compose")
    add_body_paragraph(
        doc,
        "Kedua kontainer diorkestrasi menggunakan satu file docker-compose.yml dalam jaringan bridge bersama "
        "(cache-net). Port host dipisahkan ke 127.0.0.1:6379 (Valkey) dan 127.0.0.1:6380 (DragonflyDB) guna "
        "menghindari bentrok port sekaligus mengamankan akses dari jaringan LAN/Wi-Fi publik. Konfigurasi khusus "
        "ulimits: memlock: -1 dan init: true diterapkan pada DragonflyDB sesuai praktik resmi produksi, sementara "
        "Valkey dikonfigurasi dengan persistensi AOF (--appendonly yes) dan RDB (--save 60 1).",
    )
    compose_snippet = (ROOT_DIR / "docker-compose.yml").read_text(encoding="utf-8")
    add_code_block(doc, compose_snippet)
    add_figure(
        doc,
        SCREENSHOTS_DIR / "01_docker_and_healthcheck.png",
        "Gambar 1. Bukti instalasi kontainer Docker, versi Valkey v9.2.2 & DragonflyDB v2.2.0, serta hasil 11/11 uji verifikasi koneksi.",
        width_inches=6.1,
    )

    add_heading_2(doc, "4.3 Desain Dataset AI (100.000 Record)")
    add_body_paragraph(
        doc,
        "Dataset eksperimen terdiri dari tepat 100.000 record pengetahuan akademik dan fitur inferensi AI yang "
        "dibangkitkan secara deterministik (seed=20261212) melalui modul src/dataset.py agar dapat direproduksi "
        "secara identik oleh penguji. Setiap record (doc:000000 hingga doc:099999) disimpan sebagai struktur Hash "
        "yang berisi 9 atribut: title, faculty (FITE, FTI, FB, Vokasi), category (8 domain AI/CS), year (2020–2026), "
        "relevance_score (0,0000–1,0000), token_count (128–2048), snippet ringkasan teks, updated_at, serta vektor "
        "embedding float32 ternormalisasi L2 berdimensi 64 (256 byte biner per record). Untuk mendukung query "
        "filter dan agregasi secara adil, setiap record juga diindeks ke dalam Sorted Set global (idx:relevance) "
        "dan 8 Set kategori (idx:cat:<kategori>), menghasilkan tepat 100.009 kunci dataset pada kedua basis data. "
        "Pada tangkapan layar verifikasi CLI (Gambar 2 dan Gambar 3) yang diambil tepat setelah uji konfirmasi "
        "native valkey-benchmark (-t set,get), jumlah kunci tercatat DBSIZE = 100010 karena terdapat 1 kunci uji "
        "tambahan (key:__rand_int__) dari perintah SET benchmark native.",
    )
    add_figure(
        doc,
        SCREENSHOTS_DIR / "02_valkey_cli_access.png",
        "Gambar 2. Bukti akses CLI Valkey (127.0.0.1:6379) menampilkan DBSIZE=100010 (100.009 kunci dataset + 1 kunci uji native), isi Hash doc:000001, indeks ZSET, dan INFO memory.",
        width_inches=6.1,
    )
    add_figure(
        doc,
        SCREENSHOTS_DIR / "03_dragonfly_cli_access.png",
        "Gambar 3. Bukti akses CLI DragonflyDB (127.0.0.1:6380) menampilkan DBSIZE=100010 (100.009 kunci dataset + 1 kunci uji native), isi Hash doc:000001, indeks ZSET, dan INFO memory.",
        width_inches=6.1,
    )

    add_heading_2(doc, "4.4 Skrip dan Prosedur Pengujian")
    add_body_paragraph(
        doc,
        "Skrip benchmark dibangun secara modular (src/dataset.py, src/metrics.py, src/benchmark_runner.py) dan "
        "diverifikasi terlebih dahulu dengan 6 unit test otomatis menggunakan pytest (tests/test_benchmark_components.py). "
        "Sebelum setiap pengulangan (Run 1, Run 2, Run 3), basis data dibersihkan penuh (FLUSHALL) agar kondisi awal "
        "setara. Lima jenis beban kerja yang diuji pada tiap pengulangan meliputi:",
    )
    add_bullet_item(doc, "Memuat 100.000 record lengkap (Hash + ZADD + SADD) dalam batch pipeline berukuran 1.000 record, diikuti perintah SAVE dan pengukuran memori/disk.", bold_prefix="1. Insert / Bulk Load (100.000 record): ")
    add_bullet_item(doc, "15.000 operasi HGETALL dengan pola akses Zipfian-like (70% hot-keys pada 10% data teratas, 30% acak seragam) menyerupai pola cache AI.", bold_prefix="2. Read by Key (15.000 operasi): ")
    add_bullet_item(doc, "200 query analitik yang menyaring 100 dokumen dalam rentang skor relevansi acak via ZRANGEBYSCORE, mengambil field via pipeline HMGET, lalu menghitung rata-rata jumlah token per kategori.", bold_prefix="3. Query Filter & Agregasi (200 query × 100 dokumen): ")
    add_bullet_item(doc, "15.000 pembaruan atribut relevance_score dan updated_at secara simultan pada Hash dan indeks Sorted Set.", bold_prefix="4. Update Metadata & Indeks (15.000 operasi): ")
    add_bullet_item(doc, "32.000 operasi campuran (80% HMGET embedding/fitur, 20% HSET update) dijalankan paralel oleh 16 worker thread untuk mensimulasikan layanan Feature Store inferensi AI.", bold_prefix="5. Concurrent AI Mixed Workload (16 Thread, 32.000 operasi): ")
    add_body_paragraph(
        doc,
        "Sebagai uji verifikasi tambahan guna memisahkan pengaruh latensi TCP relay Windows-WSL2 dan Python GIL, "
        "dilakukan pula benchmark native C antar-kontainer di dalam jaringan Docker (cache-net) menggunakan "
        "valkey-benchmark dengan 50 klien paralel, pipeline 16, dan 100.000 operasi SET serta GET.",
    )
    add_figure(
        doc,
        SCREENSHOTS_DIR / "04_benchmark_execution.png",
        "Gambar 4. Bukti eksekusi langsung skrip benchmark 3 pengulangan penuh pada Valkey dan DragonflyDB beserta hasil 6/6 unit test pytest.",
        width_inches=6.1,
    )
    add_figure(
        doc,
        SCREENSHOTS_DIR / "05_native_concurrency_benchmark.png",
        "Gambar 5. Bukti eksekusi uji konfirmasi konkurensi native intra-Docker (50 klien paralel, pipeline 16, 100.000 operasi SET & GET).",
        width_inches=6.1,
    )

    add_heading_2(doc, "4.5 Hasil Eksperimen Mentah dan Olahan (Tabel & Grafik)")
    add_body_paragraph(
        doc,
        "Tabel 3 menyajikan hasil olahan (rata-rata ± simpangan baku dari 3 pengulangan) untuk kelima beban kerja "
        "Python pada dataset 100.000 record AI, sedangkan Tabel 4 merangkum data mentah tiap pengulangan (Run 1–3) "
        "untuk transparansi dan audit reproduksibilitas.",
    )

    wl_labels = [
        ("bulk_insert", "Bulk Insert (100K Rec)"),
        ("read_by_key", "Read by Key (15K Ops)"),
        ("query_filter_agg", "Query Filter & Agg (200 Q)"),
        ("update", "Update (15K Ops)"),
        ("concurrent_ai_mixed", "AI Mixed (16 Thread, 32K)"),
    ]
    summary_rows: list[list[str]] = []
    for db_name in ("Valkey", "DragonflyDB"):
        for wl_key, wl_label in wl_labels:
            w = summary[db_name]["workloads"][wl_key]
            summary_rows.append(
                [
                    db_name,
                    wl_label,
                    f"{format_id_number(w['throughput_ops_s']['mean'], 1)} ± {format_id_number(w['throughput_ops_s']['std'], 1)}",
                    f"{format_id_number(w['duration_s']['mean'], 2)} ± {format_id_number(w['duration_s']['std'], 2)}",
                    format_id_number(w["latency_mean_ms"]["mean"], 3),
                    format_id_number(w["latency_p95_ms"]["mean"], 3),
                    format_id_number(w["latency_p99_ms"]["mean"], 3),
                ]
            )
    add_styled_table(
        doc,
        headers=["Basis Data", "Beban Kerja", "Throughput (ops/s)", "Durasi (s)", "Avg (ms)", "p95 (ms)", "p99 (ms)"],
        rows=summary_rows,
        col_widths_cm=[2.2, 3.6, 3.1, 2.0, 1.6, 1.7, 1.7],
        font_size_pt=9.0,
    )

    raw_table_rows: list[list[str]] = []
    for db_name in ("Valkey", "DragonflyDB"):
        for r in raw_runs[db_name]:
            w = r["workloads"]
            m = r["memory_and_storage"]
            raw_table_rows.append(
                [
                    f"{db_name} R{r['run']}",
                    f"{format_id_number(w['bulk_insert']['duration_s'], 2)} s ({format_id_number(w['bulk_insert']['throughput_ops_s'], 0)})",
                    format_id_number(w["read_by_key"]["throughput_ops_s"], 0),
                    format_id_number(w["query_filter_agg"]["throughput_ops_s"], 1),
                    format_id_number(w["update"]["throughput_ops_s"], 0),
                    format_id_number(w["concurrent_ai_mixed"]["throughput_ops_s"], 0),
                    f"{format_id_number(m['used_memory_mb'], 1)} / {format_id_number(m['disk_snapshot_mb'], 1)}",
                ]
            )
    add_body_paragraph(doc, "Tabel 4. Data Mentah Hasil Pengujian Per Pengulangan (Run 1 hingga Run 3):")
    add_styled_table(
        doc,
        headers=[
            "Run",
            "Bulk Insert (rec/s)",
            "Read (ops/s)",
            "Query (qps)",
            "Update (ops/s)",
            "Conc. 16T (ops/s)",
            "RAM / Disk (MB)",
        ],
        rows=raw_table_rows,
        col_widths_cm=[2.4, 3.0, 1.9, 1.8, 2.0, 2.2, 2.6],
        font_size_pt=8.8,
    )

    add_body_paragraph(
        doc,
        "Tabel 5. Perbandingan Konsumsi Memori, Penyimpanan Disk, dan Uji Konkurensi Native Intra-Docker (50 Klien, P=16):",
    )
    vm = summary["Valkey"]["memory_and_storage"]
    dm = summary["DragonflyDB"]["memory_and_storage"]
    add_styled_table(
        doc,
        headers=["Metrik Sumber Daya / Native Benchmark", "Valkey v9.2.2", "DragonflyDB v2.2.0", "Selisih / Catatan"],
        rows=[
            [
                "Used Memory Internal (100K Record)",
                f"{format_id_number(vm['used_memory_mb']['mean'], 2)} ± {format_id_number(vm['used_memory_mb']['std'], 2)} MB",
                f"{format_id_number(dm['used_memory_mb']['mean'], 2)} ± {format_id_number(dm['used_memory_mb']['std'], 2)} MB",
                "Valkey 9,4% lebih hemat RAM internal",
            ],
            [
                "Resident Memory / OS RSS",
                f"{format_id_number(vm['used_memory_rss_mb']['mean'], 2)} ± {format_id_number(vm['used_memory_rss_mb']['std'], 2)} MB",
                f"{format_id_number(dm['used_memory_rss_mb']['mean'], 2)} ± {format_id_number(dm['used_memory_rss_mb']['std'], 2)} MB",
                "Dragonfly pre-alokasi 12 I/O threads",
            ],
            [
                "Ukuran Snapshot Disk Tunggal (/data)",
                f"{format_id_number(vm['disk_snapshot_mb']['mean'], 2)} MB (AOF+RDB)",
                "36,45 MB / file (.dfs terkompresi)",
                "Dragonfly ~3,5x lebih hemat disk per snapshot",
            ],
            ["Native Intra-Docker SET (50c, P=16)", "806.451,62 req/s (p50 = 0,839 ms)", "628.930,81 req/s (p50 = 0,559 ms)", "Valkey throughput +28%; Dragonfly p50 -33%"],
            ["Native Intra-Docker GET (50c, P=16)", "1.388.889,00 req/s (p50 = 0,455 ms)", "787.401,56 req/s (p50 = 0,527 ms)", "Valkey unggul pada pipeline batching tinggi"],
        ],
        col_widths_cm=[4.5, 3.7, 3.8, 3.9],
        font_size_pt=9.0,
    )

    add_figure(doc, CHARTS_DIR / "01_throughput_comparison.png", "Gambar 6. Perbandingan rata-rata throughput (± simpangan baku) Valkey vs DragonflyDB untuk lima beban kerja.", width_inches=6.2)
    add_figure(doc, CHARTS_DIR / "02_latency_percentiles.png", "Gambar 7. Perbandingan latensi rata-rata, p95, dan p99 (ms) pada empat skenario operasi baca, update, agregasi, dan konkuren.", width_inches=6.1)
    add_figure(
        doc,
        CHARTS_DIR / "03_memory_and_disk.png",
        "Gambar 8. Perbandingan konsumsi RAM internal, OS RSS, Peak Memory, dan penyimpanan disk (/data) untuk 100.000 record AI. Catatan: nilai disk DragonflyDB (72,7 MB) merupakan rerata akumulasi file snapshot .dfs lintas 3 run (36,4 → 72,8 → 109,0 MB), dengan ukuran per snapshot tunggal 36,45 MB.",
        width_inches=5.9,
    )
    add_figure(doc, CHARTS_DIR / "04_run_stability.png", "Gambar 9. Grafik kestabilan waktu Bulk Insert dan throughput Concurrent AI Mixed pada Run 1, Run 2, dan Run 3.", width_inches=6.1)

    add_heading_2(doc, "4.6 Analisis Kritis dan Perbandingan dengan Literatur")
    add_body_paragraph(
        doc,
        "Hasil eksperimen lokal memperlihatkan temuan menarik yang sebagian berbeda dari klaim benchmark resmi "
        "DragonflyDB di literatur (di mana DragonflyDB sering dilaporkan mengungguli Redis/Valkey hingga beberapa "
        "kali lipat pada server Linux 32–64 core). Terdapat empat penjelasan teknis berbasis bukti log aktual:",
    )
    add_bullet_item(
        doc,
        "Log startup kontainer DragonflyDB secara eksplisit mencatat peringatan: \"Check if io_uring is disabled "
        "via /proc/sys/kernel/io_uring_disabled. Switching to epoll.\" Karena kernel WSL2 Windows 11 menonaktifkan "
        "Linux io_uring secara bawaan, DragonflyDB kehilangan keunggulan zero-copy async I/O-nya dan kembali memakai "
        "epoll yang sama seperti Valkey.",
        bold_prefix="1. Penonaktifan io_uring pada Kernel WSL2: ",
    )
    add_bullet_item(
        doc,
        "Pada uji Python dari Windows Host, setiap operasi tunggal mengalami latensi round-trip ~0,75–0,85 ms "
        "karena melewati jembatan port-forwarding Windows→WSL2 (wslrelay), diperberat oleh Python Global Interpreter "
        "Lock (GIL) pada uji 16 thread. Ketika lapisan ini dihilangkan melalui uji native intra-Docker (Gambar 5), "
        "throughput kedua basis data melonjak drastis dari ~5.000 ops/s menjadi 628.000 hingga 1.388.889 req/s.",
        bold_prefix="2. Dominasi Overhead Jaringan Windows-WSL2 dan Python GIL: ",
    )
    add_bullet_item(
        doc,
        "Literatur benchmark lama banyak membandingkan DragonflyDB dengan Redis 6/7.0. Pada eksperimen ini kita "
        "menggunakan Valkey v9.2.2 yang sudah membawa hash table cache-line aligned 64-byte dan inlined keys "
        "(Valkey Project, 2025). Hasilnya terbukti nyata: untuk 100.000 record Hash + ZSET, Valkey v9.2.2 hanya "
        "memakai 109,09 MB RAM internal (lebih hemat 9,4% dibanding DragonflyDB 120,38 MB yang mengalokasikan "
        "overhead 12 shard thread sejak awal), dan unggul pada throughput batch pipeline (-P 16).",
        bold_prefix="3. Lompatan Efisiensi Valkey v9.2.2 vs Redis Lama: ",
    )
    add_bullet_item(
        doc,
        "Pada Run 1, Bulk Insert Valkey sangat cepat (4,23 detik / 23.661 rec/s), namun melambat pada Run 2–3 "
        "(10,57–11,40 detik) akibat penulisan ulang AOF ke disk virtual WSL2 (~130 MB). Sebaliknya, DragonflyDB "
        "menghasilkan snapshot .dfs terkompresi hanya 36,45 MB per eksekusi SAVE (3,5× lebih hemat ruang disk) "
        "dan mencatat latensi median penulisan (SET p50 = 0,559 ms) 33% lebih rendah pada uji native, meski "
        "perlu kebijakan rotasi file snapshot karena tiap SAVE menyimpan file ber-timestamp baru (36,45 → 72,75 → 109,05 MB).",
        bold_prefix="4. Trade-off Persistensi AOF Valkey vs Snapshot .dfs DragonflyDB: ",
    )

    # ==================== BAB 5 ====================
    add_heading_1(doc, "5. Analisis Kebutuhan Sistem AI dan Studi Kasus")
    add_heading_2(doc, "5.1 Pemetaan terhadap Lima Kebutuhan Pipeline AI")
    add_body_paragraph(
        doc,
        "Sistem AI produksi terdiri dari beberapa lapisan penyimpanan dengan karakteristik akses yang berbeda. "
        "Tabel 6 memetakan kecocokan Valkey v9.2.2 dan DragonflyDB v2.2.0 pada lima kebutuhan utama pipeline AI "
        "disertai rekomendasi arsitektur berbasis bukti literatur dan hasil eksperimen.",
    )
    add_styled_table(
        doc,
        headers=["Kebutuhan Pipeline AI", "Evaluasi Valkey v9.2.2", "Evaluasi DragonflyDB v2.2.0", "Rekomendasi"],
        rows=AI_NEEDS_ROWS,
        col_widths_cm=[3.0, 4.3, 4.3, 4.3],
        font_size_pt=9.0,
    )

    add_heading_2(doc, "5.2 Studi Kasus: Chatbot Layanan Akademik IT Del Berbasis RAG")
    add_body_paragraph(
        doc,
        "Sebagai studi kasus konkret, bayangkan pengembangan \"DelBot\"—sebuah Chatbot Layanan Akademik Institut "
        "Teknologi Del berbasis Retrieval-Augmented Generation (RAG) yang membantu mahasiswa S1 Sistem Informasi, "
        "Informatika, dan program studi lainnya menanyakan peraturan akademik, jadwal KRS, silabus mata kuliah "
        "12S3102 Basis Data Lanjut, prosedur KP/TA, serta panduan beasiswa secara real-time 24/7.",
    )
    add_body_paragraph(
        doc,
        "Tantangan utama DelBot di lingkungan kampus adalah lonjakan trafik serentak (burst traffic) menjelang "
        "masa perwalian KRS dan ujian, tingginya biaya pemanggilan API LLM apabila pertanyaan berulang dijawab "
        "dari awal, serta kebutuhan menjaga konteks percakapan multi-giliran (multi-turn memory) tiap mahasiswa. "
        "Berdasarkan prinsip polyglot persistence, kombinasi arsitektur basis data yang paling optimal adalah:",
    )
    add_bullet_item(
        doc,
        "Menyimpan dokumen resmi peraturan akademik, katalog mata kuliah, dan log audit permanen sebagai source "
        "of truth relasional yang transaksional dan konsisten penuh (ACID).",
        bold_prefix="1. PostgreSQL + Object Storage (MinIO/S3): ",
    )
    add_bullet_item(
        doc,
        "Menyimpan potongan dokumen (chunks) beserta vektor embedding 768–1536 dimensi untuk pencarian semantik "
        "top-k yang mendukung filter metadata kompleks seperti tahun kurikulum, fakultas, dan program studi "
        "(Lewis et al., 2020; Pan et al., 2024).",
        bold_prefix="2. Vector Database Khusus (Qdrant) atau Valkey dengan modul valkey-search: ",
    )
    add_bullet_item(
        doc,
        "Dipilih sebagai lapisan memori kecepatan tinggi untuk tiga fungsi kritis: (a) Semantic Cache guna "
        "menyimpan pasangan embedding pertanyaan yang sering muncul (mis. \"batas SKS KRS\") beserta jawaban LLM "
        "sehingga menekan biaya token hingga 60–80% dan memangkas latensi dari ~2 detik menjadi <5 ms; "
        "(b) Short-Term Session & Agent Memory menggunakan struktur Hash dengan fitur Hash Field Expiration "
        "Valkey 9.0 agar riwayat percakapan otomatis kedaluwarsa setelah 30 menit; dan (c) Rate Limiter per NIM "
        "mahasiswa. Valkey direkomendasikan sebagai pilihan utama untuk infrastruktur kampus IT Del karena "
        "berlisensi murni open-source BSD-3-Clause, hemat RAM pada server berkapasitas sedang (109 MB untuk "
        "100.000 record), dan sangat stabil pada kontainer Docker. Apabila di masa depan DelBot berkembang "
        "menjadi platform AI terpadu seluruh layanan kampus di atas satu server bare-metal Linux 32+ core dengan "
        "io_uring aktif, migrasi ke DragonflyDB dapat dilakukan tanpa mengubah satu baris kode pun karena "
        "kesamaan protokol RESP.",
        bold_prefix="3. Valkey v9.2.2 (Rekomendasi Utama Lapisan Real-Time & Semantic Cache): ",
    )

    # ==================== BAB 6 ====================
    add_heading_1(doc, "6. Kesimpulan dan Kendala yang Dihadapi")
    add_heading_2(doc, "6.1 Kesimpulan")
    add_bullet_item(
        doc,
        "Baik Valkey v9.2.2 maupun DragonflyDB v2.2.0 merupakan basis data in-memory key-value berkinerja "
        "tinggi yang 100% kompatibel dengan protokol Redis/RESP dan mampu mencapai ratusan ribu hingga >1,3 juta "
        "operasi per detik pada pengujian jaringan lokal Linux intra-Docker.",
    )
    add_bullet_item(
        doc,
        "Pada lingkungan kontainer Docker di Windows 11/WSL2 (tanpa Linux io_uring) dengan 100.000 record AI, "
        "Valkey v9.2.2 unggul dalam efisiensi memori internal (109,09 MB vs 120,38 MB), konsistensi throughput "
        "pembacaan/agregasi, dan throughput GET native pipelined (1,39 juta req/s). Sebaliknya, DragonflyDB "
        "v2.2.0 unggul signifikan pada efisiensi penyimpanan snapshot disk (~36,45 MB vs 130,18 MB, hemat 3,5×) "
        "serta mencatat latensi penulisan median lebih rendah (SET p50 = 0,559 ms vs 0,839 ms) pada uji native.",
    )
    add_bullet_item(
        doc,
        "Untuk ekosistem AI modern, keduanya sangat ideal sebagai Online Feature Store, Semantic Cache RAG, dan "
        "Memori Agen AI. Pilih Valkey bila mengutamakan lisensi murni open-source (BSD-3-Clause), kematangan "
        "skala horizontal (Valkey Cluster), dan dukungan cloud luas; pilih DragonflyDB bila menjalankan beban "
        "konkurensi sangat masif secara vertikal pada server bare-metal Linux multi-core dengan io_uring aktif.",
    )

    add_heading_2(doc, "6.2 Kendala yang Dihadapi dan Solusi")
    add_bullet_item(
        doc,
        "Pada tahap awal, Docker Desktop gagal menjalankan Linux Engine karena WSL belum terpasang dan opsi "
        "AutoStart pada settings-store.json bernilai false. Solusi: mengaktifkan WSL 3.0.5.0 dan menyetel "
        "AutoStart=true agar layanan kontainer otomatis aktif.",
        bold_prefix="1. Kendala Inisialisasi Docker Desktop & WSL2: ",
    )
    add_bullet_item(
        doc,
        "Koneksi jaringan Wi-Fi lokal memiliki latensi tinggi (~1,5–2,3 detik) sehingga unduhan langsung dari "
        "Docker Hub (auth.docker.io) dan blob CDN ghcr.io mengalami TLS handshake timeout. Solusi: menarik "
        "image resmi Valkey dari AWS Public ECR (public.ecr.aws/valkey/valkey:alpine) serta mengunduh rilis "
        "resmi binary Linux x86_64 DragonflyDB v2.2.0 dari GitHub Releases dan merakit container image "
        "reproducible melalui dragonfly-build/Dockerfile.",
        bold_prefix="2. Kendala Timeout Jaringan ke Docker Hub & GHCR: ",
    )
    add_bullet_item(
        doc,
        "Kernel WSL2 menonaktifkan io_uring secara default sehingga DragonflyDB beralih ke epoll, dan akses "
        "TCP Windows Host→WSL2 menambah overhead ~0,75 ms. Solusi: menambahkan uji konfirmasi native C "
        "intra-Docker (valkey-benchmark) dan mendokumentasikan analisis perbedaan ini secara transparan.",
        bold_prefix="3. Keterbatasan Kernel WSL2 (io_uring) dan Overhead TCP Relay: ",
    )

    # ==================== BAB 7 ====================
    add_heading_1(doc, "7. Kontribusi Anggota dan Pernyataan Penggunaan AI Generatif")
    add_heading_2(doc, "7.1 Kontribusi Setiap Anggota Kelompok")
    add_styled_table(
        doc,
        headers=["Anggota Kelompok", "Peran Utama", "Rincian Kontribusi"],
        rows=[
            [
                "Boy Simamora\n(12S24016)",
                "Penanggung Jawab Utama Valkey",
                "• Troubleshooting & konfigurasi Docker Desktop (WSL2) dan docker-compose.yml.\n"
                "• Kajian literatur mendalam Valkey v9.2.2 (Dimensi 1–7) dan verifikasi referensi DOI.\n"
                "• Eksekusi pengujian, pengambilan bukti CLI/benchmark Valkey, serta penyusunan analisis "
                "komparatif dan studi kasus RAG bersama.",
            ],
            [
                "Maxwell Rumahorbo\n(12S24037)",
                "Penanggung Jawab Utama DragonflyDB",
                "• Penyiapan build image resmi DragonflyDB v2.2.0 (Dockerfile, ulimit memlock, healthcheck).\n"
                "• Kajian literatur mendalam DragonflyDB v2.2.0 (Dash Table, VLL, io_uring, DSAL — Dimensi 1–7).\n"
                "• Eksekusi pengujian, pengambilan bukti CLI/benchmark DragonflyDB, serta penyusunan analisis "
                "komparatif, pemetaan kebutuhan AI, dan evaluasi kendala bersama.",
            ],
        ],
        col_widths_cm=[3.8, 3.6, 8.5],
        font_size_pt=9.8,
    )

    add_heading_2(doc, "7.2 Pernyataan Penggunaan AI Generatif")
    add_body_paragraph(
        doc,
        "Sesuai kebijakan integritas akademik Mata Kuliah 12S3102 Basis Data Lanjut Institut Teknologi Del, "
        "Kelompok 2 menyatakan secara transparan bahwa kami memanfaatkan alat bantu AI generatif (Antigravity / "
        "Google Gemini) dalam pengerjaan tugas ini dengan batasan sebagai berikut:",
    )
    add_bullet_item(doc, "Membantu troubleshooting kendala instalasi Docker Desktop (WSL2 & timeout jaringan), perancangan struktur modular skrip benchmark Python (src/dataset.py, src/metrics.py, src/benchmark_runner.py), pembuatan skrip visualisasi grafik matplotlib, serta penyuntingan kerangka dan tata bahasa laporan.", bold_prefix="Bagian yang Dibantu AI: ")
    add_bullet_item(doc, "Seluruh angka performansi, konsumsi RAM/disk, log konsol mentah, dan tangkapan layar merupakan hasil eksekusi asli yang benar-benar dijalankan pada kontainer Valkey v9.2.2 dan DragonflyDB v2.2.0 di mesin lokal. Tidak ada data eksperimen yang direkayasa. Seluruh 13 referensi ilmiah diverifikasi langsung judul, penulis, tahun, dan DOI/URL resminya, serta kode sumber diuji ulang menggunakan pytest (6/6 lulus) dan skrip verifikasi Docker (11/11 lulus).", bold_prefix="Verifikasi dan Validasi Mandiri: ")

    # ==================== BAB 8: DAFTAR PUSTAKA & LAMPIRAN ====================
    doc.add_page_break()
    add_heading_1(doc, "8. Daftar Pustaka (Gaya APA)")
    for ref in APA_REFERENCES:
        add_apa_reference(doc, ref)

    add_heading_1(doc, "9. Lampiran: Tautan dan Struktur Repositori GitHub")
    add_body_paragraph(
        doc,
        f"Seluruh kode sumber, konfigurasi Docker Compose, unit test, data mentah hasil benchmark (JSON & CSV), "
        f"grafik beresolusi tinggi, tangkapan layar bukti pengujian, serta laporan ini tersedia untuk direproduksi "
        f"ulang pada repositori GitHub resmi Kelompok 2: {GITHUB_URL}",
    )
    add_code_block(
        doc,
        "Projek-Akhir-BasdatLan/\n"
        "├── .github/workflows/ci.yml        # Pipeline CI otomatis menjalankan pytest & validasi grafik\n"
        "├── .env.example                    # Templat variabel lingkungan (bind 127.0.0.1 & port host)\n"
        "├── docker-compose.yml              # Orkestrasi Valkey v9.2.2 (6379) & DragonflyDB v2.2.0 (6380)\n"
        "├── docker-compose.local-build.yml  # Override opsional untuk build lokal image DragonflyDB\n"
        "├── dragonfly-build/                # Dockerfile & konfigurasi rilis Linux x86_64 DragonflyDB\n"
        "├── requirements.txt                # Dependensi Python (redis, numpy, matplotlib, pytest, docx)\n"
        "├── scripts/\n"
        "│   └── test-databases.ps1          # Skrip verifikasi 11/11 koneksi, CRUD, & isolasi port\n"
        "├── src/\n"
        "│   ├── dataset.py                  # Generator deterministik 100.000 record AI + embedding 64D\n"
        "│   ├── metrics.py                  # Perhitungan statistik persentil latensi & format angka\n"
        "│   ├── benchmark_runner.py         # Runner 3 pengulangan penuh Valkey vs DragonflyDB\n"
        "│   ├── generate_charts.py          # Generator 4 grafik perbandingan 300 DPI (artifacts/charts/)\n"
        "│   ├── capture_screenshots.py      # Pengambil 5 bukti tangkapan layar (artifacts/screenshots/)\n"
        "│   └── build_report.py             # Generator laporan Deliverable 1 (docs/)\n"
        "├── tests/\n"
        "│   └── test_benchmark_components.py # 9 unit test TDD (pytest)\n"
        "├── results/                        # Data mentah & ringkasan eksperimen (JSON, CSV, native logs)\n"
        "├── artifacts/\n"
        "│   ├── charts/                     # 01–04 grafik perbandingan PNG 300 DPI\n"
        "│   └── screenshots/                # 01–05 tangkapan layar bukti instalasi, CLI, & benchmark\n"
        "└── docs/\n"
        "    ├── BDL_Kelompok2_Laporan.docx       # Laporan final Deliverable 1 (Word A4, 12 pt, spasi 1,5)\n"
        "    ├── BDL_Kelompok2_Laporan.pdf        # Laporan final Deliverable 1 (PDF)\n"
        "    ├── BDL_Kelompok02_PaperJICSA.docx   # Paper jurnal JICSA Deliverable 2 (.docx)\n"
        "    ├── BDL_Kelompok02_PaperJICSA.pdf    # Paper jurnal JICSA Deliverable 2 (.pdf)\n"
        "    └── W14S01_Tugas_Benchmark_NoSQL_AI.pdf # Modul spesifikasi & rubrik tugas\n",
    )

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_OUT))
    print("Saved Word report:", DOCX_OUT)
    return DOCX_OUT


def export_docx_to_pdf_via_word(docx_path: Path, pdf_path: Path) -> Path:
    """Export .docx to .pdf using installed Microsoft Word COM automation for exact layout fidelity."""
    ps_script = (
        "$word = New-Object -ComObject Word.Application; "
        "$word.Visible = $false; "
        "$word.DisplayAlerts = 0; "
        "try { "
        f"  $doc = $word.Documents.Open('{str(docx_path)}'); "
        f"  $doc.SaveAs([ref]'{str(pdf_path)}', [ref]17); "
        "  $doc.Close([ref]$false); "
        "} finally { "
        "  $word.Quit(); "
        "}"
    )
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    if proc.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Word PDF export failed: {proc.stderr or proc.stdout}")
    print("Exported PDF report:", pdf_path)
    return pdf_path


if __name__ == "__main__":
    docx_file = build_docx_report()
    export_docx_to_pdf_via_word(docx_file, PDF_OUT)
