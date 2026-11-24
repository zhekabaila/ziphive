# ASSETS.md — Sumber Resmi Aset Pendukung

Soal mewajibkan sumber resmi setiap aset (dataset, formula, file sample). Berkas ini mencatat
tanggal akses, ukuran, dan SHA-256 dari data yang benar-benar ada. Nilai yang belum dapat
diverifikasi tetap ditandai `PERLU DIVERIFIKASI USER` atau `PERLU DIISI USER` dan tidak diisi
dengan tebakan.

Pembaruan terakhir: 2026-11-25 (data final E1-E6).

## 1. Dataset

| Aset | Sumber resmi | Keterangan | Tanggal akses | Ukuran | SHA-256 |
|---|---|---|---|---|---|
| Dataset sintetis `data/bench1024` | dibuat `python -m pcomp.tools.make_dataset` | 8 berkas, seed `20261122`, dibuat 2026-11-24T09:03:20+00:00 | 2026-11-24 | 1.073.741.824 byte (1024 MiB) | lihat tabel 1.1 |
| Silesia Corpus | https://sun.aei.polsl.pl/~sdeor/index.php?page=silesia — `PERLU DIVERIFIKASI USER` | 12 berkas, sekitar 211 MB, benchmark kompresi (S. Deorowicz) | TIDAK DIPAKAI | TIDAK ADA DATA | TIDAK ADA DATA |
| Canterbury Corpus (Large) | https://corpus.canterbury.ac.nz/ — `PERLU DIVERIFIKASI USER` | berkas besar untuk benchmark kompresi | TIDAK DIPAKAI | TIDAK ADA DATA | TIDAK ADA DATA |

Silesia dan Canterbury tidak diunduh pada pelaksanaan ini; seluruh eksperimen resmi memakai
dataset sintetis. Kedua tautan belum dibuka ulang oleh agent, sehingga status verifikasinya
diserahkan ke user.

### 1.1 Berkas dataset sintetis

Sumber nilai: `data/bench1024/dataset.json` (berkas ini ditulis oleh `make_dataset`). Ukuran
setiap berkas 134.217.728 byte (128 MiB). Dataset 2048 MiB pada rancangan awal tidak dipakai
karena ruang disk laptop tersisa di bawah lima gibibyte; ukurannya dicatat di `docs/ANALYSIS.md`
bagian 8 dan pada laporan subbab 4.8.

| Berkas | Jenis | SHA-256 |
|---|---|---|
| `text_00.txt` | teks | `974c421c7b2849973ce8af759c85c853c124e89ee794ad7a45abafb0d9a1683a` |
| `random_01.bin` | acak | `bdc6fb83308027d06e93dd2732ea91f9dcde747bdfcfaa386ecf38a5eeb06f88` |
| `repeat_02.dat` | berulang | `bbcc35b309046e78c9a5e05941164481cb748cdb0301839f65d4683f9242b12d` |
| `mixed_03.dat` | campuran | `5f1142f197199906a62cd316fe8cb6f3a718c7ca86a07c2188284a79b158748b` |
| `text_04.txt` | teks | `fed5fb26bfdcbbb9bb63924f2b619a73cab600efbab2f839145aa0ed1e360b8f` |
| `random_05.bin` | acak | `625a0494282b11598462b9ccd4916641a10c5959ceb4df53270ff42bb6a5af2f` |
| `repeat_06.dat` | berulang | `b97244ea508ca02933f16d6bd790dca3f8fa2538443f1720222e124af36cab2d` |
| `mixed_07.dat` | campuran | `ead44b0e6240f031abab309ae194ee8ab6ab6602d96db03172010dba57cc1e15` |

Dataset tidak ikut repo (`data/` masuk `.gitignore`). Berkas dapat dibuat ulang dengan seed dan
jumlah berkas yang sama; SHA-256 di atas dapat dipakai untuk memeriksa hasil pembuatan ulang.

## 2. Grafik hasil eksperimen

Berkas di `results/figures/`, dibangun oleh `python -m pcomp.bench.report` (dipanggil harness
`bench/runner.py`) dari `results/summary.csv`. Nilai di bawah adalah hasil pembangunan ulang dari
data final 2026-11-25.

| Berkas | Ukuran (byte) | SHA-256 |
|---|---|---|
| `cpu_mem.png` | 72.293 | `771ab168e42f9a788116910408006ee9ad432c9c12d6c7012f0abf44e369b629` |
| `efficiency.png` | 43.255 | `347ea0dcb3df5f7138da3e04345735536922fff20a60aecdaf0dd1ea6c5efceb` |
| `recovery_timeline.png` | 66.701 | `73acc064edef36cb8e56758448390403a3f4b8cc0f65e1edebc1122219fac289` |
| `speedup.png` | 50.551 | `c58496e0f2e5ea131fb2f7305d53a7a61fdc2565e2f6e5b939cf31501e2ea5e9` |
| `throughput.png` | 47.037 | `60f13b449ec20a07379ccde8d751ed4cdb8dc4138a7e89cb5cb5e0c43efc1a2d` |
| `time_vs_workers.png` | 46.652 | `f72a7d6c3492d3094eeba03826f84c2d91ebb2effa615617fe9a3c2ad1ee939b` |
| `worker_load.png` | 29.690 | `0b8db3e99dcce62140d7c3118d0bc4868ff7b63c54010c225582d3d7f45b8d93` |

## 3. Tangkapan layar bukti

Diambil user pada 2026-11-22 sesuai `docs/evidence/RUNBOOK.md`. Berkas berada di `reports/`
yang masuk `.gitignore`, sehingga tidak ikut commit atau ZIP sumber.

| Berkas | Waktu | Ukuran (byte) | SHA-256 |
|---|---|---|---|
| `10-node-virtual.png` | 18.45 | 793.042 | `3bbdea3cd1bec23bee8c54c256d774aae72487e64e4fe600ab1d80c3b5b71a2b` |
| `master-terminal.png` | 18.49 | 273.690 | `dcae054df9de2950f9c14304f3d72477d8f26001d76c3e98e1693f0615f92751` |
| `worker-terminal.png` | 18.52 | 167.855 | `e5f94b0e05b10242d915d204419d163222f3554e6b2a799d0599802d8f63475a` |
| `e5-worker-mati.png` | 19.01 | 316.497 | `47d7597ab59d24172ac9117e9620fb6b17fc76dd2bd1b9d30e2da164377f0da1` |

Isi yang terverifikasi pada setiap gambar dicatat di `docs/evidence/README.md` bagian 3a. Angka
yang terlihat pada gambar berasal dari run bukti, bukan dari eksperimen resmi.

## 4. Pustaka dan dokumentasi

| Aset | Sumber resmi | Versi yang dipakai | Tanggal akses |
|---|---|---|---|
| Python | https://docs.python.org/3/ | 3.11+ (host uji 3.14.4, container Worker 3.12.13) | TIDAK DICATAT |
| `multiprocessing` | https://docs.python.org/3/library/multiprocessing.html | stdlib | TIDAK DICATAT |
| `socket` | https://docs.python.org/3/library/socket.html | stdlib | TIDAK DICATAT |
| `lzma`, `bz2`, `gzip` | https://docs.python.org/3/library/lzma.html, https://docs.python.org/3/library/bz2.html, https://docs.python.org/3/library/gzip.html | stdlib | TIDAK DICATAT |
| `hashlib`, `tomllib` | https://docs.python.org/3/library/hashlib.html, https://docs.python.org/3/library/tomllib.html | stdlib | TIDAK DICATAT |
| psutil | https://psutil.readthedocs.io | `psutil>=5.9` (host 7.2.2, container 5.9.8) | TIDAK DICATAT |
| matplotlib | https://matplotlib.org/stable/ | `matplotlib>=3.7` (host 3.11.2) | TIDAK DICATAT |
| pytest, pytest-cov, pytest-timeout, ruff, mypy, types-psutil | dokumentasi resmi masing-masing proyek | lihat `requirements-dev.txt` | TIDAK DICATAT |

Daftar dependensi resmi ada di `pyproject.toml`, `requirements.txt`, `requirements-worker.txt`,
dan `requirements-dev.txt`. Versi host/container di atas adalah versi yang tercatat pada
pelaksanaan 10 node virtual (`docs/phase-logs/PHASE-08.md` dan `PHASE-09.md`).

## 5. Formula

Rumus yang dipakai implementasi (lihat `src/pcomp/metrics/calc.py`):

| Metrik | Rumus | Implementasi |
|---|---|---|
| Speedup | `S(n) = T_base / T(n)` | `calc.speedup` |
| Efficiency | `E(n) = S(n) / n` | `calc.efficiency` |
| Throughput | `(total byte / MiB) / waktu detik` | `calc.throughput_mbs` |
| Imbalance factor | `max(busy_i) / mean(busy_i)` | `calc.imbalance_factor` |
| Detection latency | `t(worker_dead) - t(kill)` | `calc.detection_latency` |
| Recovery Time | `t(task_done terakhir dari task yang di-requeue) - t(kill)` | `calc.recovery_time` |

Rujukan buku atau paper untuk speedup, efficiency, dan hukum Amdahl: `PERLU DIISI USER` (penulis,
tahun, judul, halaman). Agent tidak mencantumkan rujukan yang belum dapat diverifikasi.

## 6. Lisensi dan ketentuan penggunaan

| Aset | Status |
|---|---|
| Kode ZipHive | Belum ada berkas lisensi di repo; status lisensi `PERLU DIPUTUSKAN USER` |
| Dataset sintetis | Dibuat sendiri oleh `tools/make_dataset.py`; tidak memuat karya pihak lain |
| Silesia Corpus | Ketentuan penggunaan `PERLU DIVERIFIKASI USER` (belum diunduh) |
| Canterbury Corpus | Ketentuan penggunaan `PERLU DIVERIFIKASI USER` (belum diunduh) |

Dataset tidak ikut repo (`data/` di-ignore). Yang disertakan hanya skrip pembuat/unduh dan
checksum, sehingga pemakai harus mengunduh sendiri dari sumber resmi.
