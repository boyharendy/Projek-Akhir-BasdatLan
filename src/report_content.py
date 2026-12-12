"""Structured Indonesian academic prose, comparison matrices, and verified APA references."""

from __future__ import annotations

VALKEY_PROFILES: list[tuple[str, str]] = [
    (
        "Dimensi 1 — Tujuan dan Latar Belakang",
        "Valkey adalah basis data in-memory key-value bersumber terbuka (open-source) yang dinaungi oleh "
        "Linux Foundation. Proyek ini lahir pada Maret 2024 sebagai fork komunitas resmi dari Redis 7.2.4 "
        "setelah Redis Inc. mengubah lisensinya dari BSD-3-Clause ke lisensi ganda source-available (RSALv2/SSPLv1). "
        "Didukung oleh konsorsium industri besar seperti Amazon Web Services (AWS), Google Cloud, Oracle, "
        "Ericsson, dan Snap, Valkey dirancang untuk mempertahankan keberlanjutan perangkat lunak caching, "
        "message broker, dan penyimpanan struktur data berlatensi sub-milidetik yang sepenuhnya bebas dari "
        "vendor lock-in sekaligus memodernisasi mesin internalnya (Valkey Project, 2025).",
    ),
    (
        "Dimensi 2 — Model Data",
        "Valkey menerapkan model data key-value multi-struktur yang bersifat schema-less sekaligus schema-flexible. "
        "Nilai (value) yang terikat pada sebuah kunci tidak terbatas pada string biner, melainkan mencakup "
        "Hash (ideal untuk objek fitur dan metadata semi-terstruktur), List, Set, Sorted Set (ZSET), Stream, "
        "Bitmap, HyperLogLog, dan indeks Geospasial. Mulai versi Valkey 9.0, pengembang menambahkan fitur "
        "Hash Field Expiration yang memungkinkan masa berlaku (TTL) ditetapkan pada tiap field individual "
        "di dalam Hash tanpa harus memecah objek menjadi banyak kunci. Melalui modul resmi valkey-json dan "
        "valkey-search, Valkey juga mendukung dokumen JSON dan vektor embedding berdimensi tinggi (Valkey Project, 2025).",
    ),
    (
        "Dimensi 3 — Struktur Penyimpanan dan Arsitektur",
        "Secara historis, inti eksekusi perintah Valkey menggunakan model single-threaded event-loop berbasis "
        "epoll/kqueue untuk menghindari overhead penguncian (lock contention). Namun sejak Valkey 8.0 dan 9.x, "
        "arsitekturnya berevolusi signifikan: pembacaan soket jaringan, parsing protokol RESP, dan serialisasi "
        "balasan dilepas ke multi-threaded I/O asinkron, sementara eksekusi mutasi memori tetap terisolasi secara "
        "atomik. Struktur hash table internal telah dirombak menjadi cache-line aligned (blok 64-byte) dengan "
        "inlined keys pada dictEntry untuk menekan CPU cache miss dan menghemat overhead memori per kunci hingga "
        "~37,5% dibandingkan Redis 7.2. Untuk persistensi, Valkey menyediakan snapshot RDB berbasis fork() "
        "(Copy-on-Write) serta Append-Only File (AOF). Distribusi data dikelola oleh Valkey Cluster menggunakan "
        "16.384 hash slots, migrasi slot atomik, dan dukungan klaster hingga 2.000 node.",
    ),
    (
        "Dimensi 4 — Bahasa Query dan API",
        "Interaksi dengan Valkey menggunakan protokol biner-aman RESP2 dan RESP3 melalui perintah eksplisit "
        "(command-based API) seperti GET, HSET, ZRANGEBYSCORE, dan XADD. Meskipun tidak menggunakan SQL "
        "deklaratif, API berbasis perintah sangat cepat dipelajari dan minim overhead parsing. Valkey mendukung "
        "eksekusi skrip sisi server menggunakan Lua dan Valkey Functions untuk logika atomik yang kompleks. "
        "Untuk pencarian sekunder dan pencarian vektor (ANN/KNN), modul resmi valkey-search (C++) menyediakan "
        "perintah FT.CREATE, FT.SEARCH, dan FT.HYBRID yang mendukung indeks HNSW dan FLAT atas tipe Hash dan JSON.",
    ),
    (
        "Dimensi 5 — Konsistensi dan Transaksi",
        "Dalam perspektif Teorema CAP (Gilbert & Lynch, 2002; Brewer, 2012), konfigurasi klaster dan replikasi "
        "default Valkey bersifat asinkron sehingga lebih condong ke Availability dan Partition Tolerance (AP) "
        "dengan model eventual consistency (BASE; Pritchett, 2008). Pada kondisi network partition, pembaruan "
        "yang belum sempat dikirim ke replica dapat hilang saat failover, meskipun perintah WAIT dapat dipakai "
        "untuk meningkatkan jaminan semi-sinkron dengan konsekuensi latensi lebih tinggi. Transaksi didukung lewat "
        "blok MULTI/EXEC disertai optimistic concurrency control (WATCH). Blok ini menjamin atomisitas eksekusi "
        "dan isolasi, tetapi tidak menerapkan rollback otomatis ala ACID pada basis data relasional apabila "
        "terjadi kesalahan tipe data di tengah eksekusi perintah.",
    ),
    (
        "Dimensi 6 — Skalabilitas dan Ketersediaan",
        "Valkey unggul pada skalabilitas horizontal yang matang melalui Valkey Cluster (auto-sharding lintas "
        "primary-replica) dan ketersediaan tinggi melalui Valkey Sentinel untuk pemantauan, notifikasi, dan "
        "automatic failover pada topologi non-klaster. Pemulihan bencana (disaster recovery) mengandalkan "
        "kombinasi snapshot RDB dan log AOF (dengan opsi fsync always, everysec, atau no). Keterbatasan utamanya "
        "pada skala vertikal tunggal adalah batasan CPU pada satu utas eksekusi perintah utama apabila beban "
        "komputasi per perintah sangat berat, serta potensi lonjakan memori Copy-on-Write saat proses fork() RDB/AOF.",
    ),
    (
        "Dimensi 7 — Ekosistem dan Operasional",
        "Valkey dirilis di bawah lisensi permisif BSD-3-Clause (baik inti server maupun modul valkey-search), "
        "menjadikannya pilihan paling aman secara legal bagi perusahaan maupun institusi akademik. Layanan cloud "
        "terkelola tersedia secara luas melalui Amazon ElastiCache for Valkey, Google Cloud Memorystore for Valkey, "
        "Aiven, dan DigitalOcean dengan biaya lebih kompetitif dibanding layanan Redis komersial. Kompatibilitas "
        "penuh protokol RESP membuat Valkey langsung berjalan mulus dengan pustaka Python populer (redis-py, "
        "valkey-py) serta kerangka kerja AI seperti LangChain, LlamaIndex, dan Feast Feature Store.",
    ),
]

DRAGONFLY_PROFILES: list[tuple[str, str]] = [
    (
        "Dimensi 1 — Tujuan dan Latar Belakang",
        "DragonflyDB adalah penyimpanan data in-memory modern yang pertama kali diperkenalkan pada tahun 2022 "
        "oleh Roman Gershman dan Oded Poncz (mantan insinyur sistem terdistribusi Google dan AWS). DragonflyDB "
        "dirancang dari nol menggunakan C++20 sebagai pengganti langsung (drop-in replacement) bagi Redis dan "
        "Memcached untuk mengatasi dua keterbatasan arsitektur klasik: ketidakmampuan satu proses tunggal "
        "memanfaatkan puluhan inti CPU modern secara paralel, serta pembengkakan konsumsi RAM hingga 2 kali "
        "lipat akibat mekanisme fork() Copy-on-Write saat melakukan penyimpanan snapshot (DragonflyDB Inc., 2025).",
    ),
    (
        "Dimensi 2 — Model Data",
        "Sama seperti Valkey, DragonflyDB menganut model key-value multi-struktur yang schema-less dan "
        "schema-flexible. Keunikan utamanya adalah dukungan simultan terhadap protokol Redis (String, Hash, "
        "List, Set, Sorted Set, Stream, HyperLogLog, Bitmap, Geospatial, JSON) dan protokol Memcached dalam "
        "satu mesin yang sama. Selain itu, dukungan indeksasi dokumen terstruktur dan pencarian vektor HNSW "
        "dibangun langsung (built-in) ke dalam mesin inti multi-threaded DragonflyDB tanpa memerlukan instalasi "
        "modul eksternal terpisah.",
    ),
    (
        "Dimensi 3 — Struktur Penyimpanan dan Arsitektur",
        "DragonflyDB mengadopsi arsitektur shared-nothing thread-per-core: ruang kunci dipartisi menjadi "
        "shard independen di mana setiap utas (thread) CPU memiliki kepemilikan eksklusif atas bagian datanya "
        "tanpa kunci global (mutex) dan mengoordinasikan tugas ringan melalui fiber/coroutine. Untuk struktur "
        "penyimpanan internal, DragonflyDB mengganti chained hash table tradisional dengan Dash Table yang "
        "diadaptasi dari penelitian Lu et al. (2020) di VLDB. Dash Table menyusun segmen bucket ramah CPU cache "
        "sehingga menekan overhead metadata memori dan mempercepat pencarian. Pada lapisan I/O Linux, DragonflyDB "
        "memanfaatkan io_uring asinkron (dengan fallback otomatis ke epoll bila io_uring dinonaktifkan kernel) "
        "serta menerapkan fork-less asynchronous snapshotting (.dfs) yang tidak menggandakan memori saat backup.",
    ),
    (
        "Dimensi 4 — Bahasa Query dan API",
        "DragonflyDB berkomunikasi menggunakan protokol RESP2/RESP3 (sehingga 100% kompatibel dengan klien "
        "Redis/Valkey) serta mendukung protokol teks/biner Memcached. Untuk kebutuhan pencarian indeks sekunder "
        "dan vektor AI, DragonflyDB menyediakan subset perintah FT.CREATE dan FT.SEARCH secara native yang "
        "berjalan langsung di atas objek memori hash/JSON internal. Eksekusi skrip sisi server juga didukung "
        "melalui mesin Lua terintegrasi yang telah disesuaikan dengan arsitektur lintas-shard.",
    ),
    (
        "Dimensi 5 — Konsistensi dan Transaksi",
        "Pada replikasi primary-replica asinkron, posisi DragonflyDB pada Teorema CAP sejalan dengan Valkey "
        "(cenderung AP dengan eventual consistency pada failover lintas node). Kontribusi ilmiah paling menonjol "
        "pada dimensi transaksi adalah penerapan algoritma VLL (Very Lightweight Locking) yang dikembangkan oleh "
        "Ren, Thomson, dan Abadi (2015). Karena data dipartisi ke beberapa thread independen, DragonflyDB "
        "menggunakan VLL untuk mengunci kunci sasaran lintas-shard secara deterministik dan bebas deadlock pada "
        "transaksi MULTI/EXEC serta skrip Lua, sehingga menjamin atomisitas dan isolasi kuat dalam satu node "
        "multi-core tanpa memerlukan global lock yang melumpuhkan skalabilitas.",
    ),
    (
        "Dimensi 6 — Skalabilitas dan Ketersediaan",
        "Kekuatan utama DragonflyDB terletak pada skalabilitas vertikal (vertical scaling): satu instance "
        "tunggal mampu memanfaatkan seluruh core CPU (puluhan hingga ratusan vCPU) dan ratusan gigabita RAM "
        "untuk melayani jutaan operasi per detik, sehingga memangkas kompleksitas operasional klaster banyak "
        "node kecil. Untuk ketersediaan tinggi (high availability), DragonflyDB mendukung replikasi asinkron "
        "primary-replica, integrasi Kubernetes via Dragonfly Operator, pemulihan snapshot .dfs terkompresi "
        "secara cepat, serta mode klaster/sharding horizontal bila kapasitas melampaui satu mesin fisik.",
    ),
    (
        "Dimensi 7 — Ekosistem dan Operasional",
        "Dari sisi lisensi, DragonflyDB awalnya menggunakan Business Source License (BSL 1.1), dan mulai versi "
        "v2.1 beralih ke Dragonfly Source-Available License (DSAL) yang memperbolehkan penggunaan produksi "
        "self-hosted secara gratis hingga batas 100 vCPU, sementara penggunaan komersial di atas 100 vCPU atau "
        "penyediaan layanan DBaaS pesaing memerlukan lisensi komersial (DragonflyDB Inc., 2025). Layanan cloud "
        "terkelola resmi tersedia melalui Dragonfly Cloud (AWS/GCP/Azure). Ekosistem klien sangat luas karena "
        "memakai protokol Redis (redis-py, LangChain, Celery, BullMQ), meskipun variasi penyedia cloud pihak "
        "ketiga belum seluas Valkey.",
    ),
]

COMPARISON_8_DIM_HEADERS = ["No", "Dimensi", "Valkey (v9.2.2)", "DragonflyDB (v2.2.0)"]

AI_NEEDS_ROWS: list[list[str]] = [
    [
        "1. Penyimpanan Data Latih & Metadata",
        "Cocok sebagai lapisan cache cepat bagi metadata dataset, label, dan indeks batch pelatihan; "
        "bukan penyimpanan utama jangka panjang dataset mentah berukuran terabita (lebih tepat dikombinasikan "
        "dengan Object Storage / S3 / Data Lake).",
        "Sama-sama berperan sebagai hot metadata cache; unggul bila dataset metadata berukuran besar "
        "berada di satu mesin ber-RAM besar berkat snapshot .dfs tanpa fork() yang 3,5x lebih ringkas di disk.",
        "Gunakan Object Storage / Document DB sebagai source of truth, lalu Valkey/DragonflyDB sebagai "
        "high-speed metadata & epoch-shuffling cache.",
    ],
    [
        "2. Vector Search & RAG",
        "Mendukung pencarian kemiripan ANN (HNSW) dan exact KNN lewat modul resmi valkey-search (BSD-3-Clause) "
        "dengan perintah FT.CREATE, FT.SEARCH, dan FT.HYBRID. Sangat kuat sebagai semantic cache RAG.",
        "Menyediakan indeks vektor HNSW secara native di mesin inti multi-threaded (FT.CREATE/FT.SEARCH) "
        "yang menunjuk langsung ke objek Hash untuk menghemat memori.",
        "Untuk RAG skala ratusan ribu–jutaan vektor berlatensi ultra-rendah, keduanya sangat cocok; "
        "untuk skala puluhan juta vektor + filtering kompleks, kombinasikan dengan Vector DB khusus "
        "(Qdrant/Milvus) dan jadikan Valkey/Dragonfly sebagai semantic cache (Pan et al., 2024).",
    ],
    [
        "3. Feature Store & Inferensi Real-Time",
        "Sangat cocok sebagai online feature store (didukung penuh oleh Feast). Hash Field Expiration (Valkey 9.0) "
        "memudahkan kedaluwarsa fitur individual. Latensi baca lokal rata-rata 0,76 ms (p95 1,29 ms).",
        "Sangat cocok untuk online feature store berkonkurensi ekstrem pada satu node multi-core; "
        "uji native menunjukkan latensi median SET 0,559 ms (lebih rendah 33% dibanding Valkey 0,839 ms).",
        "Keduanya adalah pilihan kelas utama (tier-1) untuk online feature store (Magham, 2024; "
        "Nunes & Ashofteh, 2024). Pilih Valkey untuk klaster cloud terbuka; DragonflyDB untuk konsolidasi node besar.",
    ],
    [
        "4. Knowledge Graph (GraphRAG)",
        "Tidak dirancang sebagai graph database native; traversal multi-hop (3+ lompatan) tidak efisien "
        "karena harus dilakukan manual di sisi aplikasi menggunakan Set/Hash.",
        "Sama seperti Valkey, tidak menyediakan bahasa query graf deklaratif (Cypher/Gremlin) maupun "
        "index-free adjacency untuk traversal relasi mendalam.",
        "Tidak direkomendasikan sebagai penyimpan utama Knowledge Graph. Gunakan Neo4j/ArangoDB untuk "
        "GraphRAG (Edge et al., 2024), lalu gunakan Valkey/DragonflyDB untuk cache hasil community summary.",
    ],
    [
        "5. Logging, Monitoring, & Memori Agen AI",
        "Sangat unggul untuk short-term & episodic memory agen AI (Hash/List/Stream + TTL otomatis) serta "
        "rate limiting token LLM, dengan ekosistem LangChain/LlamaIndex yang sangat matang.",
        "Sangat cocok untuk menyimpan ribuan sesi percakapan paralel dan telemetry buffer berkecepatan tinggi "
        "dengan efisiensi snapshot disk yang rendah; log historis jangka panjang tetap perlu dipindah ke Time-Series/ELK.",
        "Pilih Valkey (berkat lisensi BSD-3-Clause & Hash Field Expiration per atribut sesi) atau DragonflyDB "
        "untuk memori percakapan agen AI dan semantic caching, dibantu PostgreSQL/ClickHouse untuk arsip log permanen.",
    ],
]

APA_REFERENCES: list[str] = [
    "Brewer, E. (2012). CAP twelve years later: How the \"rules\" have changed. Computer, 45(2), 23–29. https://doi.org/10.1109/MC.2012.37",
    "Cooper, B. F., Silberstein, A., Tam, E., Ramakrishnan, R., & Sears, R. (2010). Benchmarking cloud serving systems with YCSB. In Proceedings of the 1st ACM Symposium on Cloud Computing (SoCC '10) (pp. 143–154). Association for Computing Machinery. https://doi.org/10.1145/1807128.1807152",
    "DragonflyDB Inc. (2025). Dragonfly documentation: Architecture, Dash table, snapshotting, and vector search. https://www.dragonflydb.io/docs",
    "Edge, D., Trinh, H., Cheng, N., Bradley, J., Chao, A., Mody, A., Truitt, S., Metropolitansky, D., Ness, R. O., & Larson, J. (2024). From local to global: A Graph RAG approach to query-focused summarization. arXiv preprint arXiv:2404.16130. https://doi.org/10.48550/arXiv.2404.16130",
    "Gilbert, S., & Lynch, N. (2002). Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services. ACM SIGACT News, 33(2), 51–59. https://doi.org/10.1145/564585.564601",
    "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems (NeurIPS), 33, 9459–9474. https://doi.org/10.48550/arXiv.2005.11401",
    "Lu, B., Hao, X., Wang, T., & Lo, E. (2020). Dash: Scalable hashing on persistent memory. Proceedings of the VLDB Endowment, 13(8), 1147–1161. https://doi.org/10.14778/3389133.3389134",
    "Magham, R. K. (2024). Machine learning feature stores: A comprehensive overview. International Journal of Computer Engineering & Technology (IJCET), 15(5), 82–91. https://doi.org/10.5281/zenodo.13711230",
    "Nunes, C. E. R., & Ashofteh, A. (2024). A review of big data and machine learning operations in official statistics: MLOps and feature store adoption. In 2024 IEEE 48th Annual Computers, Software, and Applications Conference (COMPSAC) (pp. 711–718). IEEE. https://doi.org/10.1109/COMPSAC61105.2024.00101",
    "Pan, J. J., Wang, J., & Li, G. (2024). Survey of vector database management systems. The VLDB Journal, 33(5), 1591–1615. https://doi.org/10.1007/s00778-024-00864-x",
    "Pritchett, D. (2008). BASE: An ACID alternative. ACM Queue, 6(3), 48–55. https://doi.org/10.1145/1394127.1394128",
    "Ren, K., Thomson, A., & Abadi, D. J. (2015). VLL: A lock manager redesign for main memory database systems. The VLDB Journal, 24(5), 681–705. https://doi.org/10.1007/s00778-014-0377-7",
    "Valkey Project. (2025). Valkey official documentation: Architecture, Valkey 8/9 release notes, and Valkey Search. The Linux Foundation. https://valkey.io/docs/",
]
