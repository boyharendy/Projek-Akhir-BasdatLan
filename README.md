# Benchmark Basis Data NoSQL untuk Kebutuhan AI: Valkey vs DragonflyDB

[![CI](https://github.com/boyharendy/Projek-Akhir-BasdatLan/actions/workflows/ci.yml/badge.svg)](https://github.com/boyharendy/Projek-Akhir-BasdatLan/actions/workflows/ci.yml)

**Mata Kuliah:** 12S3102 Basis Data Lanjut — Fakultas Informatika dan Teknik Elektro (FITE), Institut Teknologi Del  
**Program Studi:** S1 Sistem Informasi  
**Kelompok 2:**
- **Boy Simamora (`12S24016`)** — Penanggung Jawab Utama **Valkey**
- **Maxwell Rumahorbo (`12S24037`)** — Penanggung Jawab Utama **DragonflyDB**

---

## Ringkasan Proyek

Repositori ini menyajikan benchmark komparatif dan kajian arsitektur antara **Valkey v9.2.2** dan **DragonflyDB v2.2.0** menggunakan dataset relevan AI deterministik (**100.000 record** dokumen akademik + vektor *embedding* 64-dimensi `float32`) dengan **3 kali pengulangan eksperimen**.

Struktur repositori dipisahkan secara jelas menjadi empat bagian utama:
1. **Kode & Pengujian Otomatis (`src/`, `tests/`, `scripts/`, `.github/workflows/`):** Generator dataset, runner benchmark, skrip verifikasi kontainer, generator grafik/laporan, serta pipeline CI `pytest`.
2. **Data Hasil Eksperimen (`results/`):** Hasil mentah 3 pengulangan (`JSON`), tabel ringkasan (`CSV`), sampel 100 record dataset, spesifikasi mesin uji, dan log `valkey-benchmark` native.
3. **Artefak Visual (`artifacts/`):** Grafik perbandingan 300 DPI (`artifacts/charts/`, dibuat otomatis dari `results/raw_benchmark_results.json`) serta bukti tangkapan layar eksekusi kontainer/CLI (`artifacts/screenshots/`).
4. **Dokumen Penilaian (`docs/`):** Laporan akhir **Deliverable 1** ([docs/BDL_Kelompok2_Laporan.docx](docs/BDL_Kelompok2_Laporan.docx) & [docs/BDL_Kelompok2_Laporan.pdf](docs/BDL_Kelompok2_Laporan.pdf)), paper jurnal **Deliverable 2** ([docs/BDL_Kelompok02_PaperJICSA.docx](docs/BDL_Kelompok02_PaperJICSA.docx) & [docs/BDL_Kelompok02_PaperJICSA.pdf](docs/BDL_Kelompok02_PaperJICSA.pdf)), beserta modul spesifikasi tugas.

---

## Ringkasan Hasil Eksperimen (100.000 Record AI, 3 Pengulangan)

| Beban Kerja | Valkey v9.2.2 (Mean ± Std) | DragonflyDB v2.2.0 (Mean ± Std) |
| :--- | :---: | :---: |
| **Bulk Insert (100K Record)** | `13.962,8 ± 8.406,1 rec/s` (`8,73 s`) | `8.211,6 ± 1.289,8 rec/s` (`12,40 s`) |
| **Read by Key (15K Ops)** | `1.307,3 ± 136,4 ops/s` (avg `0,765 ms`, p99 `1,748 ms`) | `1.194,3 ± 211,4 ops/s` (avg `0,849 ms`, p99 `2,596 ms`) |
| **Query Filter & Agregasi (200 Q)** | `187,1 ± 10,8 qps` (avg `5,351 ms`, p99 `8,177 ms`) | `161,4 ± 7,2 qps` (avg `6,197 ms`, p99 `12,533 ms`) |
| **Update Metadata & Indeks (15K)** | `1.299,1 ± 56,2 ops/s` (avg `0,765 ms`, p99 `2,139 ms`) | `1.195,4 ± 283,8 ops/s` (avg `0,868 ms`, p99 `2,203 ms`) |
| **AI Mixed Konkuren (16 Thread)** | `5.157,9 ± 93,1 ops/s` (avg `3,030 ms`, p99 `8,537 ms`) | `4.731,0 ± 563,5 ops/s` (avg `3,270 ms`, p99 `11,447 ms`) |
| **RAM Internal (Used / RSS)** | `109,09 MB` / `121,00 MB` | `120,38 MB` / `152,87 MB` |
| **Disk Snapshot (`/data`)** | `130,18 MB` (AOF + RDB) | **`36,45 MB` / snapshot** (`.dfs` terkompresi) |
| **Native Intra-Docker `SET` (50c, P=16)** | `806.451,6 req/s` (p50 `0,839 ms`) | `628.930,8 req/s` (**p50 `0,559 ms`**) |
| **Native Intra-Docker `GET` (50c, P=16)** | **`1.388.889,0 req/s`** (p50 `0,455 ms`) | `787.401,6 req/s` (p50 `0,527 ms`) |

---

## Cara Menjalankan Ulang (Reproduksibilitas)

### 1. Prasyarat & Konfigurasi Lingkungan
- Docker Desktop (WSL2 Engine aktif) + Docker Compose v2+
- Python 3.11+

```powershell
# Salin templat variabel lingkungan (.env tidak dilacak Git)
Copy-Item .env.example .env

# Pasang dependensi Python
pip install -r requirements.txt
```

### 2. Menjalankan & Memverifikasi Kontainer Valkey + DragonflyDB
> **Catatan:** Secara default `docker-compose.yml` langsung menarik image resmi `public.ecr.aws/valkey/valkey:alpine` dan `docker.dragonflydb.io/dragonflydb/dragonfly:v2.2.0`. Jika jaringan lokal terkendala mengakses registry DragonflyDB, tersedia override `docker-compose.local-build.yml` untuk merakit image lokal dari `dragonfly-build/`.

```powershell
# Jalankan kedua kontainer
docker compose up -d

# (Opsional) Build lokal DragonflyDB bila registry eksternal terhambat
# docker compose -f docker-compose.yml -f docker-compose.local-build.yml up -d --build

# Verifikasi koneksi, CRUD, isolasi port (6379 vs 6380), & persistensi (11/11 tes)
powershell -ExecutionPolicy Bypass -File .\scripts\test-databases.ps1
```

### 3. Menjalankan Unit Test, Benchmark, & Generator Artefak

| Perintah Eksekusi | Fungsi | Berkas yang Dihasilkan / Diverifikasi |
| :--- | :--- | :--- |
| `pytest -v` | Menjalankan 9 unit test TDD (determinisme dataset, metrik persentil, format angka, & struktur path) | Memverifikasi `src/dataset.py`, `src/metrics.py`, dan path generator |
| `python -u -m src.benchmark_runner` | Menjalankan benchmark 100.000 record × 3 pengulangan penuh pada Valkey & DragonflyDB | `results/raw_benchmark_results.json`, `results/summary_benchmark.csv`, `results/dataset_sample_100.json`, `results/environment_info.json` |
| `python -m src.generate_charts` | Membuat otomatis grafik perbandingan 300 DPI dari `results/raw_benchmark_results.json` | `artifacts/charts/01_throughput_comparison.png` s.d. `04_run_stability.png` |
| `python -m src.capture_screenshots` | Mengambil ulang bukti tangkapan layar eksekusi Docker, CLI, dan benchmark aktif | `artifacts/screenshots/01_docker_and_healthcheck.png` s.d. `05_native_concurrency_benchmark.png` |
| `python -m src.build_report` | Merakit otomatis draf laporan Word dari data `results/` & `artifacts/` lalu mengekspor PDF (via MS Word) | `docs/BDL_Kelompok2_Laporan.docx`, `docs/BDL_Kelompok2_Laporan.pdf` |

---

## Struktur Repositori

```text
Projek-Akhir-BasdatLan/
├── .github/workflows/ci.yml        # GitHub Actions CI: otomatis menjalankan pytest & validasi generator grafik
├── .env.example                    # Templat konfigurasi port & bind localhost (salin ke .env)
├── docker-compose.yml              # Konfigurasi kontainer Valkey v9.2.2 (6379) & DragonflyDB v2.2.0 (6380)
├── docker-compose.local-build.yml  # Override opsional build lokal DragonflyDB
├── dragonfly-build/                # Dockerfile & entrypoint rilis Linux x86_64 DragonflyDB
├── requirements.txt                # Daftar pustaka Python
├── scripts/
│   └── test-databases.ps1          # Skrip uji kesehatan kontainer, CRUD RESP, & isolasi port (11/11 tes)
├── src/                            # Kode sumber benchmark & generator artefak otomatis
│   ├── dataset.py                  # Generator deterministik 100.000 record AI + vektor float32 64D
│   ├── metrics.py                  # Statistik persentil latensi, agregasi multi-run, & format angka Indonesia
│   ├── benchmark_runner.py         # Runner benchmark 5 beban kerja × 3 pengulangan
│   ├── generate_charts.py          # Generator otomatis 4 grafik 300 DPI -> artifacts/charts/
│   ├── capture_screenshots.py      # Generator bukti tangkapan layar CLI/Docker -> artifacts/screenshots/
│   ├── report_content.py           # Materi profil literatur Dimensi 1–7, matriks AI, & daftar pustaka APA
│   ├── report_styles.py            # Utilitas pemformatan dokumen Word A4
│   └── build_report.py             # Generator otomatis dokumen laporan -> docs/
├── tests/
│   └── test_benchmark_components.py # 9 unit test TDD (pytest)
├── results/                        # Data eksperimen penting (JSON mentah 3-run, CSV ringkasan, sampel, log native)
├── artifacts/
│   ├── charts/                     # 4 grafik perbandingan PNG 300 DPI
│   └── screenshots/                # 5 bukti tangkapan layar instalasi Docker, CLI, & eksekusi benchmark
└── docs/
    ├── BDL_Kelompok2_Laporan.docx       # Laporan final Deliverable 1 (.docx)
    ├── BDL_Kelompok2_Laporan.pdf        # Laporan final Deliverable 1 (.pdf)
    ├── BDL_Kelompok02_PaperJICSA.docx   # Paper jurnal JICSA Deliverable 2 (.docx)
    ├── BDL_Kelompok02_PaperJICSA.pdf    # Paper jurnal JICSA Deliverable 2 (.pdf)
    └── W14S01_Tugas_Benchmark_NoSQL_AI.pdf # Modul soal & rubrik penilaian
```
