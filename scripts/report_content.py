"""Isi laporan UAS ZipHive (PLAN.md P10-T2).

Seluruh angka pada berkas ini disalin dari satu run pada `output/demo`, yaitu
pelaksanaan 24 November 2026 dengan satu Master dan sembilan Worker pada
sepuluh laptop fisik: `metrics.json`, `events.jsonl`, `system.csv`, dan
`manifest.json`. Grafik pada `reports/img/demo-*.png` dibangun dari berkas yang
sama. Tidak ada angka yang dikarang. Data eksperimen node virtual tidak dipakai
pada laporan ini. Bagian yang datanya belum tersedia ditandai
`PERLU DIISI USER` sesuai SUBMISSION.md bagian 2.

Penanda format di dalam teks: **teks** menjadi tebal dan `teks` menjadi huruf
monospasi. Kedua penanda diolah oleh `scripts/build_report.py` dan tidak muncul
pada dokumen akhir.
"""

from __future__ import annotations

from typing import Any

BLOCKS: list[tuple[str, Any]] = [
    # ------------------------------------------------------------------ BAB I
    ("h1", ("BAB I", "PENDAHULUAN")),
    ("h2", "1.1 Latar Belakang"),
    (
        "p",
        "Komputasi paralel merupakan pendekatan pemrosesan yang membagi satu pekerjaan besar "
        "menjadi beberapa bagian yang dikerjakan secara bersamaan, baik pada satu mesin dengan "
        "beberapa proses maupun pada beberapa mesin yang terhubung melalui jaringan. Pendekatan "
        "ini dipakai ketika beban kerja bersifat komputasi intensif dan bagian-bagian pekerjaannya "
        "dapat diselesaikan tanpa saling menunggu. Kompresi data termasuk pekerjaan semacam itu, "
        "karena setiap potongan data dapat dikompresi secara mandiri tanpa mengetahui isi potongan "
        "lain.",
    ),
    (
        "p",
        "Kompresi data bertujuan memperkecil ukuran berkas agar biaya penyimpanan dan pengiriman "
        "berkurang. Pada algoritma berbasis kamus seperti `lzma`, proses kompresi menuntut CPU dan "
        "memori yang besar. Satu proses kompresi pada satu mesin karena itu hanya memakai sebagian "
        "kecil kapasitas perangkat yang tersedia, sedangkan waktu penyelesaian menjadi panjang. "
        "Kondisi tersebut mendorong penggunaan beberapa proses sekaligus dalam satu mesin, lalu "
        "ditingkatkan lagi dengan membagi pekerjaan ke beberapa mesin.",
    ),
    (
        "p",
        "Pemrosesan pada satu mesin dibatasi jumlah inti prosesor dan kapasitas memori. Ketika "
        "beban kerja harus diselesaikan dalam waktu yang lebih singkat, kapasitas tambahan "
        "diperoleh dengan memakai beberapa mesin yang saling terhubung. Sistem terdistribusi "
        "memungkinkan penambahan mesin tanpa mengganti perangkat yang sudah berjalan, tetapi "
        "memunculkan persoalan baru berupa pembagian beban, pemantauan kondisi setiap mesin, dan "
        "penanganan mesin yang berhenti di tengah pekerjaan.",
    ),
    (
        "p",
        "Arsitektur Master-Worker dipilih karena memisahkan pengelolaan pekerjaan dari pelaksanaan "
        "pekerjaan. Master memegang daftar bagian pekerjaan yang belum selesai, membagikannya, dan "
        "memeriksa hasil, sedangkan Worker hanya mengerjakan bagian yang diberikan. Pemisahan ini "
        "membuat penambahan atau pengurangan Worker tidak mengubah logika pembagian pekerjaan. "
        "Seluruh komunikasi melewati Master sehingga setiap Worker tidak perlu mengetahui "
        "keberadaan Worker lain, dan pembagian beban dapat dipusatkan pada satu tempat.",
    ),
    (
        "p",
        "Pada pelaksanaan tugas UAS Tema 16 Distributed Data Compression, dirancang aplikasi "
        "bernama ZipHive yang memecah dataset menjadi chunk berukuran 4 MiB, membagikan chunk "
        "tersebut ke sembilan Worker melalui koneksi TCP, dan mengumpulkan kembali hasil kompresi "
        "beserta verifikasi SHA-256. Sesuai tuntutan soal mengenai minimal sepuluh node, sistem "
        "dijalankan pada sepuluh laptop fisik dalam satu jaringan lokal pada 24 November 2026, "
        "yaitu satu laptop sebagai Master dan sembilan laptop lain sebagai Worker. Laporan ini "
        "membahas satu run yang benar-benar dijalankan pada konfigurasi tersebut, termasuk "
        "gangguan jaringan yang terjadi selama run berlangsung.",
    ),
    ("h2", "1.2 Rumusan Masalah"),
    (
        "p",
        "Berdasarkan latar belakang tersebut, masalah yang dibahas dirumuskan sebagai berikut:",
    ),
    (
        "numbers",
        [
            "Bagaimana merancang sistem kompresi data "
            "terdistribusi dengan arsitektur Master-Worker "
            "yang dapat dijalankan pada sepuluh node fisik.",
            "Bagaimana membagi tugas secara seimbang di antara Worker yang berjalan pada perangkat "
            "berbeda dengan kecepatan dan koneksi yang tidak sama.",
            "Bagaimana menjaga agar proses tetap selesai ketika satu atau beberapa Worker berhenti "
            "di tengah pekerjaan.",
            "Seberapa besar kapasitas paralel yang benar-benar terpakai pada satu run sepuluh "
            "node, "
            "serta faktor apa yang membatasi pemanfaatan kapasitas tersebut.",
        ],
    ),
    ("h2", "1.3 Tujuan"),
    (
        "p",
        "Tujuan yang ingin dicapai pada tugas ini adalah sebagai berikut:",
    ),
    (
        "numbers",
        [
            "Membangun sistem kompresi data terdistribusi berbasis Master-Worker yang memakai "
            "protokol TCP, proses paralel di setiap Worker, penjadwalan dinamis, dan pemantauan "
            "heartbeat.",
            "Menjalankan sistem pada sepuluh laptop fisik dan mencatat waktu penyelesaian, "
            "throughput, serta rasio kompresi yang dihasilkan.",
            "Mengukur sebaran beban antar Worker dan menilai keadilan pembagian tugas pada "
            "lingkungan yang koneksinya tidak stabil.",
            "Menguji ketahanan sistem terhadap kegagalan Worker, termasuk kegagalan yang sengaja "
            "disuntikkan Master, serta mengukur lama deteksi dan lama pemulihannya.",
            "Menganalisis penyebab kapasitas paralel yang tersedia belum terpakai sepenuhnya, "
            "berdasarkan waktu kerja dan waktu tunggu yang tercatat pada log kejadian.",
        ],
    ),
    ("h2", "1.4 Batasan Masalah"),
    (
        "p",
        "Ruang lingkup pembahasan dibatasi sebagai berikut:",
    ),
    (
        "bullets",
        [
            "Sepuluh node berupa sepuluh laptop fisik yang terhubung pada satu jaringan lokal, "
            "yaitu satu laptop sebagai Master dan sembilan laptop sebagai Worker. Perangkat "
            "tersebut memakai campuran sistem operasi macOS, Windows, dan Linux.",
            "Data yang dianalisis berasal dari satu run pada 24 November 2026. Run tersebut tidak "
            "diulang dan tidak disertai run pembanding pada perangkat yang sama.",
            "Dataset yang dipakai adalah dataset sintetis 256 MiB berisi empat berkas 64 MiB dan "
            "satu berkas metadata, dengan seed 20261122, bukan korpus Silesia.",
            "Algoritma kompresi yang diuji adalah `lzma` preset 6 dengan ukuran chunk 4 MiB.",
            "Master tidak direplikasi sehingga menjadi titik kegagalan tunggal, dan hal ini "
            "diperlakukan sebagai keterbatasan, bukan bagian yang diuji.",
            "Pengukuran jaringan dilakukan secara tidak langsung melalui waktu penugasan dan waktu "
            "penerimaan hasil, karena bandwidth serta latensi per node tidak diukur terpisah.",
        ],
    ),
    ("h2", "1.5 Sistematika Penulisan"),
    (
        "p",
        "Laporan disusun dalam empat bab. Bab I memuat latar belakang, rumusan masalah, tujuan, "
        "batasan, dan sistematika penulisan. Bab II "
        "memuat studi pustaka mengenai komputasi paralel "
        "dan terdistribusi, arsitektur Master-Worker, multiprocessing pada Python, penyeimbangan "
        "beban, fault tolerance, algoritma kompresi, serta metrik evaluasi yang dipakai. Bab III "
        "memuat metodologi yang mencakup rancangan sistem, topologi sepuluh laptop, mekanisme "
        "kerja, "
        "rancangan pengukuran, dan prosedur validasi. Bab IV memuat hasil implementasi, ringkasan "
        "run, sebaran beban antar Worker, kejadian kegagalan dan pemulihan, analisis throughput, "
        "serta keterbatasan pengukuran. Bagian terakhir memuat kesimpulan dan saran.",
    ),
    (
        "p",
        "Istilah teknis yang dipakai berulang pada laporan ini dirangkum pada Tabel 1.1 agar "
        "pembaca memiliki acuan yang sama sejak awal.",
    ),
    (
        "table",
        {
            "caption": "Tabel 1.1 Istilah dan Singkatan yang Dipakai pada Laporan",
            "widths": [2000, 6700],
            "header": ["Istilah", "Penjelasan"],
            "rows": [
                [
                    "Master",
                    "Proses pusat yang memecah dataset, membagikan task, dan memverifikasi hasil.",
                ],
                ["Worker", "Proses pekerja yang mengambil task, mengompresi, dan mengirim hasil."],
                [
                    "Task",
                    "Satu chunk berkas berukuran 4 MiB yang menjadi satuan pembagian pekerjaan.",
                ],
                [
                    "Scheduler",
                    "Penentu task berikutnya untuk setiap Worker, bersifat statis atau dinamis.",
                ],
                [
                    "Heartbeat",
                    "Pesan berkala dari Worker ke Master sebagai penanda Worker masih hidup.",
                ],
                [
                    "Imbalance factor",
                    "Rasio waktu sibuk terbesar terhadap rata-rata waktu sibuk Worker.",
                ],
                ["Makespan", "Waktu dari task pertama dikirim sampai hasil terakhir ditulis."],
                ["Manifest", "Berkas catatan hasil setiap chunk beserta ukuran dan SHA-256."],
                [
                    "Waktu sibuk",
                    "Jumlah lama kompresi task yang diselesaikan seorang Worker.",
                ],
                [
                    "Pemanfaatan kapasitas",
                    "Perbandingan waktu kerja seluruh Worker terhadap kapasitas waktu yang "
                    "tersedia.",
                ],
            ],
        },
    ),
    # ----------------------------------------------------------------- BAB II
    ("h1", ("BAB II", "STUDI PUSTAKA")),
    ("h2", "2.1 Komputasi Paralel dan Terdistribusi"),
    (
        "p",
        "Komputasi paralel adalah pelaksanaan beberapa "
        "bagian program secara bersamaan dengan tujuan "
        "memperpendek waktu penyelesaian. Pada satu mesin, paralelisme diperoleh melalui beberapa "
        "proses atau thread yang dijadwalkan oleh sistem operasi pada inti prosesor yang tersedia. "
        "Percepatan yang dicapai tidak pernah sebanding "
        "dengan jumlah inti karena selalu ada bagian "
        "pekerjaan yang berurutan, biaya pembuatan proses, "
        "dan perebutan sumber daya bersama seperti "
        "bandwidth memori dan cache.",
    ),
    (
        "p",
        "Komputasi terdistribusi melibatkan beberapa mesin yang saling terhubung melalui jaringan, "
        "sehingga kapasitas yang tersedia dapat melampaui kapasitas satu mesin. Konsekuensinya, "
        "pekerjaan harus dikirim melalui jaringan, hasilnya "
        "dikumpulkan kembali, dan kegagalan salah "
        "satu mesin harus ditangani tanpa menghentikan keseluruhan proses. Hal ini berbeda dengan "
        "komputasi paralel pada satu mesin, di mana seluruh proses berbagi memori dan tidak ada "
        "risiko mesin lain terputus.",
    ),
    (
        "p",
        "Pada tugas ini kedua pendekatan dipakai bersama. Pemrosesan paralel berjalan di dalam "
        "setiap Worker melalui sekumpulan proses, sedangkan pemrosesan terdistribusi berjalan di "
        "antara Master dan sembilan Worker. Pemisahan ini membuat beban kompresi dapat tersebar ke "
        "banyak inti prosesor yang berada di beberapa node.",
    ),
    ("h2", "2.2 Arsitektur Master-Worker"),
    (
        "p",
        "Arsitektur Master-Worker memisahkan peran pengelola pekerjaan dari peran pelaksana "
        "pekerjaan. Master memegang daftar task, mencatat status setiap task, dan memutuskan task "
        "mana yang dikirim ke Worker tertentu. Worker menerima task, mengerjakannya, lalu "
        "mengirimkan hasil kembali. Pada rancangan ini Worker tidak berkomunikasi satu sama lain, "
        "sehingga topologi yang terbentuk menyerupai bintang dengan Master sebagai pusat.",
    ),
    (
        "p",
        "Pemisahan peran tersebut memberikan dua keuntungan. Pertama, penambahan atau pengurangan "
        "Worker tidak mengubah logika pembagian task karena seluruh keputusan berada di Master. "
        "Kedua, pemantauan kondisi Worker dan pengembalian task yang gagal dapat dilakukan di satu "
        "tempat. Sebaliknya, Master menjadi titik kegagalan tunggal dan pusat lalu lintas data, "
        "sehingga kapasitasnya membatasi kinerja keseluruhan sistem.",
    ),
    ("h2", "2.3 Multiprocessing pada Python"),
    (
        "p",
        "Modul `multiprocessing` menyediakan proses "
        "terpisah yang masing-masing memiliki interpreter "
        "Python sendiri. Pendekatan ini dipilih karena proses kompresi bersifat terikat CPU, "
        "sehingga thread tidak memberi percepatan akibat adanya global interpreter lock. Setiap "
        "Worker menjalankan `Pool` berisi sejumlah proses, dan fungsi kompresi diletakkan pada "
        "tingkat teratas modul agar dapat dipanggil pada proses anak.",
    ),
    (
        "p",
        "Metode pembuatan proses disetel ke `spawn` agar kode berjalan sama pada macOS, Linux, dan "
        "Windows. Konsekuensi `spawn` adalah setiap proses anak memuat ulang modul dan tidak "
        "mewarisi keadaan proses induk, sehingga fungsi yang dikirim ke `Pool` harus berupa fungsi "
        "tingkat teratas tanpa lambda dan tanpa keadaan global yang dapat berubah. Rancangan ini "
        "memperlambat pembentukan proses pertama, tetapi membuat perilaku program seragam di semua "
        "platform.",
    ),
    ("h2", "2.4 Penyeimbangan Beban"),
    (
        "p",
        "Penyeimbangan beban menentukan cara task dibagikan ke Worker. Pada penjadwalan statis, "
        "seluruh task dibagi rata sejak awal berdasarkan urutan, tanpa memperhatikan kecepatan "
        "Worker. Cara ini sederhana dan murah, tetapi hasil akhirnya ditentukan oleh Worker "
        "terlambat karena Worker tersebut tetap menerima jumlah task yang sama. Pada penjadwalan "
        "dinamis, pembagian dilakukan sedikit demi sedikit sesuai permintaan Worker, sehingga "
        "Worker yang cepat akan mengambil lebih banyak task.",
    ),
    (
        "p",
        "Rancangan ZipHive memakai mekanisme credit. Worker mengirim permintaan sejumlah credit "
        "sesuai jumlah proses yang dimilikinya, dan Master mengirim satu task untuk setiap credit "
        "yang tersedia. Setiap kali satu task selesai, "
        "Worker mengirim permintaan satu credit baru. "
        "Antrean task diurutkan dari ukuran terbesar agar task besar tidak tertinggal pada akhir "
        "pekerjaan. Perbandingan kedua cara penjadwalan dirangkum pada Tabel 2.1.",
    ),
    (
        "table",
        {
            "caption": "Tabel 2.1 Perbandingan Penjadwalan Statis dan Dinamis",
            "widths": [1400, 3650, 3650],
            "header": ["Aspek", "Statis", "Dinamis"],
            "rows": [
                [
                    "Pembagian awal",
                    "Seluruh task dibagi rata secara round-robin sebelum pekerjaan dimulai.",
                    "Task dikirim satu per satu sesuai permintaan credit Worker.",
                ],
                [
                    "Penyesuaian kecepatan",
                    "Tidak ada, Worker lambat tetap menerima jumlah task yang sama.",
                    "Worker cepat meminta lebih banyak task sehingga menerima porsi lebih besar.",
                ],
                [
                    "Pengaruh Worker lambat",
                    "Menentukan akhir pekerjaan karena sisa task menumpuk di sana.",
                    "Berkurang karena porsi task Worker lambat menyusut dengan sendirinya.",
                ],
                [
                    "Biaya pengelolaan",
                    "Sangat kecil karena pembagian dilakukan sekali di awal.",
                    "Sedikit lebih besar karena setiap task memerlukan pertukaran credit.",
                ],
                [
                    "Ukuran pembeda",
                    "Makespan dan imbalance factor.",
                    "Makespan dan imbalance factor dengan beban Worker yang tidak seragam.",
                ],
            ],
        },
    ),
    ("h2", "2.5 Fault Tolerance"),
    (
        "p",
        "Fault tolerance adalah kemampuan sistem menyelesaikan pekerjaan walaupun sebagian "
        "komponennya berhenti. Pada arsitektur Master-Worker, kegagalan yang paling sering dibahas "
        "adalah Worker yang berhenti mendadak sehingga task yang sedang dikerjakannya tidak pernah "
        "menghasilkan jawaban. Tanpa penanganan, task tersebut tetap berstatus terkirim dan "
        "pekerjaan tidak pernah selesai.",
    ),
    (
        "p",
        "ZipHive mendeteksi kegagalan melalui dua jalur. Pertama, koneksi socket yang tertutup "
        "langsung terbaca sebagai akhir aliran data sehingga Worker dapat ditandai mati tanpa "
        "menunggu batas waktu. Kedua, Master memeriksa tanda terakhir hidup setiap Worker, dan "
        "Worker yang tidak mengirim pesan apa pun melebihi batas waktu dinyatakan mati. Setelah "
        "Worker dinyatakan mati, seluruh task yang masih tercatat padanya dikembalikan ke antrean "
        "dengan penghitung percobaan ditambah satu, lalu diambil Worker lain.",
    ),
    (
        "p",
        "Hasil yang datang terlambat dari Worker yang sudah dinyatakan mati diabaikan agar tidak "
        "menggandakan hasil. Task yang gagal dikerjakan juga diulang sampai batas percobaan "
        "tertentu, dan setelah batas tersebut tercapai "
        "task dicatat sebagai gagal beserta alasannya. "
        "Pendekatan ini menjaga agar sistem tetap menyelesaikan pekerjaan selama masih ada Worker "
        "yang hidup, tanpa memerlukan penyimpanan status ke disk.",
    ),
    ("h2", "2.6 Algoritma Kompresi"),
    (
        "p",
        "Python menyediakan tiga modul kompresi lossless "
        "pada pustaka standar, yaitu `lzma`, `bz2`, "
        "dan `gzip`. Ketiganya menerima masukan berupa byte dan menghasilkan byte terkompresi yang "
        "dapat dikembalikan ke bentuk semula. Pilihan algoritma memengaruhi dua hal yang saling "
        "bertukar, yaitu ukuran hasil dan beban CPU. "
        "Perbandingan ketiganya dirangkum pada Tabel 2.2.",
    ),
    (
        "table",
        {
            "caption": "Tabel 2.2 Algoritma Kompresi yang Tersedia pada Pustaka Standar Python",
            "widths": [1200, 2300, 5200],
            "header": ["Modul", "Tingkat kompresi", "Keterangan pemakaian pada ZipHive"],
            "rows": [
                [
                    "`lzma`",
                    "Preset 1 sampai 9",
                    "Dipakai sebagai algoritma utama dengan preset 6 karena beban "
                    "CPU-nya besar, sehingga percepatan paralel terlihat jelas.",
                ],
                [
                    "`bz2`",
                    "Level 1 sampai 9",
                    "Tersedia sebagai pilihan algoritma melalui opsi "
                    "`--algo` dan dipakai pada pengujian integrasi.",
                ],
                [
                    "`gzip`",
                    "Level 1 sampai 9",
                    "Tersedia sebagai pilihan algoritma dan dipakai pada "
                    "pengujian end-to-end yang menuntut waktu singkat.",
                ],
                [
                    "`sim`",
                    "Tidak berlaku",
                    "Hanya untuk pengujian otomatis, tidak dipakai pada "
                    "eksperimen resmi dan hasilnya dipisahkan dari data laporan.",
                ],
            ],
        },
    ),
    (
        "p",
        "Pemotongan data menjadi chunk 4 MiB dilakukan sebelum kompresi. Pemotongan ini membuat "
        "setiap bagian dapat dikerjakan secara mandiri dan hasilnya dapat diverifikasi satu per "
        "satu, tetapi menurunkan rasio kompresi dibandingkan mengompresi berkas utuh karena setiap "
        "chunk kehilangan konteks dari chunk sebelumnya. Konsekuensi ini diterima agar pembagian "
        "pekerjaan menjadi sederhana dan setiap task memiliki ukuran yang seragam.",
    ),
    ("h2", "2.7 Metrik Evaluasi"),
    (
        "p",
        "Penilaian kinerja memakai metrik yang lazim pada evaluasi sistem paralel. Waktu "
        "penyelesaian pemrosesan berurutan biasanya dijadikan dasar pembanding, tetapi pada "
        "pelaksanaan yang dilaporkan tidak tersedia pembanding tersebut sehingga percepatan tidak "
        "dihitung. Metrik yang dipakai adalah waktu penyelesaian, throughput, rasio kompresi, "
        "waktu "
        "sibuk setiap Worker, imbalance factor, lama deteksi, dan lama pemulihan. Rumus yang "
        "disediakan implementasi tercantum pada Tabel 2.3.",
    ),
    (
        "table",
        {
            "caption": "Tabel 2.3 Rumus Metrik yang Disediakan Implementasi",
            "widths": [1800, 4200, 2700],
            "header": ["Metrik", "Rumus", "Implementasi"],
            "rows": [
                ["Speedup", "S(n) = T dasar / T(n)", "`calc.speedup`"],
                ["Efficiency", "E(n) = S(n) / n", "`calc.efficiency`"],
                ["Throughput", "(total byte / MiB) / waktu detik", "`calc.throughput_mbs`"],
                [
                    "Imbalance factor",
                    "max(waktu sibuk) / rata-rata waktu sibuk",
                    "`calc.imbalance_factor`",
                ],
                [
                    "Detection latency",
                    "waktu event worker_dead dikurangi waktu Worker dimatikan",
                    "`calc.detection_latency`",
                ],
                [
                    "Recovery time",
                    "waktu task ulangan terakhir selesai dikurangi waktu Worker dimatikan",
                    "`calc.recovery_time`",
                ],
            ],
        },
    ),
    (
        "p",
        "Rujukan buku atau paper untuk rumus speedup, efficiency, dan hukum Amdahl ditandai "
        "PERLU DIISI USER pada `ASSETS.md` karena belum "
        "dapat diverifikasi saat laporan ini disusun. "
        "Angka yang dilaporkan selalu disertai simpangan baku dari tiga ulangan agar pembaca dapat "
        "menilai apakah selisih antar konfigurasi berada di atas sebaran pengukuran.",
    ),
    # ----------------------------------------------------------------- BAB III
    ("h1", ("BAB III", "METODOLOGI")),
    ("h2", "3.1 Gambaran Umum Sistem"),
    (
        "p",
        "ZipHive terdiri atas satu Master dan sembilan Worker. Master memindai folder dataset, "
        "memecah setiap berkas menjadi chunk berukuran "
        "4 MiB, dan menyimpan seluruh task pada tabel "
        "task yang dilindungi satu lock. Setiap Worker "
        "menghubungi Master melalui satu koneksi TCP, "
        "mendaftarkan identitasnya, lalu mengambil task sesuai kapasitas proses yang dimilikinya. "
        "Hasil kompresi dikirim kembali ke Master untuk diperiksa dan ditulis ke folder keluaran.",
    ),
    (
        "p",
        "Master menjalankan beberapa komponen dengan "
        "tanggung jawab terpisah. Bagian server menerima "
        "koneksi dan menjalankan satu thread penanganan untuk setiap Worker. Bagian scheduler "
        "memilih task berikutnya. Bagian monitor memeriksa "
        "tanda hidup Worker dan mengembalikan task "
        "dari Worker yang mati. Bagian collector menulis hasil, menyusun manifest, dan mengakhiri "
        "run. Seluruh kejadian penting dicatat pada berkas "
        "log berformat JSONL dengan cap waktu dari "
        "jam Master.",
    ),
    (
        "p",
        "Worker menjalankan tiga thread, yaitu thread pembaca socket, thread pengirim, dan thread "
        "heartbeat, serta sejumlah proses kompresi. "
        "Fungsi kompresi diletakkan pada tingkat teratas "
        "modul agar aman dijalankan dengan metode `spawn`. Worker tidak saling berkomunikasi "
        "sehingga penambahan Worker tidak menambah jalur komunikasi antarnode. Rancangan topologi "
        "yang dipakai ditunjukkan pada Gambar 3.1.",
    ),
    (
        "placeholder",
        {
            "number": "3.1",
            "isi": (
                "diagram topologi bintang yang memuat satu laptop Master beserta alamat dan port "
                "5050, sembilan laptop Worker beserta hostname masing-masing, arah panah "
                "komunikasi hanya dari setiap Worker ke Master, serta keterangan bahwa seluruh "
                "node adalah perangkat fisik terpisah dalam satu jaringan lokal"
            ),
            "cara": (
                "buat diagram dengan draw.io atau Figma memakai daftar node pada Tabel 3.1, ekspor "
                "sebagai PNG dengan lebar penuh halaman, lalu simpan sebagai "
                "reports/img/topologi-10-node.png"
            ),
            "caption": "Gambar 3.1 Topologi Bintang Satu Master dan Sembilan Worker",
            "height_cm": 7,
        },
    ),
    ("h2", "3.2 Topologi dan Konfigurasi Sepuluh Node"),
    (
        "p",
        "Pelaksanaan dilakukan pada sepuluh laptop fisik yang terhubung dalam satu jaringan lokal "
        "melalui satu titik akses nirkabel. Satu laptop berperan sebagai Master dan sembilan "
        "laptop "
        "lain berperan sebagai Worker. Worker dijalankan sebagai proses biasa pada sistem operasi "
        "masing-masing, bukan sebagai container, sehingga tidak diperlukan server SSH maupun "
        "perangkat lunak virtualisasi pada laptop anggota. Setiap Worker menyambung keluar ke "
        "Master melalui TCP pada port 5050 dan hanya Master yang membuka port untuk menerima "
        "koneksi.",
    ),
    (
        "p",
        "Laptop yang dipakai berasal dari beberapa merek dan memakai campuran sistem operasi "
        "macOS, "
        "Windows, dan Linux. Setiap Worker menjalankan satu proses kompresi karena perangkat "
        "merupakan laptop pribadi yang juga dipakai pemiliknya. Identitas setiap node diambil dari "
        "kejadian pendaftaran pada log Master sehingga daftar pada Tabel 3.1 adalah daftar yang "
        "benar-benar terdaftar pada run, bukan daftar rencana.",
    ),
    (
        "table",
        {
            "caption": "Tabel 3.1 Sepuluh Node yang Terdaftar pada Run 24 November 2026",
            "widths": [500, 1400, 1600, 3400, 1800],
            "header": ["No", "Peran", "ID Worker", "Hostname", "Proses kompresi"],
            "rows": [
                ["1", "Master", "—", "Zhekas-MacBook-Air.local", "tidak mengompresi"],
                ["2", "Worker", "Ristin", "DESKTOP-L081B77", "1 proses"],
                ["3", "Worker", "shafa", "shafarabbani", "1 proses"],
                ["4", "Worker", "fawwaz", "LOQ-Fawwaz7", "1 proses"],
                ["5", "Worker", "jamal", "LAPTOP-QI0RAB86", "1 proses"],
                ["6", "Worker", "alifakhdan", "LAPTOP-7BGSL2QC", "1 proses"],
                ["7", "Worker", "kenanga", "DESKTOP-852M9C1", "1 proses"],
                ["8", "Worker", "rama", "LOQ_Rama", "1 proses"],
                ["9", "Worker", "sandria", "MacBook-Sandria.local", "1 proses"],
                ["10", "Worker", "ghea", "gheaaa", "1 proses"],
            ],
            "mono": [3],
        },
    ),
    (
        "p",
        "Alamat IP setiap laptop diberikan secara dinamis oleh titik akses sehingga dapat berubah "
        "ketika perangkat tersambung ulang. Alamat tersebut karena itu tidak dipakai pada "
        "konfigurasi mana pun; satu-satunya informasi yang perlu diketahui Worker adalah alamat "
        "Master yang dibacakan operator sebelum run dimulai. Master menunggu paling lama 120 detik "
        "sejak mulai mendengarkan, dan batas itu dipakai sebagai pengaman agar run tidak menunggu "
        "tanpa akhir apabila ada laptop yang terlambat menyala.",
    ),
    (
        "p",
        "Kesepuluh laptop berada pada satu jaringan lokal, sehingga seluruh lalu lintas data "
        "melewati "
        "titik akses yang sama. Kondisi ini menjadi bagian dari lingkungan pengukuran karena "
        "kapasitas titik akses dibagi oleh seluruh node dan oleh perangkat lain yang memakainya. "
        "Daftar Worker yang terdaftar pada Master ditunjukkan pada Gambar 3.2.",
    ),
    (
        "placeholder",
        {
            "number": "3.2",
            "isi": (
                "tangkapan layar terminal Master yang memperlihatkan sembilan baris kejadian "
                "worker_registered beserta ID Worker dan hostname masing-masing"
            ),
            "cara": (
                "pada run 10 laptop, buka terminal kedua di Master, jalankan "
                "tail -n 20 output/demo/events.jsonl setelah semua Worker mendaftar, ambil "
                "tangkapan layar penuh, dan simpan sebagai reports/img/worker-terdaftar.png"
            ),
            "caption": "Gambar 3.2 Sembilan Worker yang Terdaftar pada Master",
        },
    ),
    ("h2", "3.3 Mekanisme Kerja Sistem"),
    ("h3", "3.3.1 Pemecahan Tugas dan Model Status"),
    (
        "p",
        "Pemecahan tugas dilakukan dengan memindai folder dataset secara terurut, lalu memotong "
        "setiap berkas per 4 MiB. Berkas kosong dilewati, sedangkan potongan terakhir boleh lebih "
        "kecil daripada ukuran chunk. Setiap task menyimpan "
        "nomor, nama berkas, indeks, posisi awal, "
        "panjang, status, jumlah percobaan, Worker "
        "pemegang, dan cap waktu. Dataset yang dipakai pada run ini berukuran 256 MiB berisi empat "
        "berkas 64 MiB dan satu berkas metadata kecil, sehingga menghasilkan 65 task.",
    ),
    (
        "p",
        "Status task mengikuti empat keadaan, yaitu menunggu, terkirim, selesai, dan gagal. Task "
        "berpindah ke keadaan terkirim ketika dikirim ke Worker, dan penghitung percobaan ditambah "
        "pada saat pengiriman agar satu task tidak pernah dicoba melebihi batas percobaan. Task "
        "dinyatakan selesai hanya jika hasil datang dari "
        "Worker yang sedang memegangnya. Hasil dari "
        "Worker lain atau hasil kedua untuk task yang sama diabaikan dan dicatat sebagai kejadian "
        "terlambat atau ganda.",
    ),
    (
        "p",
        "Master membaca isi chunk pada saat pengiriman, bukan pada saat pemecahan, sehingga memori "
        "yang dipakai sebanding dengan jumlah task yang sedang berjalan. Setiap chunk dikirim "
        "bersama nilai SHA-256 sebagai pemeriksa keutuhan "
        "data. Worker menghitung ulang SHA-256 atas "
        "data yang diterima dan mengirimkan nilainya bersama hasil kompresi, sehingga Master dapat "
        "memastikan data yang dikompresi sama dengan data yang dikirim.",
    ),
    ("h3", "3.3.2 Protokol Komunikasi"),
    (
        "p",
        "Komunikasi memakai TCP dengan satu koneksi dua arah untuk setiap Worker. Setiap pesan "
        "dibungkus dalam frame berisi panjang header, panjang payload, header berformat JSON, dan "
        "payload biner. Panjang header dibatasi 64 KiB "
        "dan panjang payload dibatasi 64 MiB, sehingga "
        "penerima dapat menolak frame yang tidak wajar "
        "sebelum membaca isinya. Header selalu memuat "
        "jenis pesan dan versi protokol, dan versi yang berbeda ditolak saat pendaftaran.",
    ),
    (
        "p",
        "Jenis pesan yang dipakai tercantum pada Tabel 3.2. Pesan pertama dari Worker wajib berupa "
        "pendaftaran, dan pesan lain yang datang lebih "
        "dahulu dijawab dengan kesalahan lalu koneksi "
        "ditutup. Setiap pesan yang diterima Master memperbarui tanda terakhir hidup Worker, "
        "sehingga Worker yang sibuk mengerjakan task tetap dianggap hidup asalkan heartbeat tetap "
        "terkirim.",
    ),
    (
        "table",
        {
            "caption": "Tabel 3.2 Jenis Pesan pada Protokol Master-Worker Versi 3",
            "widths": [900, 1900, 3200, 2700],
            "header": ["Arah", "Jenis", "Isi header", "Payload"],
            "rows": [
                [
                    "W ke M",
                    "`REGISTER`",
                    "worker_id, hostname, cores, procs, version, "
                    "cpu_logical, cpu_model, ram_total_mb, os, python",
                    "tidak ada",
                ],
                [
                    "M ke W",
                    "`REGISTER_ACK`",
                    "accepted, reason, heartbeat_interval, algo, level",
                    "tidak ada",
                ],
                ["W ke M", "`REQUEST`", "credits", "tidak ada"],
                [
                    "M ke W",
                    "`TASK`",
                    "task_id, file, index, algo, level, orig_size, sha256",
                    "data chunk asli",
                ],
                [
                    "W ke M",
                    "`RESULT`",
                    "task_id, ok, orig_size, comp_size, sha256_in, compute_sec",
                    "data terkompresi",
                ],
                [
                    "W ke M",
                    "`HEARTBEAT`",
                    "ts, cpu_percent, mem_percent, inflight, rss_mb",
                    "tidak ada",
                ],
                ["M ke W", "`HEARTBEAT_ACK`", "ts", "tidak ada"],
                ["M ke W", "`KILL`", "worker_id, reason", "tidak ada"],
                ["M ke W", "`SHUTDOWN`", "reason", "tidak ada"],
                ["W ke M", "`BYE`", "worker_id", "tidak ada"],
                ["M ke W", "`ERROR`", "code, message", "tidak ada"],
            ],
        },
    ),
    (
        "p",
        "Batas waktu dipakai pada seluruh operasi socket. "
        "Koneksi Worker diulang beberapa kali dengan jeda yang meningkat, pembacaan socket "
        "dibatasi 30 detik, interval heartbeat 2 detik, "
        "dan batas tidak ada kabar 60 detik. Batas waktu tersebut membuat koneksi yang terputus "
        "terdeteksi tanpa menggantungkan proses. Urutan pertukaran pesan pada satu run normal "
        "ditunjukkan pada Gambar 3.3.",
    ),
    (
        "placeholder",
        {
            "number": "3.3",
            "isi": (
                "diagram urutan pesan dari REGISTER, REGISTER_ACK, REQUEST, TASK, RESULT, "
                "HEARTBEAT, hingga SHUTDOWN dan BYE antara "
                "Master dan Worker, termasuk penanda saat "
                "Master memulai penghitungan waktu"
            ),
            "cara": (
                "ekspor diagram urutan pada FLOW.md bagian 1 memakai Mermaid Live Editor atau "
                "draw.io, simpan sebagai PNG lebar penuh halaman di reports/img/urutan-pesan.png"
            ),
            "caption": "Gambar 3.3 Urutan Pertukaran Pesan pada Satu Run Normal",
            "height_cm": 7,
        },
    ),
    ("h3", "3.3.3 Penjadwalan Tugas"),
    (
        "p",
        "Penjadwalan dinamis menjadi cara utama pada sistem ini. Setelah pendaftaran diterima, "
        "Worker mengirim permintaan sejumlah credit sesuai jumlah proses yang dimilikinya. Master "
        "menyimpan saldo credit setiap Worker dan mengirim "
        "satu task untuk setiap credit yang masih "
        "tersedia. Setiap kali satu task selesai, Worker mengirim permintaan satu credit baru, "
        "sehingga Worker yang menyelesaikan task lebih cepat akan memperoleh task berikutnya lebih "
        "awal.",
    ),
    (
        "p",
        "Penjadwalan statis disediakan sebagai pembanding. Pada cara ini seluruh task dibagi rata "
        "secara round-robin saat pekerjaan dimulai, dan "
        "tidak ada penyesuaian setelahnya. Kedua cara "
        "memakai aturan pengurutan yang sama, yaitu task berukuran terbesar dikirim lebih dahulu, "
        "agar task besar tidak tertinggal di akhir dan memperpanjang waktu penyelesaian.",
    ),
    (
        "p",
        "Untuk menguji keadilan pembagian, satu Worker dapat diberi perlambatan tetap pada setiap "
        "task. Fitur ini tersedia pada Worker melalui argumen `--throttle`, tetapi tidak dipakai "
        "pada run ini. Beban setiap Worker tetap dapat dibandingkan melalui waktu sibuk dan "
        "imbalance factor, yaitu rasio waktu sibuk terbesar terhadap rata-rata waktu sibuk seluruh "
        "Worker.",
    ),
    ("h3", "3.3.4 Deteksi Kegagalan dan Pemulihan"),
    (
        "p",
        "Kegagalan Worker terdeteksi melalui dua jalur. Koneksi socket yang tertutup langsung "
        "terbaca sebagai akhir aliran data, sehingga Worker dapat ditandai mati segera setelah "
        "prosesnya berhenti. Jalur kedua adalah pemeriksaan berkala oleh thread monitor, yang "
        "menandai Worker mati apabila tidak ada pesan "
        "apa pun melebihi batas waktu yang ditetapkan.",
    ),
    (
        "p",
        "Setelah Worker ditandai mati, seluruh task yang tercatat padanya dikembalikan ke antrean "
        "dengan penghitung percobaan ditambah satu, lalu diambil Worker lain yang masih hidup. "
        "Kejadian ini dicatat pada log sebagai tiga peristiwa berurutan, yaitu penandaan Worker "
        "mati, pengembalian task, dan penyelesaian task "
        "oleh Worker baru. Batas percobaan ditetapkan "
        "lima kali, dan task yang melewati batas tersebut dicatat gagal beserta alasannya.",
    ),
    (
        "p",
        "Lama deteksi dihitung dari waktu Worker dimatikan sampai waktu Master menandainya mati, "
        "sedangkan lama pemulihan dihitung dari waktu "
        "Worker dimatikan sampai task ulangan terakhir "
        "selesai dikerjakan Worker lain. Kedua nilai diambil dari log kejadian pada setiap run, "
        "bukan dari perkiraan.",
    ),
    ("h2", "3.4 Rancangan Pengukuran"),
    (
        "p",
        "Pelaksanaan ini memakai satu run pada konfigurasi penuh, yaitu satu Master dan sembilan "
        "Worker pada sepuluh laptop fisik. Rangkaian perbandingan berurutan, paralel satu mesin, "
        "penjadwalan statis, dan skalabilitas jumlah Worker tidak dijalankan pada perangkat fisik "
        "karena waktu pengambilan data terbatas dan jaringan nirkabel bersama tidak stabil untuk "
        "pengukuran berulang. Fokus pengukuran karena itu adalah kinerja satu run lengkap beserta "
        "kejadian yang menyertainya, bukan perbandingan antar konfigurasi.",
    ),
    (
        "p",
        "Parameter run dibuat tetap agar hasil dapat dibandingkan dengan run lain yang memakai "
        "dataset dan algoritma yang sama. Nilai yang dipakai tercantum pada Tabel 3.3.",
    ),
    (
        "table",
        {
            "caption": "Tabel 3.3 Parameter Run 24 November 2026",
            "widths": [2700, 6000],
            "header": ["Parameter", "Nilai"],
            "rows": [
                ["Tanggal pelaksanaan", "24 November 2026, mulai 08.26 UTC"],
                ["Node", "1 Master dan 9 Worker pada laptop terpisah"],
                [
                    "Dataset",
                    "data/demo, 256 MiB, empat berkas 64 MiB dan satu berkas 797 byte, "
                    "seed 20261122",
                ],
                ["Algoritma dan level", "lzma preset 6"],
                ["Ukuran chunk", "4 MiB"],
                ["Jumlah task", "65, terdiri atas 64 chunk penuh dan 1 chunk kecil"],
                ["Pengulangan berkas", "1"],
                ["Penjadwalan", "dinamis dengan satu credit per proses"],
                ["Proses kompresi per Worker", "1"],
                ["Heartbeat", "interval 2 detik, batas tidak ada kabar 20 detik"],
                ["Batas percobaan task", "5"],
                ["Batas tunggu pendaftaran Worker", "120 detik"],
                [
                    "Injeksi kegagalan",
                    "satu Worker dihentikan Master setelah 50 persen task selesai",
                ],
                ["Ulangan", "1 run, tanpa run pemanasan"],
            ],
        },
    ),
    (
        "p",
        "Beban kerja pada run ini relatif ringan. Dataset 256 MiB terbagi menjadi 65 task sehingga "
        "setiap Worker hanya menerima beberapa task. Ukuran tersebut dipilih agar run dapat "
        "diselesaikan dalam waktu yang tersedia, mengingat seluruh node berbagi satu titik akses "
        "nirkabel. Konsekuensinya, angka yang dilaporkan menggambarkan perilaku sistem pada beban "
        "ringan dan belum tentu berlaku pada beban yang jauh lebih besar.",
    ),
    (
        "p",
        "Pembanding berupa pemrosesan berurutan pada perangkat yang sama tidak dijalankan. Karena "
        "itu percepatan dan efisiensi tidak dapat dihitung, dan pembahasan pada Bab IV memakai "
        "pemanfaatan kapasitas, yaitu perbandingan antara waktu kerja seluruh Worker dan waktu "
        "yang tersedia selama run. Cara ini tidak menghasilkan angka percepatan, tetapi "
        "menunjukkan "
        "dengan jelas apakah penambahan node benar-benar dipakai.",
    ),
    ("h2", "3.5 Prosedur Pengukuran dan Validasi"),
    (
        "p",
        "Sembilan Worker dinyalakan lebih dahulu melalui launcher pada masing-masing laptop, lalu "
        "Master dijalankan dengan perintah berikut.",
    ),
    (
        "code",
        [
            "# di laptop Master",
            ".venv/bin/python scripts/start_master.py --workers 9 --input data/demo \\",
            "  --out output/demo --inject-kills 1 --inject-kill-fraction 0.5",
            "",
            "# di setiap laptop Worker, sebelum Master dinyalakan",
            ".venv/bin/python scripts/start_worker.py --master <IP-Master>:5050 --id <nama> "
            "--procs "
            "1",
        ],
    ),
    (
        "p",
        "Waktu mulai dicatat saat task pertama dikirim, yaitu ketika Master berhenti menunggu "
        "pendaftaran Worker, dan waktu selesai dicatat saat hasil terakhir ditulis. Selisih kedua "
        "cap waktu itu menjadi waktu penyelesaian yang dilaporkan. Setiap kejadian penting, yaitu "
        "pendaftaran Worker, penugasan, penyelesaian task, kematian Worker, penyambungan ulang, "
        "dan "
        "pengembalian task, dicatat pada berkas JSONL memakai jam Master. Penggunaan CPU dan "
        "memori "
        "dicatat setiap detik melalui psutil.",
    ),
    (
        "p",
        "Metrik yang dipakai beserta cara memperolehnya tercantum pada Tabel 3.4. Seluruh nilai "
        "dihitung dari berkas hasil run, bukan dari perkiraan.",
    ),
    (
        "table",
        {
            "caption": "Tabel 3.4 Metrik dan Sumber Datanya",
            "widths": [2300, 4000, 2400],
            "header": ["Metrik", "Cara memperoleh", "Sumber"],
            "rows": [
                [
                    "Waktu penyelesaian",
                    "Cap waktu run_finished dikurangi run_started",
                    "events.jsonl",
                ],
                ["Throughput", "Total ukuran data asli dibagi waktu penyelesaian", "metrics.json"],
                ["Rasio kompresi", "Total ukuran asli dibagi total ukuran hasil", "metrics.json"],
                [
                    "Waktu sibuk Worker",
                    "Jumlah lama kompresi task yang diselesaikan Worker",
                    "events.jsonl",
                ],
                [
                    "Imbalance factor",
                    "Waktu sibuk terbesar dibagi rata-rata waktu sibuk",
                    "metrics.json",
                ],
                ["Latensi task", "Cap waktu task_done dikurangi task_assigned", "events.jsonl"],
                [
                    "Lama deteksi",
                    "Cap waktu worker_dead dikurangi worker_exit_injected",
                    "events.jsonl",
                ],
                [
                    "Lama pemulihan",
                    "Cap waktu task_done task yang dipindahkan dikurangi worker_exit_injected",
                    "events.jsonl",
                ],
                ["Penggunaan CPU dan memori", "Sampling psutil setiap detik", "system.csv"],
            ],
        },
    ),
    (
        "p",
        "Validasi hasil dilakukan dengan memeriksa kelengkapan manifest. Manifest harus memuat 65 "
        "entri, satu untuk setiap task, dan tidak boleh memuat entri gagal. Setiap entri menyimpan "
        "SHA-256 data asli beserta ukuran hasil kompresi, sehingga kecocokan masukan dapat "
        "diperiksa kembali. Pada folder hasil run ini payload chunk tidak disimpan, karena "
        "penghapusan payload dilakukan setelah run untuk menghemat ruang penyimpanan. Akibatnya "
        "dekompresi ulang tidak dapat dijalankan pada salinan yang tersedia, dan laporan ini tidak "
        "mengklaim hasil verifikasi ulang. Yang dapat dipastikan dari berkas yang tersimpan adalah "
        "jumlah task yang selesai, tidak adanya task gagal, dan tercatatnya SHA-256 setiap "
        "masukan.",
    ),
    ("h1", ("BAB IV", "HASIL DAN PEMBAHASAN")),
    ("h2", "4.1 Implementasi Sistem"),
    (
        "p",
        "Sistem diimplementasikan dengan Python 3.11 atau lebih baru dan hanya memakai pustaka "
        "standar ditambah psutil untuk pengukuran sumber "
        "daya. Kode dibagi menjadi modul inti, modul "
        "sisi Master, modul sisi Worker, modul metrik, "
        "harness benchmark, dan alat bantu. Pembagian "
        "modul beserta tanggung jawabnya tercantum pada Tabel 4.1.",
    ),
    (
        "table",
        {
            "caption": "Tabel 4.1 Modul Utama dan Tanggung Jawabnya",
            "widths": [2500, 6200],
            "header": ["Modul", "Tanggung jawab"],
            "rows": [
                [
                    "`protocol`",
                    "Membentuk dan membaca frame pesan, memvalidasi versi dan batas ukuran.",
                ],
                ["`net`", "Operasi socket dengan batas waktu, pengiriman dan penerimaan utuh."],
                ["`chunker`", "Memecah berkas menjadi chunk dan menyusun daftar task."],
                [
                    "`compressor`",
                    "Mengompresi dan mendekompresi data memakai lzma, bz2, atau gzip.",
                ],
                ["`manifest`", "Menulis manifes hasil beserta ukuran dan SHA-256 setiap chunk."],
                [
                    "`master.server`",
                    "Menerima koneksi, menjalankan thread per Worker, dan mengatur barrier.",
                ],
                [
                    "`master.scheduler`",
                    "Memilih task berikutnya untuk penjadwalan statis atau dinamis.",
                ],
                [
                    "`master.monitor`",
                    "Memeriksa heartbeat, menandai Worker mati, dan mengembalikan task.",
                ],
                ["`master.collector`", "Menulis hasil, menyusun manifest, dan mengakhiri run."],
                [
                    "`worker.client`",
                    "Mendaftar ke Master, menerima task, mengirim hasil, dan mengatur credit.",
                ],
                [
                    "`worker.executor`",
                    "Menjalankan Pool proses dan fungsi kompresi yang aman untuk spawn.",
                ],
                [
                    "`worker.heartbeat`",
                    "Mengirim heartbeat berisi CPU, memori, dan jumlah task berjalan.",
                ],
                [
                    "`metrics.calc`",
                    "Menghitung speedup, efficiency, throughput, dan imbalance factor.",
                ],
                ["`bench.runner`", "Menjalankan eksperimen berulang dan menulis ringkasan hasil."],
            ],
        },
    ),
    (
        "p",
        "Menjalankan sistem memerlukan dua perintah terpisah, yaitu satu perintah untuk Master dan "
        "satu perintah untuk setiap Worker. Perintah yang dipakai pada pelaksanaan ini adalah "
        "sebagai berikut:",
    ),
    (
        "code",
        [
            "# 1. Master di laptop utama, menunggu sembilan Worker",
            "PYTHONPATH=src python -m pcomp.master --input data/demo --out output/demo \\",
            "  --expect-workers 9 --scheduler dynamic --host 0.0.0.0 --port 5050",
            "",
            "# 2. Satu Worker di setiap laptop lain, dijalankan sebelum Master",
            "PYTHONPATH=src python -m pcomp.worker --master <IP-Master>:5050 \\",
            "  --id <nama> --procs 1",
            "",
            "# 3. Verifikasi manifest setelah run selesai",
            "python -m pcomp.tools.verify --manifest output/demo/manifest.json",
        ],
    ),
    (
        "p",
        "Master mencetak ringkasan jumlah task dan status akhir setelah seluruh task selesai, "
        "sedangkan setiap Worker mencetak identitasnya saat pendaftaran diterima. Tampilan Master "
        "yang sedang memproses task ditunjukkan pada Gambar 4.1, dan tampilan salah satu Worker "
        "ditunjukkan pada Gambar 4.2.",
    ),
    (
        "placeholder",
        {
            "number": "4.1",
            "isi": (
                "terminal Master yang memperlihatkan banner kelompok, kejadian worker_registered, "
                "progres task, dan ringkasan akhir run"
            ),
            "cara": (
                "pada run 10 laptop, ambil tangkapan layar terminal Master saat run berjalan dan "
                "saat run selesai, simpan sebagai reports/img/master-terminal.png"
            ),
            "caption": "Gambar 4.1 Keluaran Master Selama Satu Run Terdistribusi",
        },
    ),
    (
        "placeholder",
        {
            "number": "4.2",
            "isi": (
                "terminal salah satu Worker yang memperlihatkan identitas Worker, pengambilan "
                "task, "
                "dan pengiriman hasil ke Master"
            ),
            "cara": (
                "ambil tangkapan layar jendela Worker pada salah satu laptop setelah run selesai, "
                "simpan sebagai reports/img/worker-terminal.png"
            ),
            "caption": "Gambar 4.2 Keluaran Salah Satu Worker Selama Satu Run Terdistribusi",
        },
    ),
    ("h2", "4.2 Ringkasan Pelaksanaan"),
    (
        "p",
        "Run dilaksanakan pada 24 November 2026 mulai pukul 08.26 UTC dengan konfigurasi satu "
        "Master dan sembilan Worker pada sepuluh laptop. Sembilan Worker terdaftar pada Master, "
        "tetapi Master hanya menunggu 120 detik sejak mulai mendengarkan. Pada batas itu tujuh "
        "Worker sudah siap sehingga run dimulai dengan tujuh Worker. Dua Worker menyusul di tengah "
        "run, yaitu sandria pada detik ke-174,8 dan ghea pada detik ke-187,8 dihitung dari "
        "pendaftaran Worker pertama.",
    ),
    (
        "p",
        "Dataset 256 MiB terbagi menjadi 65 task. Seluruh task selesai dikerjakan, tidak ada task "
        "yang gagal, dan hasil kompresi berukuran 102.002.896 byte atau 97,28 MiB. Waktu "
        "penyelesaian yang tercatat 156,48 detik dengan throughput 1,64 MB/s dan rasio kompresi "
        "2,63. Ringkasan hasil tercantum pada Tabel 4.2.",
    ),
    (
        "table",
        {
            "caption": "Tabel 4.2 Ringkasan Run 24 November 2026",
            "widths": [4200, 4500],
            "header": ["Metrik", "Nilai"],
            "rows": [
                ["Waktu penyelesaian", "156,48 detik"],
                ["Throughput", "1,64 MB/s"],
                ["Rasio kompresi", "2,63"],
                ["Ukuran data asli", "268.436.253 byte (256,00 MiB)"],
                ["Ukuran hasil kompresi", "102.002.896 byte (97,28 MiB)"],
                ["Jumlah task", "65"],
                ["Task selesai", "65"],
                ["Task gagal", "0"],
                ["Percobaan task", "25 percobaan ulang"],
                ["Imbalance factor", "2,11"],
                ["Worker yang mengerjakan task", "8 dari 9"],
                ["Waktu sesi dari Worker pertama mendaftar", "276,5 detik"],
            ],
        },
    ),
    (
        "p",
        "Penyelesaian task tersebar hampir merata sepanjang run, yaitu sekitar tiga sampai empat "
        "task setiap sepuluh detik, tanpa lonjakan besar di awal. Task pertama selesai pada detik "
        "ke-122,7 dan task terakhir pada detik ke-276,4, sehingga rentang penyelesaian task "
        "mencakup 153,74 detik dari waktu penyelesaian 156,48 detik. Sisanya dipakai untuk menulis "
        "hasil terakhir dan menutup run.",
    ),
    ("h2", "4.3 Kejadian Selama Run"),
    (
        "p",
        "Log kejadian memperlihatkan bahwa run berlangsung pada jaringan yang tidak stabil. "
        "Tercatat 24 kejadian Worker mati dan 20 kejadian Worker kembali, serta 27 kejadian "
        "pemutusan koneksi yang sebagian terjadi ketika run ditutup. Kematian pertama terjadi pada "
        "detik ke-144,4, hanya 24,4 detik setelah run "
        "dimulai. Seluruh sembilan Worker mengalami kematian paling sedikit satu kali, dan dua "
        "Worker mengalaminya lima kali. Rekapitulasi kejadian tercantum pada Tabel 4.3.",
    ),
    (
        "table",
        {
            "caption": "Tabel 4.3 Rekapitulasi Kejadian pada Run 24 November 2026",
            "widths": [3000, 1200, 4500],
            "header": ["Kejadian", "Jumlah", "Keterangan"],
            "rows": [
                ["`worker_registered`", "9", "Seluruh Worker berhasil mendaftar"],
                ["`run_started`", "1", "Run dimulai dengan 7 dari 9 Worker"],
                ["`task_assigned`", "70", "Penugasan task ke Worker"],
                ["`task_done`", "65", "Seluruh task selesai"],
                ["`task_requeued`", "8", "Task dikembalikan ke antrean setelah Worker mati"],
                ["`worker_dead`", "24", "Worker ditandai mati oleh Master"],
                ["`worker_rejoined`", "20", "Worker tersambung kembali"],
                ["`worker_disconnected`", "27", "Koneksi Worker berakhir"],
                ["`late_or_duplicate`", "2", "Hasil ganda diabaikan"],
                ["`worker_exit_injected`", "1", "Worker dihentikan Master pada 50 persen progres"],
                ["`run_finished`", "1", "Run berakhir dengan 65 task selesai"],
            ],
        },
    ),
    (
        "p",
        "Penyebab kematian Worker terbagi menjadi tiga, yaitu 17 kejadian karena pengiriman task "
        "gagal, 5 karena heartbeat tidak diterima dalam batas waktu, dan 2 karena koneksi putus. "
        "Pola ini sesuai dengan perilaku Master yang mengirim chunk 4 MiB secara blocking pada "
        "thread yang sama dengan pembacaan pesan. Selama pengiriman berlangsung Master tidak "
        "sempat membaca heartbeat, sehingga pada jaringan nirkabel yang lambat Worker yang "
        "sebenarnya sehat dapat ditandai mati. Batas tidak ada kabar sudah dilonggarkan menjadi 20 "
        "detik dan batas percobaan task dinaikkan menjadi lima untuk mengurangi dampaknya, tetapi "
        "gangguan jaringan tetap muncul.",
    ),
    (
        "p",
        "Delapan task dikembalikan ke antrean ketika Worker pemegangnya mati. Dua hasil diabaikan "
        "dan dicatat sebagai hasil terlambat atau ganda, yaitu task 25 yang dikirim shafa dan task "
        "39 yang dikirim alifakhdan. Kedua task tersebut kemudian diselesaikan Worker lain, yaitu "
        "sandria dan fawwaz, sehingga aturan bahwa hanya hasil dari pemegang task yang diterima "
        "mencegah hasil ganda masuk ke manifest.",
    ),
    (
        "p",
        "Satu kegagalan disuntikkan dengan sengaja. Master menghentikan Worker Ristin pada detik "
        "ke-222,3, ketika sekitar separuh task sudah selesai. Task yang sedang dipegang Worker "
        "tersebut, yaitu task 31, dipindahkan ke shafa pada detik ke-229,4 dan selesai pada detik "
        "ke-235,2. Rangkaian kejadian ini menunjukkan bahwa kegagalan satu Worker tidak "
        "menghentikan run, dan task yang hilang tetap diselesaikan.",
    ),
    ("h2", "4.4 Sebaran Beban Antar Worker"),
    (
        "p",
        "Jumlah task yang diselesaikan setiap Worker tidak sama. shafa menyelesaikan 17 task atau "
        "26,2 persen dari seluruh task, sedangkan ghea tidak menyelesaikan satu task pun. Waktu "
        "sibuk terbesar tercatat pada rama, yaitu 10,17 detik untuk 9 task, sedangkan rata-rata "
        "waktu sibuk seluruh Worker 4,82 detik. Perbandingan keduanya menghasilkan imbalance "
        "factor "
        "2,11. Rincian beban setiap Worker tercantum pada Tabel 4.4.",
    ),
    (
        "table",
        {
            "caption": "Tabel 4.4 Beban Setiap Worker pada Run 24 November 2026",
            "widths": [1400, 2100, 1300, 1300, 1500, 1700],
            "header": [
                "Worker",
                "Hostname",
                "Task selesai",
                "Bagian task",
                "Waktu sibuk (detik)",
                "Rata-rata per task (detik)",
            ],
            "rows": [
                ["shafa", "shafarabbani", "17", "26,2 persen", "9,68", "0,57"],
                ["fawwaz", "LOQ-Fawwaz7", "10", "15,4 persen", "7,01", "0,70"],
                ["rama", "LOQ_Rama", "9", "13,8 persen", "10,17", "1,13"],
                ["jamal", "LAPTOP-QI0RAB86", "9", "13,8 persen", "6,28", "0,70"],
                ["alifakhdan", "LAPTOP-7BGSL2QC", "8", "12,3 persen", "4,69", "0,59"],
                ["Ristin", "DESKTOP-L081B77", "5", "7,7 persen", "4,39", "0,88"],
                ["sandria", "MacBook-Sandria.local", "5", "7,7 persen", "0,83", "0,17"],
                ["kenanga", "DESKTOP-852M9C1", "2", "3,1 persen", "0,28", "0,14"],
                ["ghea", "gheaaa", "0", "0 persen", "0,00", "—"],
            ],
            "mono": [1],
        },
    ),
    (
        "p",
        "Ketidakmerataan tersebut bukan akibat penjadwalan yang memihak. Penjadwalan dinamis "
        "memberikan task kepada Worker yang siap, sehingga Worker yang terdaftar sejak awal dan "
        "koneksinya stabil menerima lebih banyak task. shafa menerima 17 task karena terdaftar "
        "sejak awal, waktu kompresinya rendah, yaitu 0,57 detik per task, dan koneksinya hanya "
        "terputus dua kali. kenanga terdaftar sejak awal tetapi kehilangan koneksi lima kali "
        "sehingga hanya mengerjakan dua task. ghea baru terdaftar pada detik ke-187,8, lalu "
        "satu-satunya task yang diberikan kepadanya ditarik kembali pada detik ke-209,3 karena "
        "heartbeat-nya tidak terdeteksi.",
    ),
    (
        "p",
        "Rata-rata waktu kompresi per task juga berbeda antar perangkat, yaitu antara 0,14 dan "
        "1,13 "
        "detik, karena laptop yang dipakai berbeda kemampuan dan pada saat yang sama masih dipakai "
        "pemiliknya. kenanga mencatat rata-rata terendah, yaitu 0,14 detik per task, sedangkan "
        "sandria mencatat 0,17 detik sehingga lima task yang dikerjakannya hanya memerlukan 0,83 "
        "detik. Sebaran jumlah task dan waktu sibuk setiap Worker ditunjukkan pada Gambar 4.3.",
    ),
    (
        "image",
        {
            "path": "reports/img/demo-beban-worker.png",
            "number": "4.3",
            "isi": "grafik batang jumlah task dan waktu sibuk setiap Worker",
            "cara": "dibangun dari output/demo/metrics.json",
            "caption": "Gambar 4.3 Sebaran Beban Sembilan Worker",
        },
    ),
    ("h2", "4.5 Analisis Pemanfaatan Kapasitas"),
    (
        "p",
        "Jumlah waktu kompresi seluruh task, yaitu jumlah lama kompresi yang dilaporkan setiap "
        "Worker, hanya 43,30 detik. Sembilan Worker yang tersedia selama 156,48 detik menyediakan "
        "1.408,3 worker-detik kapasitas, sehingga kapasitas yang benar-benar dipakai sekitar 3,1 "
        "persen. Bila dihitung hanya terhadap tujuh Worker yang aktif sejak run dimulai, "
        "pemanfaatannya sekitar 4,0 persen. Dengan kata lain, sebagian besar waktu run bukan "
        "dipakai untuk mengompresi data.",
    ),
    (
        "p",
        "Penyebab utamanya terlihat pada waktu tunggu setiap task. Median waktu dari penugasan "
        "sampai hasil diterima 1,25 detik, sedangkan median lama kompresinya hanya 0,18 detik. "
        "Rata-rata waktu tersebut 4,02 detik dengan nilai terbesar 18,91 detik. Karena setiap "
        "Worker hanya memegang satu task pada satu waktu, satu putaran penugasan sampai hasil "
        "memerlukan waktu jauh lebih lama daripada pekerjaan kompresinya sendiri. Dengan 65 task "
        "yang dibagi ke tujuh Worker aktif, setiap Worker hanya menerima sekitar sembilan task; "
        "bila setiap putaran memerlukan waktu rata-rata 4,02 detik, waktu penyelesaian "
        "diperkirakan "
        "sekitar 37 detik. Kenyataannya 156,48 detik, sehingga sekitar 119 detik terpakai untuk "
        "menunggu koneksi pulih dan task yang harus dikerjakan ulang.",
    ),
    (
        "p",
        "Churn jaringan menjadi penyebab terbesar waktu tunggu tersebut. Dua puluh empat kematian "
        "Worker memaksa Worker menyambung ulang, dan setiap penyambungan ulang memakai jeda yang "
        "meningkat. Delapan task yang terputus di tengah jalan harus diulang dari awal walaupun "
        "sebagian pekerjaannya mungkin sudah selesai. Selain itu, Master mengirim chunk 4 MiB "
        "secara blocking, sehingga pengiriman ke satu Worker menahan pembacaan pesan dari Worker "
        "lain pada thread yang sama. Pada jaringan nirkabel yang dipakai bersama, pola ini "
        "memperpanjang waktu tunggu seluruh Worker.",
    ),
    (
        "p",
        "Beban kerja yang kecil juga membatasi manfaat penambahan node. Dengan 65 task dan "
        "sembilan "
        "Worker, paling banyak hanya sekitar tujuh task per Worker, sehingga waktu yang tersedia "
        "untuk bekerja paralel memang pendek. Namun kekurangan ini bukan penyebab utama, karena "
        "waktu kompresi total hanya 43,30 detik: satu laptop saja mampu menyelesaikan seluruh "
        "kompresi dalam waktu itu bila tidak ada gangguan. Angka 156,48 detik menunjukkan bahwa "
        "yang menjadi batas bukan kecepatan kompresi, melainkan penyaluran task dan koneksi.",
    ),
    (
        "p",
        "Master tidak terlihat menjadi batas pada run ini. Penggunaan CPU Master rata-rata 2,15 "
        "persen dengan nilai terbesar 5,7 persen, dan pemakaian memorinya tidak melebihi 82,3 MiB. "
        "Nilai ini menunjukkan bahwa penghitungan hash dan penulisan hasil belum membebani CPU "
        "Master pada laju 1,64 MB/s. Yang tidak terukur secara langsung adalah bandwidth dan "
        "latensi jaringan, karena keduanya tidak diukur per node. Kesimpulan mengenai peran "
        "jaringan karena itu bersifat tidak langsung, yaitu berdasarkan waktu tunggu, jumlah "
        "kematian Worker, dan pemanfaatan kapasitas yang rendah.",
    ),
    (
        "p",
        "Garis waktu progres dan kejadian selama run ditunjukkan pada Gambar 4.4, sedangkan "
        "perbandingan lama kompresi dan waktu tunggu setiap task ditunjukkan pada Gambar 4.5.",
    ),
    (
        "image",
        {
            "path": "reports/img/demo-garis-waktu.png",
            "number": "4.4",
            "isi": "grafik progres task dan kejadian kematian, penyambungan ulang, serta "
            "pengembalian task",
            "cara": "dibangun dari output/demo/events.jsonl",
            "caption": "Gambar 4.4 Progres Task dan Kejadian Selama Run",
        },
    ),
    (
        "image",
        {
            "path": "reports/img/demo-latensi-task.png",
            "number": "4.5",
            "isi": "grafik batang lama kompresi dan waktu tunggu setiap task",
            "cara": "dibangun dari output/demo/events.jsonl",
            "caption": "Gambar 4.5 Lama Kompresi dan Waktu Tunggu Setiap Task",
        },
    ),
    (
        "placeholder",
        {
            "number": "4.6",
            "isi": (
                "tangkapan layar terminal Master yang memperlihatkan kejadian "
                "worker_exit_injected, "
                "worker_dead, dan task yang dipindahkan setelah Worker dihentikan"
            ),
            "cara": (
                "pada run 10 laptop, jalankan tail -f output/demo/events.jsonl di terminal kedua, "
                "tunggu Master menghentikan satu Worker, ambil tangkapan layar, simpan sebagai "
                "reports/img/demo-kill.png"
            ),
            "caption": "Gambar 4.6 Bukti Worker Dihentikan dan Task Dipindahkan",
        },
    ),
    ("h2", "4.6 Keterbatasan Pengukuran"),
    (
        "p",
        "Beberapa keterbatasan perlu disampaikan agar angka pada laporan ini dibaca sesuai "
        "konteksnya:",
    ),
    (
        "bullets",
        [
            "Data berasal dari satu run tanpa ulangan. Tidak ada simpangan baku, sehingga setiap "
            "angka pada Bab IV adalah satu pengamatan dan perbedaan kecil antar nilai tidak dapat "
            "ditafsirkan sebagai perbedaan yang nyata.",
            "Pembanding berupa pemrosesan berurutan pada perangkat yang sama tidak dijalankan. "
            "Karena itu percepatan dan efisiensi tidak dihitung, dan pembahasan memakai "
            "pemanfaatan "
            "kapasitas serta waktu tunggu.",
            "Dataset hanya 256 MiB atau 65 task. Beban sebesar ini tidak cukup untuk membuat "
            "sembilan "
            "laptop bekerja terus-menerus, sehingga hasilnya belum menggambarkan perilaku sistem "
            "pada beban besar.",
            "Master hanya menunggu 120 detik, sedangkan dua Worker datang setelah batas itu. Run "
            "karena itu berjalan dengan tujuh Worker sejak awal, dan hanya delapan Worker yang "
            "benar-benar mengerjakan task. Angka yang dilaporkan mewakili konfigurasi efektif "
            "delapan Worker, bukan sembilan Worker yang bekerja penuh sejak awal.",
            "Worker yang baru terdaftar di tengah run tidak memperoleh bagian task yang sepadan. "
            "ghea tidak menyelesaikan satu task pun, sehingga nilai imbalance factor 2,11 lebih "
            "banyak dipengaruhi waktu pendaftaran dan gangguan koneksi daripada keadilan "
            "penjadwalan.",
            "Payload chunk dihapus setelah run untuk menghemat ruang penyimpanan. Dekompresi ulang "
            "karena itu tidak dapat dijalankan pada salinan yang tersedia, sehingga laporan ini "
            "tidak mengklaim hasil verifikasi ulang. Bukti yang tersimpan adalah manifest berisi "
            "65 "
            "entri dengan SHA-256 masukan dan ukuran hasil, tanpa entri gagal.",
            "Penggunaan CPU Worker tidak dapat dipakai. Sampler membaca proses utama Worker, "
            "sedangkan kompresi berjalan pada proses anak, sehingga nilai pada `system.csv` hampir "
            "selalu nol. Analisis beban Worker karena itu memakai lama kompresi yang dilaporkan "
            "setiap hasil task.",
            "Bandwidth dan latensi jaringan tidak diukur per node. Pengaruh jaringan disimpulkan "
            "dari waktu tunggu dan jumlah kematian Worker, bukan dari pengukuran jaringan "
            "langsung.",
            "Spesifikasi perangkat keras setiap laptop tidak dicatat secara rinci. Perbedaan "
            "kemampuan perangkat hanya terbaca dari rata-rata lama kompresi per task.",
            "Master tidak direplikasi sehingga menjadi titik kegagalan tunggal. Bila Master "
            "berhenti, run harus diulang dari awal.",
            "Jaringan nirkabel dipakai bersama perangkat lain, sehingga kapasitas yang tersedia "
            "untuk run ini tidak tetap sepanjang waktu pengukuran.",
        ],
    ),
    # ------------------------------------------------------------- KESIMPULAN
    ("h1", ("", "KESIMPULAN")),
    (
        "p",
        "Berdasarkan perancangan, implementasi, pelaksanaan pada sepuluh laptop fisik, dan "
        "pembahasan yang telah dilakukan, dapat ditarik beberapa kesimpulan utama:",
    ),
    (
        "bullets",
        [
            "Sistem kompresi data terdistribusi berbasis Master-Worker berhasil dijalankan pada "
            "sepuluh laptop fisik dalam satu jaringan lokal, yaitu satu Master dan sembilan "
            "Worker, "
            "dengan pertukaran data melalui protokol TCP berframe dan pemeriksaan SHA-256 pada "
            "setiap chunk.",
            "Seluruh 65 task selesai dikerjakan tanpa satu pun task gagal. Waktu penyelesaian "
            "156,48 detik dengan throughput 1,64 MB/s dan rasio kompresi 2,63, sehingga data 256 "
            "MiB menyusut menjadi 97,28 MiB.",
            "Ketahanan terhadap kegagalan terbukti pada kondisi jaringan yang tidak stabil. "
            "Tercatat 24 kematian Worker dan 20 penyambungan ulang, 8 task dikembalikan ke "
            "antrean, "
            "dan 2 hasil ganda diabaikan tanpa merusak hasil akhir. Worker yang dihentikan Master "
            "terdeteksi dalam 0,2 detik dan task yang dipegangnya selesai dikerjakan Worker lain "
            "12,9 detik kemudian.",
            "Pembagian beban belum merata. shafa menyelesaikan 17 task atau 26,2 persen, sedangkan "
            "ghea tidak menyelesaikan satu task pun, sehingga imbalance factor mencapai 2,11. "
            "Penyebab utamanya adalah waktu pendaftaran yang berbeda dan koneksi yang terputus, "
            "bukan penjadwalan yang memihak.",
            "Kapasitas paralel belum terpakai. Total waktu kompresi hanya 43,30 detik dari 1.408,3 "
            "worker-detik yang tersedia, atau sekitar 3,1 persen. Median waktu dari penugasan "
            "sampai "
            "hasil diterima 1,25 detik, sedangkan median kompresinya 0,18 detik, sehingga waktu "
            "run "
            "lebih banyak dipakai untuk menunggu koneksi pulih dan task diulang.",
            "Master tidak menjadi batas pada run ini karena penggunaan CPU-nya rata-rata 2,15 "
            "persen. Batas kinerja berasal dari penyaluran task dan koneksi jaringan, yaitu "
            "pengiriman chunk 4 MiB yang blocking serta churn jaringan nirkabel.",
        ],
    ),
    (
        "p",
        "Keterbatasan yang perlu dinyatakan adalah penggunaan satu run tanpa ulangan dan tanpa "
        "pembanding berurutan pada perangkat yang sama, sehingga percepatan tidak dapat dihitung. "
        "Dataset 256 MiB menghasilkan beban yang ringan, barrier 120 detik membuat run dimulai "
        "dengan tujuh Worker, satu Worker tidak memperoleh task, payload chunk telah dihapus "
        "sehingga verifikasi ulang tidak dapat dijalankan, dan bandwidth jaringan tidak diukur "
        "secara langsung. Keterbatasan tersebut tidak mengubah kesimpulan mengenai cara kerja "
        "sistem, tetapi membatasi seberapa jauh angka dapat digeneralisasi.",
    ),
    (
        "p",
        "Saran untuk pengembangan berikutnya adalah mengulang pengukuran beberapa kali dan "
        "menjalankan pembanding berurutan pada perangkat yang sama agar percepatan dapat dihitung, "
        "memakai dataset yang lebih besar agar seluruh Worker bekerja terus-menerus, memastikan "
        "seluruh Worker terdaftar sebelum run dimulai, memindahkan pengiriman chunk ke thread "
        "terpisah per koneksi agar pembacaan heartbeat tidak tertahan, mengukur bandwidth dan "
        "latensi setiap node, serta menambah replikasi Master atau mekanisme checkpoint agar run "
        "tidak bergantung pada satu proses.",
    ),
    # --------------------------------------------------------- DAFTAR PUSTAKA
    ("h1", ("", "DAFTAR PUSTAKA")),
    (
        "plain",
        "Python Software Foundation. The Python Standard Library, versi 3.11 dan lebih baru. "
        "https://docs.python.org/3/",
    ),
    (
        "plain",
        "Python Software Foundation. multiprocessing, Process-based parallelism. "
        "https://docs.python.org/3/library/multiprocessing.html",
    ),
    (
        "plain",
        "Python Software Foundation. socket, Low-level networking interface. "
        "https://docs.python.org/3/library/socket.html",
    ),
    (
        "plain",
        "Python Software Foundation. lzma, Compression using the LZMA algorithm. "
        "https://docs.python.org/3/library/lzma.html",
    ),
    (
        "plain",
        "Python Software Foundation. hashlib, Secure hashes and message digests. "
        "https://docs.python.org/3/library/hashlib.html",
    ),
    (
        "plain",
        "Rodola, G. psutil, Cross-platform lib for process and system monitoring in Python. "
        "https://psutil.readthedocs.io",
    ),
    (
        "plain",
        "Matplotlib Development Team. Matplotlib documentation. https://matplotlib.org/stable/",
    ),
    (
        "plain",
        "Rujukan buku atau paper untuk rumus speedup, efficiency, dan hukum Amdahl: PERLU DIISI "
        "USER (penulis, tahun, judul, halaman).",
    ),
    (
        "plain",
        "Tanggal akses seluruh tautan di atas belum dicatat pada ASSETS.md dan perlu dilengkapi "
        "sebelum laporan dikumpulkan.",
    ),
]
