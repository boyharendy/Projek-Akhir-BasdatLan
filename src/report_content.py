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

COMPARISON_8_DIM_HEADERS = ["No", "Dimensi", "Valkey (v9.2.2)", "DragonflyDB (v2.2.0)"]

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
