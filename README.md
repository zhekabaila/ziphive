# ZipHive

Kompresi data terdistribusi dengan arsitektur Master-Worker. Dataset dipecah menjadi chunk
(task), Master membagikan task ke Worker lewat TCP, setiap Worker mengompresi task secara paralel
dengan `multiprocessing`, lalu Master mengumpulkan hasil dan memverifikasinya dengan SHA-256.

Proyek UAS mata kuliah Komputasi Paralel dan Sistem Terdistribusi, Informatika, Universitas
Siliwangi (Tema 16). Identitas kelompok dibaca dari `config/group.toml`.

## Status

| Bagian | Kondisi |
|---|---|
| Fase 0-9 | Selesai. Tag terakhir `phase-09-done` |
| Eksperimen resmi | 45 run (E1-E6, 3 ulangan) pada 10 node virtual; seluruh run `VERIFY OK`; `validate_results results/raw` mencetak `RESULTS VALID` |
| Hasil | `results/summary.csv`, `results/summary_agg.csv`, 7 grafik di `results/figures/` |
| Fase 10 | Selesai. Versi `1.0.0`, laporan DOCX, naskah video (`docs/DEMO_SCRIPT.md`), dan ZIP sumber di `dist/` |
| Fase 11 | Selesai. Versi `1.1.0`. Launcher sekali-klik macOS/Windows/Linux, injeksi kegagalan E5 dari Master, runbook `DEPLOYMENT-PHYSICAL.md` |
| Revisi pascafase 11 | Protokol v3 (spesifikasi mesin pada REGISTER), thread pengirim per Worker, `heartbeat_timeout` 60 detik, log per node, dan `python -m pcomp.monitor` (ADR-021). Run fisik 9 Worker 2026-11-22: 65 task, 256 MiB, 156,481 detik, 24 `worker_dead`; penyebabnya didiagnosis dan diperbaiki pada revisi ini |

Soal meminta minimal 10 node fisik. Eksperimen resmi pertama (2026-11-22) memakai 10 node virtual
di satu laptop (1 Master di host + 9 Worker container, ADR-015). Fase 11 menyiapkan pelaksanaan
ulang pada 10 perangkat fisik (ADR-016); setelah data fisik terkumpul, seluruh angka laporan
dibangun ulang dari hasil baru.

## Kebutuhan

- Python 3.11 atau lebih baru di semua node
- Dependensi runtime: `psutil`
- Dependensi dev: pytest, pytest-cov, pytest-timeout, ruff, mypy, types-psutil
- Dependensi analisis/grafik: matplotlib

## Setup cepat (pengembangan di satu laptop)

Untuk menjalankan test, gate, dan eksperimen di satu mesin:

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev,analysis]"
```

Untuk node Worker yang hanya menjalankan kompresi, cukup dependensi runtime:

```bash
python -m pip install -r requirements-worker.txt
```

Isi identitas kelompok di `config/group.toml` bila masih berupa placeholder. Banner setiap CLI
membaca berkas itu; program tetap berjalan dengan peringatan bila placeholder belum diisi.

Untuk menyiapkan laptop Master atau Worker pada perangkat fisik, pakai
[bagian panduan acuan](#panduan-acuan-setup-dan-menjalankan-di-perangkat-fisik) di bawah.

## Mulai cepat

```bash
# 1. Dataset sintetis 20 MiB
python -m pcomp.tools.make_dataset --out data/synth --size-mb 20 --seed 1 --files 4

# 2. Baseline satu proses, lalu verifikasi
python -m pcomp.sequential --input data/synth --out output/seq
python -m pcomp.tools.verify --manifest output/seq/manifest.json

# 3. Baseline paralel satu mesin, lalu verifikasi
python -m pcomp.local_parallel --input data/synth --out output/local --procs 4
python -m pcomp.tools.verify --manifest output/local/manifest.json

# 4. End-to-end 1 Master + 3 Worker di localhost
python scripts/e2e_local.py --workers 3
```

Keluaran yang diharapkan: `SEQUENTIAL OK`, `VERIFY OK`, `LOCAL OK`, `VERIFY OK`, `E2E OK`.

## Perintah

### Program utama

| Perintah | Fungsi |
|---|---|
| `python -m pcomp` | cetak banner identitas kelompok |
| `python -m pcomp --version` | cetak versi paket |
| `python -m pcomp.master --input DIR --out DIR` | jalankan Master |
| `python -m pcomp.worker --master HOST:PORT --id wN` | jalankan Worker |
| `python -m pcomp.monitor --out DIR` | ringkas hasil run: kematian Worker, gap heartbeat, latensi task |
| `python -m pcomp.monitor --out DIR --follow` | pantau run yang sedang berjalan |
| `python -m pcomp.sequential --input DIR --out DIR` | baseline satu proses (E1) |
| `python -m pcomp.local_parallel --input DIR --out DIR --procs P` | baseline paralel satu mesin (E2) |
| `python -m pcomp.bench.runner --exp E1..E6 --local` | harness benchmark |
| `python -m pcomp.bench.runner --exp E3 --lan` | Master untuk Worker di node lain |

Opsi Master: `--config`, `--host`, `--port`, `--input`, `--out`, `--algo`, `--level`,
`--chunk-mb`, `--repeat`, `--expect-workers`, `--min-workers`, `--max-concurrent-sends`,
`--scheduler static|dynamic`, `--heartbeat-interval`, `--heartbeat-timeout`, `--max-attempts`,
`--barrier-timeout`, `--inject-kills`, `--inject-kill-fraction`.
Opsi Worker: `--config`, `--master`, `--id`, `--procs`, `--throttle`, `--fail-after-tasks`,
`--fail-after-sec`, `--task-fail-rate`, `--seed`, `--socket-timeout`, `--protocol-version`.
Nilai default ada di `config/master.toml` dan `config/worker.toml`; CLI menimpa nilai TOML.

### Alat bantu

| Perintah | Fungsi |
|---|---|
| `python -m pcomp.tools.make_dataset --out DIR --size-mb N` | buat dataset sintetis deterministik |
| `python -m pcomp.tools.verify --manifest FILE` | verifikasi chunk terhadap manifest |
| `python -m pcomp.tools.validate_results results/raw` | validasi kelengkapan hasil resmi |
| `python -m pcomp.tools.inject_failure --events FILE --pid PID` | matikan Worker dari luar |
| `python -m pcomp.tools.download_corpus --url URL --out DIR` | unduh korpus resmi |
| `python scripts/check_node.py --master HOST:PORT` | periksa kesiapan node |
| `python scripts/launch_workers.py --print` | cetak perintah Worker dari `config/nodes.toml` |
| `python scripts/pack_source.py` | buat ZIP sumber di `dist/` |
| `python scripts/build_report.py` | bangun laporan DOCX di `reports/laporan/` |
| `python scripts/smoke_package.py` | bangun ZIP, periksa isinya, lalu jalankan dari nol (smoke gate Fase 10) |
| `python scripts/run_experiments.py --exps E1,E2,E3,E4,E5,E6` | orkestrasi E1-E6 pada 10 node virtual |
| `python scripts/bootstrap_node.py` | siapkan `.venv` dan dependensi di laptop ini (smoke: `SETUP OK`) |
| `python scripts/start_worker.py --master HOST:PORT --id wN` | launcher Worker untuk laptop fisik |
| `python scripts/start_master.py --workers 9` | launcher Master: dataset, rencana Worker, lalu Master |
| `python scripts/run_experiments.py --worker-mode external --exps E1,E2,E6,E3,E4,E5` | orkestrasi E1-E6 pada 9 laptop fisik |

### Test dan gate

| Perintah | Fungsi |
|---|---|
| `python -m pytest -m "not integration and not perf and not slow"` | unit test |
| `python -m pytest -m integration` | integration test |
| `python -m pytest -m slow` | uji 9 Worker lokal |
| `python scripts/gate.py --quick` | lint + unit test |
| `python scripts/gate.py` | Verification Gate penuh G1-G9 (wajib sebelum commit) |

Bila paket belum dipasang (`pip install -e .`), jalankan dengan `PYTHONPATH=src`, misalnya
`PYTHONPATH=src python scripts/gate.py`.

## Struktur repo

```
src/pcomp/            kode utama (Master, Worker, protokol, kompresi, metrik, harness)
tests/unit/           unit test per modul
tests/integration/    test dengan proses dan socket nyata
scripts/              gate, e2e, check_node, launch_workers, pack_source, run_experiments,
                      bootstrap_node, start_worker, start_master, node_common
config/               group.toml, master.toml, worker.toml, nodes.toml
docs/                 CODE_GUIDE.md, ANALYSIS.md, phase-logs/, evidence/, panduan-lengkap/
results/              raw/, summary.csv, summary_agg.csv, figures/, dev/ (hasil sim)
data/                 dataset (tidak masuk repo)
output/               keluaran run (tidak masuk repo)
```

Penjelasan setiap modul, class, dan fungsi penting ada di `docs/CODE_GUIDE.md`. Rancangan
komponen ada di `ARCHITECTURE.md`, alur kejadian di `FLOW.md`, dan format pesan di `PROTOCOL.md`.

## Menjalankan di 10 node virtual

1. Siapkan Master di host (Python 3.11+, `psutil`). Contoh:

   ```bash
   python -m pcomp.master --input data/bench1024 --out output/run1 \
     --expect-workers 9 --scheduler dynamic --host 0.0.0.0 --port 5050
   ```

   `data/bench1024` adalah dataset resmi laporan (1024 MiB, 8 berkas, seed 20261122). Dataset
   dibuat dengan `make_dataset` seperti pada bagian pemakaian cepat.

2. Siapkan sembilan Worker sebagai container dari image yang sama, dengan `PYTHONPATH` menunjuk
   ke kode di dalam container. Nama node, kuota CPU, dan kuota memori diambil dari
   `config/nodes-virtual.toml` (ADR-019). Contoh satu Worker:

   ```bash
   docker run -d --name ziphive-alif --hostname alif --cpus 0.5 --memory 352m \
     -v "$PWD":/app:ro -e PYTHONPATH=/app/src -w /app ziphive-node:min \
     python3 -m pcomp.worker --master host.docker.internal:5050 --id alif --procs 1
   ```

3. Tunggu sampai Master mencetak `MASTER OK` dan setiap Worker mencetak `WORKER OK (<nama>)`.
   Verifikasi hasil dengan `python -m pcomp.tools.verify --manifest output/run1/manifest.json`.

Prosedur lengkap, termasuk pemeriksaan `docker ps` dan pengambilan tangkapan layar bukti, ada di
`docs/evidence/RUNBOOK.md`. Ringkasan status gambar bukti ada di `docs/evidence/README.md`.

## Panduan acuan: setup dan menjalankan di perangkat fisik

Bagian ini adalah acuan operator: menyiapkan laptop, menjalankan Master, menjalankan Worker,
memeriksa jaringan, memantau run, dan menghentikannya. Runbook eksperimen resmi (E1–E6, hotspot,
pengumpulan bukti, troubleshooting lengkap) ada di `DEPLOYMENT-PHYSICAL.md`; naskah demo kelas ada
di `docs/DEMO_SCRIPT-LAB.md`.

Ringkasnya tiga langkah: `setup-node` di semua laptop, `start-worker` di setiap laptop Worker
(ID `w1`–`w9`), lalu `start-master` di laptop Master. Detail per sistem operasi ada di subbagian
berikut.

### 0. Peran, jumlah, dan prasyarat

| Peran | Jumlah | Tugas |
|---|---|---|
| Master | 1 laptop | Menyimpan dataset, membuka port 5050, membagi task, menulis `output/` |
| Worker | 1–9 laptop | Menyambung ke Master, mengompresi chunk, mengirim hasil |

- Python **3.11 atau lebih baru** di setiap laptop. Untuk Worker cukup dependensi runtime
  (`psutil`), tidak perlu menjalankan test.
- Seluruh laptop berada di satu jaringan (hotspot atau router) dan port **5050/tcp** dapat
  dijangkau dari Worker ke Master. Arah sebaliknya tidak dibutuhkan.
- Versi paket sama di semua laptop (`ZipHive 1.1.0`, `PROTOCOL_VERSION=3`). Versi berbeda
  ditolak Master saat pendaftaran (`WORKER DITOLAK VERSION_MISMATCH`).
- Master menjalankan `python -m pcomp.master` (kode yang sama dengan Worker), jadi kedua peran
  memakai checkout yang identik.
- `setup-node` hanya membuat `.venv` **di dalam folder proyek**; Python sistem tidak diubah dan
  tidak perlu hak administrator.

Cek versi Python sebelum mulai:

| OS | Perintah | Catatan |
|---|---|---|
| Windows (CMD) | `python --version` atau `py -3 --version` | Pasang dari python.org, centang **Add python.exe to PATH** |
| Windows (PowerShell) | `python --version` | Jangan pakai alias Microsoft Store |
| macOS | `python3 --version` | `python3` bawaan Xcode bisa 3.9; pakai python.org atau `brew install python@3.12` |
| Linux | `python3 --version` | Debian 11 ke bawah perlu backports atau deadsnakes |

### 1. Ambil kode (semua laptop)

Windows (Command Prompt):

```bat
cd /d C:\
git clone https://github.com/zhekabaila/ziphive.git
cd C:\ziphive
```

Windows (PowerShell):

```powershell
cd C:\
git clone https://github.com/zhekabaila/ziphive.git
cd C:\ziphive
```

macOS dan Linux:

```bash
git clone https://github.com/zhekabaila/ziphive.git
cd ziphive
```

Tanpa git: ekstrak `dist/ziphive-source-1.1.0.zip` lalu pastikan folder hasilnya bernama `ziphive`.
Hindari folder yang disinkronkan cloud (OneDrive, iCloud, Dropbox) saat eksperimen karena
sinkronisasi dapat memperlambat I/O.

### 2. Setup (sekali per laptop)

| OS | Cara termudah | Terminal |
|---|---|---|
| Windows | klik dua kali `setup-node.bat` | CMD: `setup-node.bat` · PowerShell: `.\setup-node.bat` |
| macOS | klik dua kali `setup-node.command` | `./setup-node.command` |
| Linux | — | `./setup-node.sh` |

Yang dilakukan: membuat `.venv`, memasang paket `pcomp` beserta `psutil`, lalu menjalankan
`scripts/check_node.py`. Berhasil bila baris terakhir **`SETUP OK`**. Bila gagal, pesannya
menyebut penyebabnya (misalnya `butuh Python 3.11`).

Catatan per OS:

- **Windows**: tutup pesan firewall dengan **Allow** saat menjalankan Master pertama kali. Bila
  `python` membuka Microsoft Store, matikan alias di Settings → Apps → App execution aliases, atau
  pakai `setup-node.bat` yang otomatis mencoba `py -3`.
- **macOS**: bila muncul *"cannot be opened because the developer cannot be verified"*, klik kanan
  berkas → **Open**, atau jalankan `xattr -d com.apple.quarantine setup-node.command`.
- **Linux**: bila `Permission denied`, jalankan `chmod +x setup-node.sh start-master.sh start-worker.sh`.

Variasi setup:

```bash
python scripts/bootstrap_node.py --check-only     # hanya periksa, cetak SETUP OK
python scripts/bootstrap_node.py --no-install     # buat .venv tanpa memasang paket (offline)
python scripts/bootstrap_node.py --python /usr/bin/python3.12   # pilih interpreter
```

### 3. Verifikasi node (semua laptop)

Windows:

```bat
.venv\Scripts\python.exe -m pcomp --version
.venv\Scripts\python.exe scripts\check_node.py
```

macOS dan Linux:

```bash
.venv/bin/python -m pcomp --version
.venv/bin/python scripts/check_node.py
```

Keluaran yang diharapkan: `ZipHive 1.1.0`, baris `OK python`, `OK psutil`, `OK paket`,
`OK protokol: PROTOCOL_VERSION=3`, `OK core`, `OK ram`, lalu `CHECK NODE OK`. Pastikan versi dan
`PROTOCOL_VERSION` **sama di semua laptop**.

### 4. Menjalankan Master (1 laptop)

| OS | Perintah |
|---|---|
| Windows | klik dua kali `start-master.bat`, atau CMD `start-master.bat` |
| macOS | klik dua kali `start-master.command`, atau `./start-master.command` |
| Linux | `./start-master.sh` |

Bentuk langsung dengan argumen (dipakai untuk eksperimen):

macOS dan Linux:

```bash
.venv/bin/python scripts/start_master.py --workers 9 --input data/bench --out output/master
```

Windows:

```bat
.venv\Scripts\python.exe scripts\start_master.py --workers 9 --input data/bench --out output/master
```

Yang dilakukan launcher, berurutan:

1. Mencetak rencana: `Master  : <IP_LAN>:5050 (bind 0.0.0.0, port 5050)`, dataset, folder hasil,
   jumlah Worker, dan perintah `start_worker.py` untuk setiap laptop Worker. **Catat IP ini** dan
   bagikan ke pemilik laptop Worker. IP berasal dari antarmuka LAN; alamat VPN/CGNAT (`100.x.x.x`)
   dilewati.
2. Membuat dataset bila belum ada (bawaan 2048 MiB, 8 berkas, seed `20261122`) atau mencetak
   `Dataset siap: <folder>`.
3. Menjalankan Master. Master mencetak tabel node saat Worker mendaftar, baris status 1 Hz selama
   run, lalu `MASTER OK` setelah semua task selesai. Log lengkap ada di `<out>/logs/master.log`.

Opsi penting `start_master.py`: `--workers N` (jumlah yang ditunggu), `--port`, `--input`, `--out`,
`--scheduler dynamic|static`, `--chunk-mb`, `--size-mb`/`--files`/`--seed`, `--no-dataset`,
`--inject-kills N`, `--inject-kill-fraction 0.5`, dan `--print-plan` (cetak rencana lalu keluar
dengan `PLAN OK`).

Buka firewall untuk port 5050 bila diminta, atau lewat terminal:

```bat
:: Windows, Command Prompt sebagai Administrator
netsh advfirewall firewall add rule name="ZipHive Master" dir=in action=allow protocol=TCP localport=5050
```

```bash
# macOS (sekali saja, Python di dalam .venv)
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add ~/ziphive/.venv/bin/python
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp ~/ziphive/.venv/bin/python

# Linux (ufw)
sudo ufw allow 5050/tcp
```

### 5. Menjalankan Worker (setiap laptop Worker)

| OS | Perintah |
|---|---|
| Windows | klik dua kali `start-worker.bat` |
| macOS | klik dua kali `start-worker.command` |
| Linux | `./start-worker.sh` |

Pada pemanggilan pertama launcher bertanya dua hal, lalu menyimpan jawabannya di
`config/worker.local.toml` sehingga pemanggilan berikutnya tidak bertanya lagi:

```
IP Master (tanpa port, port 5050): 192.168.43.10
ID Worker (mis. w1): w3
```

Bentuk langsung tanpa pertanyaan:

macOS dan Linux:

```bash
.venv/bin/python scripts/start_worker.py --master 192.168.43.10:5050 --id w3 --procs 1
```

Windows:

```bat
.venv\Scripts\python.exe scripts\start_worker.py --master 192.168.43.10:5050 --id w3 --procs 1
```

Ketentuan:

- `--id` harus unik: `w1` sampai `w9` (atau nama anggota kelompok).
- `--procs 1` untuk mode resmi; `procs` lebih besar hanya untuk uji lokal.
- `--throttle 0.25` hanya untuk Worker yang sengaja diperlambat pada E4; kembalikan dengan
  `--throttle 0` setelahnya. Nilai tersimpan, jadi cukup sekali.
- Launcher menjalankan Worker berulang: setelah `WORKER OK (w3)` ia menunggu run berikutnya dan
  menyambung lagi otomatis, termasuk setelah Master mengirim `KILL` (skenario E5). Selama Master
  belum menyala, baris gagal menyambung muncul berkala dengan jeda yang makin panjang — itu normal.
- Log Worker: `logs/worker-<id>.log` (ditampilkan launcher sebagai `Log: ...`). Biarkan jendela
  launcher tetap terbuka; hentikan dengan **Ctrl+C**.

Worker harus dinyalakan **sebelum** Master, karena Master hanya menunggu 120 detik sejak mulai
mendengarkan (bisa dipercepat atau diperpanjang lewat opsi `--min-workers` dan
`--barrier-timeout` pada Master).

### 6. Cek jaringan dari laptop Worker

```bash
# macOS / Linux
.venv/bin/python scripts/check_node.py --ping-master --master 192.168.43.10:5050
```

```bat
:: Windows
.venv\Scripts\python.exe scripts\check_node.py --ping-master --master 192.168.43.10:5050
```

Baris `OK master: ... menerima koneksi TCP` berarti jalur Worker → Master terbuka. Bila gagal
padahal IP benar, curigai *client isolation* pada hotspot: pindah ke router biasa atau matikan
isolasi klien.

Uji bandwidth wajib sebelum eksperimen (satu run 2048 MiB mengirim sekitar 2 GiB dari Master).
Di Master jalankan `.venv/bin/python -m http.server 8000 --directory data/bench`
(Windows: `.venv\Scripts\python.exe -m http.server 8000 --directory data/bench`), lalu di Worker:

```powershell
# Windows PowerShell
$f = "$env:TEMP\uji.bin"
$t = Measure-Command { Invoke-WebRequest http://192.168.43.10:8000/text_00.txt -OutFile $f }
"{0:N2} MB/s" -f ((Get-Item $f).Length / 1MB / $t.TotalSeconds)
```

```bash
# macOS / Linux
curl -o /dev/null -w "kecepatan: %{speed_download} byte/s\n" http://192.168.43.10:8000/text_00.txt
```

Di bawah **1 MB/s** jangan menjalankan eksperimen: pindah ke router 5 GHz atau kabel LAN. Rincian
ambang dan penyebabnya ada di `DEPLOYMENT-PHYSICAL.md` bagian 4.1.

### 7. Memantau dan menghentikan run

- Master mencetak baris status 1 Hz: `done 12/65 · inflight 9 · 1.6 MB/s · 00:14 · dead 0`.
- Ringkasan dari berkas (boleh dijalankan di laptop Master saat run berjalan):

  ```bash
  .venv/bin/python -m pcomp.monitor --out output/master
  .venv/bin/python -m pcomp.monitor --out output/master --follow
  ```

  Isinya: jumlah Worker yang mati beserta alasannya, gap heartbeat, latensi task, dan hasil akhir.
- Berkas yang dapat dibaca saat insiden: `<out>/events.jsonl`, `<out>/system.csv`,
  `<out>/metrics.json`, `<out>/logs/master.log`, dan `logs/worker-<id>.log` di laptop Worker.
- Menghentikan: **Ctrl+C** di jendela Master mengakhiri run; **Ctrl+C** di jendela Worker
  menghentikan launcher-nya. Tidak perlu mematikan laptop.

### 8. Menjalankan eksperimen resmi

Seluruh orkestrasi dijalankan **di laptop Master**, setelah sembilan Worker menyala:

```bash
.venv/bin/python scripts/run_experiments.py --worker-mode external --port 5050 --exps E1,E2,E6,E3,E4,E5
```

Worker tetap menyala dan menyambung ulang ke run berikutnya, jadi laptop teman tidak perlu disentuh
lagi. Setiap run mencetak instruksi operator (jumlah Worker, `procs`, Worker yang diperlambat pada
E4, Worker yang dimatikan Master pada E5) dan menunggu Worker benar-benar terdaftar sebelum
menghitung waktu.

### 9. Menjalankan tanpa launcher (langsung modul)

Dipakai untuk demo dua laptop, uji cepat, atau bila launcher tidak diinginkan:

```bash
# Master
.venv/bin/python -m pcomp.master --input data/bench --out output/run1 \
  --host 0.0.0.0 --port 5050 --expect-workers 2 --scheduler dynamic

# Worker
.venv/bin/python -m pcomp.worker --master 192.168.43.10:5050 --id w1 --procs 1
```

Windows: ganti `.venv/bin/python` dengan `.venv\Scripts\python.exe`. Pada Master, Worker yang
kurang dari `--expect-workers` membuat run menunggu sampai `--barrier-timeout` habis; tambahkan
`--min-workers N` bila run boleh dimulai dengan jumlah lebih kecil.

### 10. Troubleshooting ringkas

| Gejala | Penyebab umum | Tindakan |
|---|---|---|
| `SETUP GAGAL: butuh Python 3.11` | Python sistem terlalu lama (macOS Xcode 3.9, Debian 11) | Pasang Python 3.11+ dari python.org/Homebrew/backports, ulangi `setup-node` |
| `WORKER GAGAL: --master dan --id wajib diisi` | Launcher dijalankan non-interaktif | Berikan `--master` dan `--id` pada pemanggilan pertama |
| `WORKER DITOLAK VERSION_MISMATCH` | Versi kode berbeda antar laptop | `git pull`, ulangi `setup-node` di semua laptop, cek `python -m pcomp --version` |
| `WORKER DITOLAK SERVER_FULL` berulang | Worker berlebih, atau baru dimatikan Master pada E5 | Normal; launcher mencoba lagi. Bila terus terjadi, ada lebih dari 9 Worker |
| Worker `timed out`, Master mencetak `100.x.x.x` | IP yang dipakai berasal dari VPN (CGNAT) | Pakai IP LAN (`start_master.py --print-plan`), matikan VPN |
| `MASTER GAGAL: hanya N dari 9 Worker terdaftar` | Laptop belum menyala, IP salah, atau hotspot mengisolasi klien | Cek `check_node.py --ping-master`, ganti jaringan, ulangi |
| Run sangat lambat atau banyak `heartbeat timeout` | Wi-Fi 2,4 GHz, hemat daya, atau bandwidth < 1 MB/s | Pindah 5 GHz/kabel, matikan hemat daya, ukur bandwidth lebih dulu |
| `procs Worker harus 1` | `procs` bukan 1 di laptop Worker | `--procs 1` pada launcher Worker |
| Windows: `python` membuka Microsoft Store | Alias bawaan Windows | Matikan alias di Settings → Apps → App execution aliases, atau pakai `py -3` |

Tabel lengkap ada di `DEPLOYMENT-PHYSICAL.md` bagian 9.

## Hasil eksperimen

Hasil resmi hanya berasal dari `results/raw/` dan diringkas ke `results/summary.csv` serta
`results/summary_agg.csv`. Validasi cepat:

```bash
python -m pcomp.tools.validate_results results/raw
```

Keluaran terakhir: 45 run (E1 3, E2 12, E3 3, E4 6, E5 6, E6 15), seluruhnya `VERIFY OK`, dan
`RESULTS VALID`. Analisis beserta angka per eksperimen ada di `docs/ANALYSIS.md`. Hasil algoritma
`sim` hanya untuk test dan disimpan terpisah di `results/dev/`, tidak dipakai di laporan.

## Dokumentasi

| Berkas | Isi |
|---|---|
| `AGENTS.md` | aturan kerja agent |
| `PLAN.md` | rencana dan status per fase |
| `SDLC.md` | siklus pengembangan, gate, aturan commit |
| `ARCHITECTURE.md` | komponen, state machine, pembagian proses |
| `FLOW.md` | urutan kejadian Master-Worker |
| `PROTOCOL.md` | format frame dan pesan |
| `EXPERIMENTS.md` | rancangan E1-E6 dan metrik |
| `DEPLOYMENT.md` | persiapan node virtual dan checklist |
| `DEPLOYMENT-PHYSICAL.md` | runbook 10 perangkat fisik (launcher, jaringan, E4/E5, troubleshooting) |
| `docs/DEMO_SCRIPT-LAB.md` | langkah demo langsung di lab dengan 9 laptop (take video) |
| `TESTING.md` | strategi pengujian |
| `ASSETS.md` | sumber dataset, pustaka, formula, lisensi |
| `docs/CODE_GUIDE.md` | panduan kode per modul dan perintah |
| `docs/ANALYSIS.md` | analisis hasil eksperimen |
| `docs/DEMO_SCRIPT.md` | naskah video demo maksimal 5 menit dan checklist rekaman |
| [`docs/panduan-lengkap/`](docs/panduan-lengkap/README.md) | panduan lengkap 17 bab: arsitektur, protokol, alur, load balancing, fault tolerance, hasil, deploy, troubleshooting |
| `SUBMISSION.md` | isi paket pengumpulan |

## Paket pengumpulan

```bash
python scripts/build_report.py      # laporan DOCX di reports/laporan/
python scripts/pack_source.py       # ZIP sumber di dist/
python scripts/smoke_package.py     # periksa isi ZIP lalu jalankan dari nol
```

Laporan memakai angka dari `results/summary.csv` dan `docs/ANALYSIS.md`, sedangkan naskah video
demo ada di `docs/DEMO_SCRIPT.md`. Gambar yang belum tersedia tetap ditandai kotak placeholder di
dalam laporan beserta instruksi pengambilannya.

## Catatan

- Dataset tidak masuk repo. Dataset sintetis dibuat ulang dengan `make_dataset` (seed dan SHA-256
  dicatat di `ASSETS.md`); korpus Silesia/Canterbury diunduh lewat `download_corpus.py` dari URL
  resmi.
- Seluruh proses inti memakai `spawn` dan dapat dihentikan dengan bersih; setiap socket memiliki
  timeout.
- Hasil algoritma `sim` tidak boleh dipakai sebagai data laporan.
