# ANALYSIS.md — Analisis Hasil Eksperimen E1 sampai E6

Seluruh angka pada dokumen ini diambil dari `results/summary_agg.csv` (rata-rata dan simpangan
baku tiga ulangan) dan `results/summary.csv` (nilai per run). Kolom `run_id` menunjuk folder
`results/raw/<exp>/<run_id>/` yang memuat `metrics.json`, `events.jsonl`, `manifest.json`, dan
`verify.log`. Nilai `verify_ok` pada seluruh 45 run adalah `True`, dan
`python -m pcomp.tools.validate_results results/raw` mencetak `RESULTS VALID`.

Lingkungan pengukuran (dari `results/raw/E3/<run_id>/env.json`): macOS 26.6.2, Apple arm, 8 core
logis, RAM 8 GiB, Python 3.14.4. Satu Master berjalan di host dan sembilan Worker berjalan sebagai
container pada satu VM Colima dengan 6 vCPU dan 4 GiB memori (ADR-019). Uji socket 256 MiB dari
container Worker ke host mencapai 513 MB/s, sehingga jaringan bukan penghambat; yang membatasi
adalah CPU VM dan pemrosesan di Master.

Pengambilan data final 2026-11-25 menjalankan E3, E6, E4, dan E5 dalam satu rangkaian berurutan
setelah satu run pemanasan, sedangkan E1 dan E2 dijalankan pada host dengan Colima mati. Kendali
kestabilan dijalankan dengan mengukur ulang E3 setelah rangkaian selesai: 33,4 detik berbanding
33,03; 33,22; dan 33,00 detik pada rangkaian, sehingga selisih di bawah 1 persen. Data dari
jendela waktu lain diarsipkan di `results/archive/`.

## 0. Parameter bersama

| Parameter | Nilai |
|---|---|
| Dataset | sintetis `data/bench1024`, 1024 MiB, 8 berkas (`text`, `random`, `repeat`, `mixed`), seed 20261122 |
| Algoritma / level | `lzma`, preset 6 |
| Chunk | 4 MiB |
| `--repeat` | 1 |
| Jumlah task | 257 per run |
| Ulangan | 3 per konfigurasi, jeda 10 detik, satu rangkaian berurutan |
| Worker terdistribusi | 9 (1 Master + 9 Worker), `procs = 1` per Worker |
| Heartbeat | interval 2,0 detik, timeout 20,0 detik, `max_attempts` 5 |
| Batas baca socket Worker | 30,0 detik (ADR-020) |

Kuota node virtual pada `config/nodes-virtual.toml`: shafa 1,00 CPU/480 MB, raden 0,75/416,
alif 0,50/352, rama 0,75/416, ristin 1,00/480, ghea 0,50/352, fawwaz 0,75/416, zia 0,50/352,
kenanga 1,00/480. Jumlah kuota 6,75 core pada VM 6 vCPU, sehingga oversubscription disengaja.

Rasio kompresi 2,632 pada semua run, sehingga hasil kompresi sekitar 0,38 kali ukuran asli.
Angka yang ditulis sebagai `a ± b` adalah rata-rata ± simpangan baku dari tiga ulangan.

## 1. E1 — Sequential (T baseline)

Sumber: baris `exp=E1` pada `results/summary.csv`.

| Metrik | Nilai |
|---|---|
| Waktu T | 81,89 ± 1,30 detik |
| Throughput | 12,51 ± 0,20 MB/s |
| Jumlah task | 257 |
| Rasio kompresi | 2,632 |
| CPU Master | 99,65 ± 0,05 % (satu core penuh) |

Tiga ulangan E1 menghasilkan 80,83 detik, 81,50 detik, dan 83,34 detik. Sebaran 1,30 detik
(1,6 % dari rata-rata) menjadi acuan: selisih antar konfigurasi yang lebih kecil dari nilai ini
tidak ditafsirkan sebagai perbedaan nyata.

CPU Master yang mencapai 99,65 % menunjukkan E1 memang terikat satu core, sesuai sifat sequential.
Nilai ini menjadi pembanding utama speedup seluruh eksperimen lain.

## 2. E2 — Local parallel (p = 1, 2, 4, 8)

Sumber: baris `exp=E2` pada `results/summary_agg.csv`, dikelompokkan menurut `procs`.

| p | T (detik) | Speedup S(p) | Efficiency E(p) | Throughput (MB/s) |
|---|---|---|---|---|
| 1 | 80,82 ± 6,48 | 1,05 ± 0,09 | 1,05 ± 0,09 | 12,73 ± 1,06 |
| 2 | 48,51 ± 5,11 | 1,75 ± 0,20 | 0,88 ± 0,10 | 21,28 ± 2,38 |
| 4 | 34,53 ± 6,64 | 2,51 ± 0,54 | 0,63 ± 0,14 | 30,50 ± 6,58 |
| 8 | 22,28 ± 3,92 | 3,88 ± 0,76 | 0,48 ± 0,09 | 47,05 ± 9,21 |

Penambahan proses masih menurunkan waktu sampai p = 8, tetapi efisiensinya turun dari 0,88 pada
p = 2 menjadi 0,48 pada p = 8. Penyebab utamanya bukan komunikasi (semua proses ada di satu
mesin) melainkan sumber daya bersama: delapan proses `lzma` preset 6 memakai memori besar dan
bersaing pada bandwidth memori serta cache, sementara harness juga mencatat `system.csv` pada
satu core.

Sebaran p = 8 paling besar (simpangan baku 3,92 detik, 18 % dari rata-rata) karena ulangannya
24,63 detik, 24,45 detik, dan 17,75 detik. Karena itu p = 8 ditafsirkan sebagai batas praktis,
bukan angka yang presisi.

Nilai p = 1 (80,82 detik) praktis sama dengan E1 (81,89 detik), sehingga overhead kerangka
pengukuran (penyiapan dataset, `system.csv` 1 Hz, Worker sebagai proses terpisah) berada di dalam
sebaran pengukuran.

## 3. E3 — Distributed 1 Master + 9 Worker

Sumber: baris `exp=E3` pada `results/summary.csv` dan `results/summary_agg.csv`.

| Metrik | Nilai |
|---|---|
| Waktu T | 33,09 ± 0,12 detik |
| Speedup terhadap sequential satu rangkaian (85,77 detik) | 2,59 ± 0,01 |
| Speedup terhadap E1 (81,89 detik) | 2,47 |
| Speedup terhadap 1 Worker container (E6 w = 1, 118,65 detik) | 3,59 |
| Efficiency terhadap 9 Worker | 0,29 ± 0,00 |
| Imbalance factor | 1,05 ± 0,01 |
| CPU Master | 9,18 ± 0,09 % |
| Throughput | 30,95 ± 0,11 MB/s |

Tiga ulangan E3 menghasilkan 33,03 detik, 33,22 detik, dan 33,00 detik, tanpa satu pun task
diulang. Sebaran 0,12 detik (0,4 %) menandakan konfigurasi ini stabil.

Dibanding run sequential pada rangkaian yang sama (85,77 detik), E3 sekitar 2,59 kali lebih
cepat; dibanding E1 yang diukur dengan mesin virtual mati (81,89 detik), speedup-nya 2,47.
Selisih kedua angka berasal dari beban mesin virtual yang tetap hidup selama rangkaian, dan
keduanya disajikan agar tidak menimbulkan kerancuan. Dibanding satu Worker container, E3 sekitar
3,59 kali lebih cepat. Angka terakhir berbeda karena satu Worker container lebih lambat daripada
sequential (lihat bagian 6), sehingga memakai E1 sebagai pembanding membuat distributed terlihat
kurang menguntungkan.

Imbalance factor mendekati 1 (1,05), artinya scheduler dynamic membagi task hampir merata:
selisih waktu sibuk antar Worker sekitar 5 %. Rincian beban per Worker ada pada
`results/figures/worker_load.png`.

CPU Master hanya 9,18 %, sehingga Master tidak terikat CPU. Yang membatasi adalah penulisan hasil
dan hashing di Master yang berjalan berurutan untuk setiap chunk masuk, ditambah sembilan Worker
yang berbagi 6 vCPU dengan total kuota 6,75 core.

## 4. E4 — Dynamic load balancing (static vs dynamic)

Sumber: baris `exp=E4` pada `results/summary_agg.csv`; beban per Worker dari `worker_stats` pada
`results/raw/E4/<run_id>/metrics.json`. Worker kesembilan (zia) diberi `--throttle 0,25` detik per
task sehingga menjadi Worker lambat.

| Scheduler | Makespan (detik) | Imbalance factor | Throughput (MB/s) |
|---|---|---|---|
| static | 40,28 ± 0,68 | 1,28 ± 0,01 | 25,43 ± 0,43 |
| dynamic | 33,43 ± 0,20 | 1,07 ± 0,01 | 30,63 ± 0,18 |

Beban per Worker (rata-rata tiga ulangan, detik sibuk):

| Worker | static | dynamic |
|---|---|---|
| shafa (1,00 core) | 21,4 | 27,1 |
| raden (0,75 core) | 26,9 | 28,2 |
| alif (0,50 core) | 36,3 | 29,4 |
| rama (0,75 core) | 25,2 | 27,3 |
| ristin (1,00 core) | 21,4 | 26,2 |
| ghea (0,50 core) | 36,0 | 28,7 |
| fawwaz (0,75 core) | 25,2 | 27,7 |
| zia (0,50 core, diperlambat) | 33,6 | 29,2 |
| kenanga (1,00 core) | 28,6 | 28,0 |

Pada scheduler static setiap Worker menerima 28 sampai 29 task tanpa melihat kecepatan, sehingga
Worker berkuota kecil menjadi penentu akhir: 36,3 detik pada alif dan 36,0 detik pada ghea
dibanding 21,4 detik pada shafa dan ristin yang berkuota satu core penuh. Pada scheduler dynamic
Worker lambat otomatis menerima lebih sedikit task (21 sampai 23 task pada ghea, zia, dan alif
berbanding 36 sampai 37 task pada shafa dan ristin), sehingga waktu sibuk seluruh Worker hampir
sama pada 26,2 sampai 29,4 detik.

Makespan dynamic 17,0 % lebih pendek daripada static (33,43 berbanding 40,28 detik) dan imbalance
factor turun dari 1,28 ke 1,07. Simpangan baku kedua konfigurasi kecil (0,68 dan 0,20 detik),
jauh di bawah selisih 6,85 detik, sehingga perbedaan ini nyata dan bukan kebetulan pengukuran.

## 5. E5 — Fault tolerance (1 dan 3 Worker dimatikan pada 50 % progres)

Sumber: baris `exp=E5` pada `results/summary_agg.csv` (kolom `kill_workers` membedakan kedua
skenario) dan `results/raw/E5/<run_id>/events.jsonl`.

| Skenario | Makespan (detik) | Detection latency (detik) | Recovery time (detik) | Task diulang |
|---|---|---|---|---|
| 1 Worker mati | 31,96 ± 1,28 | 0,23 ± 0,03 | 0,65 ± 0,08 | 1,00 ± 0,00 |
| 3 Worker mati | 31,29 ± 1,15 | 0,17 ± 0,02 | 2,61 ± 0,50 | 2,67 ± 0,58 |

Kegagalan disuntikkan dengan `docker kill` pada container Worker, dan Master dijalankan dengan
`--no-inject-kills` agar tidak mengirim pesan `KILL` tambahan. Sebelum perbaikan ini kedua
mekanisme aktif bersamaan sehingga skenario satu Worker mati mematikan dua Worker.

Setiap run E5 berakhir dengan `VERIFY OK`, artinya hasil dekompresi tetap identik dengan aslinya
meskipun Worker dimatikan di tengah run. Event `worker_exit_injected`, `worker_dead`, dan
`task_requeued` pada `events.jsonl` menjadi bukti urutan kejadiannya, dan jumlah Worker yang mati
sama dengan `kill_workers` pada `spec.json`.

Detection latency di bawah 0,3 detik karena Worker yang mati langsung terlihat dari koneksi yang
tertutup ketika Master membaca socket, tanpa menunggu batas 20 detik. Batas 20 detik hanya
berlaku untuk Worker yang berhenti mendadak tanpa menutup koneksi. Recovery time adalah waktu
sampai task yang diulang selesai dikerjakan Worker lain.

Kedua skenario sedikit lebih cepat daripada E3 yang tidak kehilangan Worker (31,96 dan 31,29
berbanding 33,09 detik). Penyebabnya adalah kuota prosesor: sembilan container memakai 6,75 core
pada VM 6 vCPU, sehingga selalu ada rebutan inti. Ketika satu atau tiga container mati, kuota
tersisa turun menjadi 5,75 atau 4,5 core dan rebutan berkurang. Karena itu kesimpulan E5 bukan
pada makespan, melainkan pada terdeteksinya kegagalan di bawah 0,3 detik, pulihnya pekerjaan di
bawah 3 detik, dan tidak ada run yang gagal atau menggantung.

## 6. E6 — Skalabilitas jumlah Worker (1, 2, 4, 6, 9)

Sumber: baris `exp=E6` pada `results/summary_agg.csv`, dikelompokkan menurut `workers`.

| Worker | T (detik) | Speedup terhadap 1 Worker | Efficiency | Throughput (MB/s) |
|---|---|---|---|---|
| 1 | 118,65 ± 0,81 | 1,00 | 1,00 | 8,63 ± 0,06 |
| 2 | 77,47 ± 0,75 | 1,53 | 0,77 | 13,22 ± 0,13 |
| 4 | 52,09 ± 2,22 | 2,28 | 0,57 | 19,68 ± 0,85 |
| 6 | 38,38 ± 1,42 | 3,09 | 0,52 | 26,71 ± 1,01 |
| 9 | 33,50 ± 0,23 | 3,54 | 0,39 | 30,57 ± 0,21 |

Dua hal menonjol. Pertama, satu Worker container (118,65 detik) lebih lambat daripada sequential
(81,89 detik), sehingga speedup terhadap E1 untuk w = 1 hanya 0,69. Kedua, tambahan waktu yang
diperoleh makin kecil setelah enam Worker: 38,38 detik pada enam Worker dan 33,50 detik pada
sembilan Worker (12,7 % lebih pendek, padahal jumlah Worker bertambah 50 %), karena VM Colima
hanya diberi 6 vCPU.

Efisiensi turun paling tajam pada penambahan pertama, dari 1,00 pada w = 1 ke 0,77 pada w = 2,
lalu 0,57; 0,52; dan 0,39 pada w = 9. Pola ini sesuai pembagian 6 vCPU untuk sembilan proses
kompresi dan tambahan biaya tetap di Master.

Sebaran waktu pada E6 kecil, yaitu 0,23 sampai 2,22 detik (di bawah 6 % dari rata-rata), sehingga
perbedaan antar jumlah Worker jauh lebih besar daripada galat pengukuran. Run pemanasan dijalankan
sebelum rangkaian agar berkas dataset sudah di cache; tanpa pemanasan, pada percobaan pendahuluan
24 November 2026 run pertama satu Worker memerlukan 333,6 detik, sedangkan dua ulangan
berikutnya 112,7 dan 112,4 detik.

## 7. Penyebab speedup di bawah jumlah proses atau Worker

1. **Worker container lebih lambat daripada proses native.** Kompresi dijalankan pada
   `multiprocessing.Pool` di dalam container, sehingga ada salinan data melalui lapisan Docker
   dan VM. Satu Worker container memerlukan 118,65 detik untuk 257 task, sedangkan sequential
   pada mesin yang sama hanya 81,89 detik (1,45 kali lebih lambat per task).
2. **Jumlah vCPU VM lebih kecil daripada jumlah Worker.** VM Colima diberi 6 vCPU untuk sembilan
   Worker dengan total kuota 6,75 core. Buktinya, penambahan dari satu ke enam Worker
   memendekkan waktu 68 %, sedangkan penambahan dari enam ke sembilan Worker hanya 12,7 %.
3. **Pemrosesan di Master bersifat berurutan.** Master menerima, memverifikasi hash, dan menulis
   setiap chunk satu per satu. Throughput tertinggi yang tercatat 34,13 MB/s pada E5 tiga Worker
   mati dan 30,63 MB/s pada E4 dynamic, sementara uji socket container ke host sanggup
   513 MB/s, sehingga batasnya ada pada pemrosesan dan penulisan hasil, bukan pada jaringan.
4. **Overhead kerangka pengukuran relatif kecil pada konfigurasi ini.** Harness mencatat
   `system.csv` 1 Hz dan menghitung hash setiap task, tetapi perbandingan E1 (81,89 detik) dengan
   E2 p = 1 (80,82 detik) tidak menunjukkan tambahan di luar sebaran pengukuran.
5. **Batas sumber daya bersama.** Efisiensi E2 turun ke 0,48 pada p = 8 karena delapan proses
   `lzma` bersaing pada bandwidth memori dan cache, bukan karena komunikasi jaringan. Pola yang
   sama terlihat pada E6, yaitu efisiensi turun dari 0,77 pada dua Worker ke 0,39 pada sembilan
   Worker.

## 8. Keterbatasan pengukuran

1. Seluruh node berada pada satu mesin (ADR-019), sehingga angka tidak mewakili LAN lab dengan
   perangkat terpisah. Yang diukur adalah overhead virtualisasi dan pembagian CPU, bukan latensi
   jaringan fisik.
2. Kolom `cpu_avg_workers` pada `results/summary.csv` tidak dapat dipakai. Sampler membaca
   `cpu_percent` proses utama Worker, sedangkan kompresi berjalan pada proses anak di
   `multiprocessing.Pool`; akibatnya nilai terbaca hampir selalu 0 % dengan lonjakan tidak wajar.
   Analisis beban karena itu memakai `busy_sec` per Worker pada `metrics.json`
   (`results/figures/worker_load.png`). Kolom `cpu_avg_master` tetap sahih karena Master
   mengerjakan sendiri seluruh pemrosesan chunk.
3. Beban latar macOS tidak dapat dikendalikan penuh. Pada sesi pengambilan data pertama,
   konfigurasi yang sama (E3, sembilan Worker tanpa kegagalan) menghasilkan 50,61 detik pukul
   00.16 dan 31,2 detik pukul 01.03, sementara E1 tetap 81,89 dan 79,4 detik. Karena itu seluruh
   data terdistribusi diambil ulang dalam satu rangkaian (2026-11-25) dan data jendela sebelumnya
   diarsipkan di `results/archive/2026-11-25-jendela-awal/`. Kendali kestabilan E3 setelah
   rangkaian: 33,4 detik berbanding 33,09 ± 0,12 detik.
4. Payload chunk dihapus setelah `VERIFY OK` untuk menghemat disk, sehingga verifikasi ulang
   membutuhkan menjalankan eksperimen kembali. Bukti verifikasi tetap tersimpan pada
   `verify.log` dan `manifest.json`.
5. Dataset bersifat sintetis karena Silesia tidak tersedia luring. Komposisi dan seed dicatat
   sehingga hasil dapat direproduksi, tetapi rasio kompresi dan waktu per chunk tidak identik
   dengan korpus Silesia.
6. Eksperimen E7 (pengaruh ukuran chunk) tidak dijalankan, sehingga pengaruh ukuran chunk
   terhadap overhead jaringan belum diukur.
