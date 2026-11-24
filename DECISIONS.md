# DECISIONS.md — Catatan Keputusan Desain

Format: Konteks, Keputusan, Konsekuensi. Tambah entri baru di bawah, jangan hapus entri lama (beri status `Superseded by ADR-xx`).

## ADR-001 Python dengan socket stdlib
- Konteks: soal tidak mewajibkan framework; tim butuh kode yang mudah dipahami dan dijelaskan di laporan.
- Keputusan: `socket`, `threading`, `multiprocessing`, `hashlib`, `lzma/bz2/gzip` dari stdlib. Dependensi runtime hanya `psutil`.
- Konsekuensi: instalasi di node lab minimal. Tidak memakai MPI atau Ray.

## ADR-002 Task = chunk file
- Konteks: Silesia hanya 12 file, ukuran sangat timpang. Satu file satu task membuat load balancing tidak terlihat.
- Keputusan: file dipecah menjadi chunk tetap (default 4 MiB), tiap chunk dikompresi mandiri.
- Konsekuensi: jumlah task cukup banyak. Rasio kompresi sedikit lebih buruk dibanding kompresi utuh (dicatat di laporan). Rekonstruksi lewat dekompresi tiap chunk berurutan.

## ADR-003 Dispatch berbasis credit (pull)
- Konteks: dynamic load balancing yang sederhana namun nyata.
- Keputusan: Worker meminta credit sebanyak jumlah proses bebasnya, Master mengirim task sesuai credit. Worker cepat atau punya banyak core otomatis menerima lebih banyak task.
- Konsekuensi: tidak perlu estimasi kecepatan Worker. Static scheduler disediakan hanya sebagai pembanding.

## ADR-004 Thread per koneksi, bukan asyncio
- Keputusan: thread handler per Worker di Master. Skala 9 Worker cukup.
- Konsekuensi: kode lebih mudah dibaca. State bersama dilindungi satu lock di `TaskTable`.

## ADR-005 Frame JSON header + payload biner
- Keputusan: lihat PROTOCOL.md. Header JSON mudah di-debug, payload biner efisien.

## ADR-006 Konfigurasi TOML
- Keputusan: `tomllib` (stdlib Python 3.11), tanpa PyYAML.

## ADR-007 Alur git
- Keputusan: branch per fase, commit oleh agent setelah gate lulus, merge `--no-ff`, tag `phase-NN-done`, tanpa push otomatis.

## ADR-008 Scheduler static dan dynamic di lapisan Master
- Konteks: Fase 5 membutuhkan pembanding sebelum dan sesudah mekanisme dynamic load balancing, tanpa mengubah protokol.
- Keputusan: `Scheduler` menjadi antarmuka di `master/scheduler.py`. `DynamicScheduler` memilih task terbesar (LPT) setiap kali ada credit, sehingga kapasitas Worker tercermin dari credit. `StaticScheduler` mempartisi task round-robin menurut urutan `task_id` saat barrier terpenuhi dan tidak memindahkan task setelahnya; Worker yang mendaftar setelah barrier tidak mendapat jatah.
- Konsekuensi: protokol dan Worker tidak berubah. Perbandingan static vs dynamic memakai dataset dan algoritma yang sama. Static tetap memakai credit, sehingga Worker yang lebih cepat menganggur saat jatahnya habis. Metrik pembeda `imbalance` dihitung dari `compute_sec` yang dilaporkan Worker.

## ADR-009 Throttle Worker untuk simulasi beban tidak seimbang
- Konteks: perbandingan static vs dynamic perlu Worker lambat yang deterministik tanpa injeksi kegagalan (Fase 6).
- Keputusan: `--throttle` menambah jeda tidur di dalam proses pool sebelum kompresi dan menghitungnya sebagai `compute_sec`.
- Konsekuensi: Worker lambat menghabiskan slot proses lebih lama dan menerima lebih sedikit task pada dynamic. Nilai `throttle` harus 0 pada eksperimen resmi agar tidak mencemari hasil.

## ADR-010 Semantik `attempts` dinaikkan saat penugasan
- Konteks: ARCHITECTURE.md bagian 4 menulis requeue menaikkan `attempts`, sedangkan implementasi `TaskTable` sejak Fase 4 menaikkannya saat task dikirim ke Worker. Bila requeue juga menaikkan, satu task dapat dikirim lebih dari 3 kali dan batas percobaan menjadi kabur.
- Keputusan: `attempts` dinaikkan tepat sekali saat task berubah PENDING ke ASSIGNED. Requeue tidak menaikkan lagi; task menjadi FAILED ketika `attempts >= max_attempts` pada saat requeue. Diagram ARCHITECTURE.md bagian 4 diperbaiki agar sesuai.
- Konsekuensi: jumlah kiriman task ke jaringan dibatasi `max_attempts` (default 3). `metrics.json` menghitung `tasks_retried` sebagai `sum(max(0, attempts - 1))`, yaitu jumlah pengiriman ulang.

## ADR-011 Dead-letter aditif pada manifest dan event `worker_rejoined`
- Konteks: Fase 6 membutuhkan bukti task yang gagal permanen dan bukti Worker yang bergabung ulang, tanpa merusak pembaca manifest versi lama.
- Keputusan: manifest tetap `MANIFEST_VERSION = 1` dengan larik `failed` opsional (default kosong); `manifest.json` dari run normal tidak berubah bentuk isinya. `MasterState.register` mencatat `worker_id` yang pernah terdaftar dan mengirim `worker_rejoined` alih-alih `worker_registered` pada pendaftaran berikutnya dengan id sama.
- Konsekuensi: `tools/verify.py` dan `read_manifest` tidak berubah. Pembaca lama yang tidak mengenal `failed` tetap dapat membaca manifest. Kegagalan task kini terlihat pada manifest, `metrics.json` (`failed_tasks`), dan exit code Master bukan nol.

## ADR-012 Matplotlib sebagai dependensi analisis (extra `analysis`)
- Konteks: PLAN.md P7-T4 mewajibkan grafik PNG dan PLAN.md bagian "Default dan asumsi" menyebut matplotlib sebagai pustaka analisis. Worker hanya diizinkan memakai psutil (PLAN.md P0-T2), sedangkan `bench/report.py` dijalankan pada mesin pengembang atau node Master saat eksperimen.
- Keputusan: matplotlib dicatat sebagai dependensi opsional `analysis` pada `pyproject.toml` dan baris tersendiri pada `requirements-dev.txt`, bukan pada `dependencies` inti maupun `requirements-worker.txt`. Seluruh modul grafik memakai backend `Agg` agar berjalan tanpa layar.
- Konsekuensi: Master, Worker, dan seluruh unit test inti tetap hanya membutuhkan psutil. Menjalankan `python -m pcomp.bench.runner` tanpa matplotlib terpasang akan gagal saat mengimpor `pcomp.bench.report`, sehingga instalasi memakai `pip install -e .[analysis]`. Backend `Agg` diset sebelum `pyplot` diimpor agar hasil deterministik pada mesin tanpa display.

## ADR-013 `check_node.py` hanya menguji keterjangkauan port Master
- Konteks: PLAN.md P8-T1 meminta pemeriksaan "koneksi ke Master, versi protokol". Protokol (PROTOCOL.md) tidak memiliki pesan khusus untuk bertanya versi sebelum REGISTER: satu-satunya pesan pertama dari Worker adalah `REGISTER`, yang langsung mengubah state Master dan mengalokasikan sesi Worker.
- Keputusan: `scripts/check_node.py` membuka koneksi TCP ke `host:port` Master lalu menutupnya, dan melaporkan `PROTOCOL_VERSION` serta versi paket yang dipakai node itu. Skrip tidak mengirim pesan protokol apa pun, sehingga tidak ada perubahan pada PROTOCOL.md atau state Master.
- Konsekuensi: kesamaan versi antar node diverifikasi dengan membandingkan baris `paket` dan `protokol` pada keluaran `check_node.py` di semua node, sedangkan penolakan versi yang tidak cocok tetap dilakukan Master saat REGISTER (`VERSION_MISMATCH`, risiko R2).

## ADR-014 P8-T5 `--data-mode local` ditunda sampai ada bukti R1
- Konteks: PLAN.md Fase 8 menandai P8-T5 "Opsional bila R1 terjadi", sedangkan R1 (bandwidth keluar Master menjadi bottleneck) hanya dapat dinilai dari dry-run pada 10 node fisik. Bagian agent Fase 8 belum memiliki data tersebut, dan implementasinya menuntut perubahan format `TASK` pada PROTOCOL.md.
- Keputusan: P8-T5 tidak diimplementasikan pada bagian agent. Opsi dievaluasi pada bagian user (Prompt 9B) setelah log dry-run tersedia; bila R1 terbukti, opsi ditambahkan sebagai fitur opt-in dengan ADR baru dan kenaikan `PROTOCOL_VERSION`.
- Konsekuensi: tidak ada perubahan protokol atau perilaku default pada Fase 8 bagian agent. DEPLOYMENT.md bagian 5 dan ARCHITECTURE.md bagian 11 mencatat bahwa opsi belum tersedia agar tidak dipakai pada eksperimen resmi.

## ADR-015 10 node virtual pada satu laptop
- Konteks: soal meminta minimal 10 node fisik (PLAN.md pemetaan kebutuhan), tetapi user hanya memiliki satu laptop (Apple M1, 8 core, 8 GB RAM, disk bebas sekitar 9,8 GB) dan deadline mepet. Sembilan VM penuh tidak layak dari sisi RAM dan disk, sedangkan container Linux dapat memberi 10 identitas jaringan terpisah di satu host.
- Keputusan: pelaksanaan Fase 8 dan 9 memakai 10 node virtual, yaitu 1 Master berjalan di host dan 9 Worker berjalan sebagai container Linux (Colima/Docker) pada laptop yang sama, masing-masing dengan hostname dan IP sendiri serta `procs = 1`. Keputusan diambil user pada 2026-11-22. Persetujuan dosen atas penggantian node fisik: TIDAK DIKETAHUI dan wajib dikonfirmasi sebelum pengumpulan.
- Konsekuensi: dokumen yang menyebut "10 node fisik" disesuaikan (AGENTS, PLAN, PROMPTS, SUBMISSION, DEPLOYMENT, ARCHITECTURE). Laporan dan video wajib menyatakan bahwa 10 node bersifat virtual pada satu host, bukan 10 perangkat fisik. Angka performa tidak mewakili LAN lab dan tidak boleh diklaim sebagai pengukuran jaringan fisik. Bila container tidak layak karena disk atau RAM, fallback ke 9 proses lokal dengan pengungkapan yang sama.

## ADR-016 Pelaksanaan pada 10 perangkat fisik
- Konteks: soal UAS meminta minimal 10 node, dan ADR-015 memakai 10 node virtual pada satu laptop karena keterbatasan perangkat. User kemudian mendapat akses ke laptop teman sekelompok (campuran macOS, Windows, dan Linux) pada satu jaringan hotspot/router, sehingga pelaksanaan fisik dapat dicoba tanpa ssh dan tanpa Docker. Data hasil node virtual sudah ada dan tetap disimpan sebagai pembanding.
- Keputusan: eksperimen resmi dijalankan ulang pada 1 Master (laptop user) dan 9 Worker (laptop teman) memakai launcher `setup-node`, `start-worker`, dan `start-master` yang berjalan di tiga sistem operasi. Worker dijalankan sebagai proses biasa dengan `procs = 1` dan menyambung sendiri ke Master; operator cukup menyalakan launcher sekali. Skenario E5 dijalankan dengan pesan `KILL` dari Master (ADR-017), bukan sinyal OS. Orkestrasi memakai `scripts/run_experiments.py --worker-mode external`.
- Konsekuensi: seluruh angka BAB IV, grafik, `docs/ANALYSIS.md`, dan tabel node BAB III harus dibangun ulang dari data fisik; ADR-015 tetap dicatat sebagai riwayat. Laporan wajib menyebut jumlah node, sistem operasi tiap node, topologi jaringan, dan tanggal pelaksanaan. Bila jaringan tidak memadai (hotspot dengan isolasi klien atau bandwidth rendah), dataset dapat diperkecil dengan pengungkapan eksplisit di laporan. Hasil node virtual tidak boleh dicampur dengan hasil fisik pada satu tabel tanpa keterangan.

## ADR-017 Protokol versi 2: pesan `KILL` dan kode error `SERVER_FULL`
- Konteks: pada node fisik, Master tidak dapat mengirim sinyal OS ke laptop Worker dan laptop teman tidak dapat diminta memasang ssh server. Skenario E5 tetap membutuhkan kegagalan Worker yang waktunya dapat diukur dari sisi Master. Selain itu, run E6 dengan jumlah Worker lebih kecil dapat tercemar bila laptop yang belum dimatikan tetap mendaftar.
- Keputusan: `PROTOCOL_VERSION` naik ke 2 dengan dua tambahan. Pertama, pesan `KILL` (M→W, field `worker_id` dan `reason`) yang membuat Worker langsung keluar tanpa `BYE`, meniru SIGKILL. Master mencatat `worker_exit_injected` sebelum mengirim pesan, sehingga `detect_s` dan `recovery_s` dihitung dari jam Master. Kedua, kode error `SERVER_FULL` untuk REGISTER di luar `--expect-workers` dan untuk Worker yang sudah dimatikan pada run yang sama. Pesan lama tidak berubah bentuk.
- Konsekuensi: semua node wajib memakai versi paket yang sama; node versi 1 ditolak saat REGISTER (`VERSION_MISMATCH`). Launcher Worker otomatis mengulang proses setelah `EXIT_KILLED`, tetapi Master menolak pendaftarannya sampai run berakhir, sehingga jumlah Worker pada run E5 tetap sesuai konfigurasi. Field baru bersifat aditif sehingga pengujian lama tetap berlaku setelah penyesuaian nilai `PROTOCOL_VERSION`.

## ADR-018 Timeout Master dilonggarkan untuk node fisik
- Konteks: uji 9 Worker pada 24 November 2026 gagal (`MASTER FAILED`, 3 task FAILED) dengan `events.jsonl` berisi 30 `worker_dead` dan 26 `worker_rejoined`, hampir semuanya `reason: heartbeat timeout`, lalu diakhiri `gagal mengirim task ... timed out`. `MasterServer` mengirim chunk 4 MiB secara blocking pada thread yang sama dengan pembacaan pesan, sehingga selama pengiriman heartbeat Worker tidak terbaca; dengan `heartbeat_timeout = 6` detik, Worker sehat ditandai mati ketika throughput per Worker turun di bawah 0,67 MB/s. Throughput terukur saat itu 2,69 MB/s untuk 8 Worker (sekitar 0,34 MB/s per Worker).
- Keputusan: `config/master.toml` memakai `heartbeat_timeout = 20` detik dan `max_attempts = 5`. Nilai ini cukup untuk chunk 4 MiB pada kecepatan 1 MB/s (4 detik per kiriman) dengan ruang untuk jeda jaringan. `PROTOCOL.md`, `DEPLOYMENT-PHYSICAL.md` (bagian 4.1 uji bandwidth), dan `docs/DEMO_SCRIPT-LAB.md` menyesuaikan angka dan menambahkan langkah uji bandwidth sebelum eksperimen. `tests/unit/test_config.py` ikut memverifikasi nilai baru.
- Konsekuensi: Worker yang benar-benar mati (listrik putus) baru terdeteksi maksimal 20 detik kemudian. Deteksi kegagalan E5 tidak terpengaruh karena Worker yang di-KILL menutup socket sehingga Master melihat koneksi putus seketika; `detect_s` tetap diukur dari `worker_exit_injected` ke `worker_dead`. Batas `max_attempts = 5` memberi dua percobaan tambahan sebelum task menjadi dead-letter, sehingga `MASTER FAILED` hanya terjadi pada gangguan yang berulang. Timeout tidak boleh dinaikkan lagi tanpa perbaikan jaringan; akar masalah pengiriman blocking dicatat sebagai kandidat perbaikan kode (thread pengirim terpisah per koneksi).

## ADR-019 Data resmi memakai node virtual heterogen bernama anggota kelompok
- Konteks: dua jalur sudah dicoba. ADR-015 (9 container identik tanpa batas CPU/RAM, 22 November 2026) menghasilkan data bersih, tetapi seluruh node berkapasitas sama sehingga E6 hanya mengukur pembagian kerja, bukan pengaruh mesin berbeda. ADR-016 (9 laptop fisik, 24 November 2026) menghasilkan `MASTER OK` 65/65 task, tetapi churn jaringan Wi-Fi tetap tinggi (12 `worker_dead`, 9 `worker_rejoined`, 10 task diulang, `imbalance` 3,73) sehingga 45 run resmi tidak dapat diselesaikan dalam waktu tersedia dan angkanya tidak stabil untuk dibandingkan. Akar churn adalah pengiriman chunk 4 MiB secara blocking pada thread pembaca Master (ADR-018) yang bertabrakan dengan batas tunggu socket Worker 6 detik.
- Keputusan: data resmi BAB IV memakai node virtual di Colima/Docker pada satu laptop, dijalankan ulang pada 24 November 2026 dengan dua perubahan. Pertama, nama node memakai nama anggota kelompok: `shafa`, `raden`, `alif`, `rama`, `ristin`, `ghea`, `fawwaz`, `zia`, `kenanga`. Kedua, kapasitas tiap node dibuat heterogen dengan kuota CPU dan memori Docker yang benar-benar dipasang (`--cpus`, `--memory`) dan dapat diperiksa memakai `docker inspect`, sebagaimana tercatat di `config/nodes-virtual.toml`. Total kuota 6,75 CPU dan 3.744 MB agar muat pada mesin virtual Colima (6 CPU, 4 GiB). `scripts/run_experiments.py` membaca berkas itu lewat `--nodes-config`. Data lama dipindahkan ke `results/archive/2026-11-22-node-virtual/` dan tidak dicampur.
- Konsekuensi: laporan dan video wajib menyatakan bahwa 10 node bersifat virtual pada satu laptop, menyebut kuota CPU/memori tiap node sebagai alokasi sumber daya, dan tidak menyebutnya sebagai 10 perangkat fisik. Angka BAB IV tidak mewakili LAN laboratorium; keterbatasan ini masuk subbab 4.8. Karena node heterogen, komposisi node untuk E6 tetap diambil berurutan dari daftar (1 = shafa; 2 = shafa, raden; 4 = + alif, rama; 6 = + ristin, ghea; 9 = seluruhnya) agar tiap ulangan memakai mesin yang sama. Hasil run fisik 24 November 2026 tetap disimpan sebagai bukti studi kelayakan, bukan sebagai data kuantitatif. ADR-016 tidak dilanjutkan untuk pengumpulan data.

## ADR-020 Batas tunggu socket Worker 30 detik dan task dikembalikan saat Worker keluar dengan task berjalan
- Konteks: pada pengujian 24 November 2026, dua task hilang pada run E6 dengan enam Worker. Log Worker menunjukkan `MASTER HILANG (tidak ada pesan dari Master)` dan Master mencatat `koneksi tertutup saat menunggu 12 byte` setelah 90 dan 136 detik. Penyebabnya dua hal yang saling menguatkan. Pertama, `WorkerClient` memakai `settimeout(6)` dari konstanta heartbeat, padahal `PROTOCOL.md` bagian 4 menetapkan batas baca socket 30 detik. Master mengirim payload chunk 4 MiB secara blocking sehingga selama pengiriman itu ia tidak membaca pesan Worker; pada mesin yang sibuk (sembilan container berebut enam inti, ditambah proses lain di host) jeda kirim melewati 6 detik dan Worker menyimpulkan Master hilang. Kedua, ketika Worker mengirim `BYE` sambil masih memegang task, Master hanya memanggil `state.remove()` tanpa mengembalikan task. Task itu tidak pernah menerima RESULT sehingga `all_finished()` tidak pernah benar dan run menggantung sampai batas waktu 1800 detik. Gejala yang sama menjelaskan `Broken pipe` dan `Bad file descriptor` pada percobaan 9 laptop fisik, yang juga memakai batas 6 detik.
- Keputusan: batas tunggu socket Worker dipindahkan menjadi konfigurasi `socket_timeout` dengan nilai bawaan 30 detik pada `constants.DEFAULT_WORKER_SOCKET_TIMEOUT`, dapat diatur lewat `config/worker.toml` dan opsi CLI `--socket-timeout`, serta divalidasi harus lebih besar dari nol. Pada sisi Master, cabang `finally` di `serve_connection` menambahkan kondisi: bila `BYE` diterima dan `session.inflight > 0`, Worker ditutup lewat `drop_worker(..., "keluar dengan task berjalan", ...)` sehingga task miliknya dikembalikan ke antrean dan dapat dikerjakan Worker lain, bukan dibuang lewat `state.remove()`.
- Konsekuensi: Worker yang benar-benar kehilangan Master sekarang baru menyerah setelah 30 detik, bukan 6 detik, sehingga run tidak lagi berhenti hanya karena satu pengiriman payload lambat. Task yang ditinggal Worker selalu kembali ke antrean dan tercatat sebagai `worker_dead` beserta `task_requeued`, sehingga run tetap selesai dan angka `tasks_failed` serta `tasks_retried` dapat dipercaya. Batas 30 detik tetap jauh di bawah batas waktu run 1800 detik, sehingga kegagalan nyata masih terdeteksi. Perilaku ini diuji oleh UT-MST-09 (`tests/unit/test_master_server.py`) dan UT-CFG-03..05 (`tests/unit/test_config.py`).
