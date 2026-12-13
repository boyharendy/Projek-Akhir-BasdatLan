# Benchmark Basis Data NoSQL untuk Kebutuhan AI: Valkey vs DragonflyDB

**Mata Kuliah:** 12S3102 Basis Data Lanjut — Fakultas Informatika dan Teknik Elektro (FITE), Institut Teknologi Del  
**Program Studi:** S1 Sistem Informasi  
**Kelompok 2:**
- **Boy Simamora (`12S24016`)** — Penanggung Jawab Utama **Valkey**
- **Maxwell Rumahorbo (`12S24037`)** — Penanggung Jawab Utama **DragonflyDB**

---

## Ringkasan Proyek

Repositori ini berisi seluruh konfigurasi infrastruktur Docker, generator dataset AI deterministik (**100.000 record** dokumen akademik + vektor *embedding* 64-dimensi `float32`), skrip benchmark otomatis (3 kali pengulangan), unit test TDD (`pytest`), data mentah & olahan, grafik perbandingan 300 DPI, tangkapan layar bukti eksekusi, serta dokumen laporan **Deliverable 1** (`BDL_Kelompok2_Laporan.docx` & `BDL_Kelompok2_Laporan.pdf`).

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

## Cara Menjalankan Ulang (Reproduksibilitas)

### 1. Prasyarat
- Docker Desktop (WSL2 Engine aktif) + Docker Compose v2/v5
- Python 3.11+ (`pip install -r requirements.txt`)

### 2. Menjalankan Valkey & DragonflyDB
> **Catatan:** Secara default `docker-compose.yml` langsung menarik image resmi `public.ecr.aws/valkey/valkey:alpine` dan `docker.dragonflydb.io/dragonflydb/dragonfly:v2.2.0` sehingga dapat dijalankan langsung di mesin mana pun. Apabila jaringan lokal mengalami kendala akses ke `docker.dragonflydb.io`, tersedia override `docker-compose.local-build.yml` untuk merakit image dari rilis resmi Linux x86_64 di `dragonfly-build/`.

```powershell
# Jalankan kedua kontainer (menggunakan image resmi langsung)
docker compose up -d

# (Opsional) Jika merakit image DragonflyDB secara lokal dari dragonfly-build/
# docker compose -f docker-compose.yml -f docker-compose.local-build.yml up -d --build

# Verifikasi koneksi, CRUD, isolasi port (6379 vs 6380), & persistensi (11/11 tes)
powershell -ExecutionPolicy Bypass -File .\test-databases.ps1
```

### 3. Menjalankan Unit Test & Benchmark 100.000 Record
```powershell
# Pasang dependensi Python
pip install -r requirements.txt

# Jalankan unit test TDD (8/8 passed)
pytest -v

# Jalankan benchmark penuh 3 pengulangan (menyimpan ke results/)
python -u -m src.benchmark_runner

# Buat ulang 4 grafik perbandingan 300 DPI (charts/)
python -m src.generate_charts

# Ambil ulang tangkapan layar bukti eksekusi (screenshots/)
python -m src.capture_screenshots

# Bangun ulang laporan Deliverable 1 (.docx dan .pdf)
python -m src.build_report
```

## Struktur Repositori

- `docker-compose.yml`, `docker-compose.local-build.yml`, `.env`, `dragonfly-build/` — Konfigurasi kontainer Valkey v9.2.2 (`127.0.0.1:6379`) dan DragonflyDB v2.2.0 (`127.0.0.1:6380`).
- `src/` — Generator dataset AI 100.000 record (`dataset.py`), statistik (`metrics.py`), runner benchmark (`benchmark_runner.py`), pembuat grafik (`generate_charts.py`), pengambil bukti screenshot (`capture_screenshots.py`), dan generator laporan (`build_report.py`).
- `tests/` — Unit test otomatis (`test_benchmark_components.py`).
- `results/` — Data mentah (`raw_benchmark_results.json`), ringkasan (`summary_benchmark.csv`), sampel dataset (`dataset_sample_100.json`), spesifikasi lingkungan (`environment_info.json`), dan log konsol.
- `charts/` — 4 grafik perbandingan PNG 300 DPI.
- `screenshots/` — 5 tangkapan layar bukti instalasi Docker, akses CLI Valkey & DragonflyDB, serta eksekusi benchmark.
- `BDL_Kelompok2_Laporan.docx` & `BDL_Kelompok2_Laporan.pdf` — Laporan akhir **Deliverable 1**.
