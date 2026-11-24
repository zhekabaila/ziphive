# SUBMISSION.md — Paket Pengumpulan

## 1. Source code (ZIP atau RAR)
Dibuat oleh `python scripts/pack_source.py`. Isi: `src/`, `tests/`, `scripts/`, `config/`, dokumen `.md`, `pyproject.toml`, `requirements*.txt`, `results/` (ringkasan dan grafik), `docs/`. Tanpa `data/`, `output/`, `.venv`, `.git`. Periksa bahwa kode Master, Worker, komunikasi, load balancing, fault tolerance, dan pengukuran performa ada.

## 2. Laporan (DOCX, gaya skill `laporan-akademik-id`)
| Bagian | Isi | Sumber di repo |
|---|---|---|
| BAB I Pendahuluan | Latar belakang (komputasi paralel, kompresi data, alasan Master–Worker), Tujuan | ASSETS.md, README |
| BAB II Studi Pustaka | Komputasi paralel dan terdistribusi, Master–Worker, multiprocessing, load balancing, fault tolerance, algoritma kompresi, metrik (speedup, efficiency) | ASSETS.md |
| BAB III Metodologi | Rancangan percobaan (E1 sampai E7), arsitektur dan topologi, mekanisme kerja (task decomposition, protokol, scheduler, heartbeat), konfigurasi node dan jaringan | ARCHITECTURE, FLOW, PROTOCOL, EXPERIMENTS, DEPLOYMENT |
| BAB IV Hasil dan Pembahasan | Implementasi, hasil pengukuran (tabel dan grafik), analisis data tiap eksperimen | CODE_GUIDE, results/, ANALYSIS |
| Kesimpulan | Jawaban atas tujuan, keterbatasan, saran | ANALYSIS |

Aturan: bahasa formal mahasiswa, tanpa simbol khas AI, setiap gambar diberi nomor, keterangan, dan placeholder dengan instruksi pengambilan gambar. Daftar gambar yang perlu diambil manual: topologi 10 node virtual (tangkapan layar 10 container beserta IP, bukan foto 10 perangkat fisik), terminal Master dan 9 Worker berjalan, dashboard atau grafik hasil, bukti Worker dimatikan lalu pulih. Sertakan sumber aset sesuai ASSETS.md. Isi identitas kelompok dari `config/group.toml`.

## 3. Video demo (maks 5 menit, MP4)
| Menit | Isi |
|---|---|
| 0:00-0:30 | Perkenalan kelompok, tema, tangkapan layar 10 node virtual |
| 0:30-1:00 | Arsitektur singkat |
| 1:00-2:30 | Jalankan Master dan 9 Worker, tunjukkan progres dan distribusi task per Worker |
| 2:30-3:30 | Matikan satu Worker, tunjukkan deteksi dan requeue, run tetap selesai |
| 3:30-4:30 | Ringkasan hasil: speedup dan scalability, `VERIFY OK` |
| 4:30-5:00 | Penutup |
Bukti 10 node virtual harus terlihat jelas: daftar 10 container beserta IP dan hostname, serta pernyataan bahwa seluruh node berjalan pada satu laptop dengan kuota CPU dan memori berbeda per node (ADR-019).

## 4. Checklist akhir
- [x] Gate penuh lulus di `main` (2026-11-25, G1-G9 PASS)
- [x] Data final 45 run di `results/summary.csv`, `validate_results` mencetak `RESULTS VALID`
- [x] Angka di laporan sama dengan `results/summary.csv` (data 2026-11-25, dataset 1024 MiB)
- [x] Laporan DOCX dibangun ulang dengan 11 gambar tersemat
- [ ] Uji clone bersih berhasil
- [ ] Nomor gambar dan tabel diperiksa ulang setelah placeholder diganti
- [ ] Placeholder laporan diisi user: kelas, logo kampus, Gambar 3.1, Gambar 3.2, Gambar 3.3,
      daftar isi (F9), dan rujukan pustaka
- [ ] ZIP terbuat dan isinya diperiksa
- [ ] Video MP4 maksimal 5 menit

## 5. Placeholder yang masih harus diisi user
| Letak | Isi yang diperlukan |
|---|---|
| Halaman judul | Kelas, logo kampus |
| Gambar 3.1 | Diagram topologi 10 node virtual (draw.io atau Figma) |
| Gambar 3.2 | Tangkapan layar `docker ps` beserta IP dan hostname kesepuluh node |
| Gambar 3.3 | Tangkapan layar terminal Master dan sembilan Worker berjalan |
| Daftar isi, daftar gambar, daftar tabel | Perbarui medan Word (F9) setelah semua isi selesai |
| Daftar pustaka | Buku dan situs yang benar-benar dipakai, sesuaikan gaya sitasi |
