"""Konstanta global paket pcomp (AGENTS.md bagian 4)."""

from __future__ import annotations

from pathlib import Path

PROJECT_NAME = "ZipHive"
PACKAGE_NAME = "pcomp"
__version__ = "1.1.0"

# Versi format pesan; naikkan bila format berubah (PROTOCOL.md).
PROTOCOL_VERSION = 3

# Lokasi default konfigurasi; dapat ditimpa lewat argumen CLI.
DEFAULT_GROUP_CONFIG = Path("config") / "group.toml"
DEFAULT_MASTER_CONFIG = Path("config") / "master.toml"
DEFAULT_WORKER_CONFIG = Path("config") / "worker.toml"
DEFAULT_NODES_CONFIG = Path("config") / "nodes.toml"

# Batas frame protokol (PROTOCOL.md bagian 1).
FRAME_PREFIX_SIZE = 12
HEADER_LENGTH_STRUCT = "!I"
PAYLOAD_LENGTH_STRUCT = "!Q"
MAX_HEADER_BYTES = 64 * 1024
MAX_PAYLOAD_BYTES = 64 * 1024 * 1024

# Nilai default protokol dan jaringan (PROTOCOL.md bagian 4).
DEFAULT_PORT = 5050
DEFAULT_SOCKET_TIMEOUT = 30.0
DEFAULT_CONNECT_TIMEOUT = 5.0
DEFAULT_CONNECT_ATTEMPTS = 10
DEFAULT_CONNECT_BACKOFF_MIN = 0.5
DEFAULT_CONNECT_BACKOFF_MAX = 5.0
DEFAULT_HEARTBEAT_INTERVAL = 2.0
# Batas Master menilai Worker mati. Harus lebih longgar daripada batas satu pengiriman
# (DEFAULT_SOCKET_TIMEOUT) karena satu kiriman 4 MiB yang tersumbat bukan berarti Worker
# mati (ADR-021). Nilai 60 detik = 2 x 30 detik.
DEFAULT_HEARTBEAT_TIMEOUT = 60.0
# Batas tunggu socket Worker saat menunggu pesan Master. Dengan thread pengirim terpisah
# di Master (ADR-021), Master selalu membaca pesan walau sedang mengirim data, sehingga
# batas ini tidak lagi perlu lebih longgar daripada heartbeat_timeout Master.
DEFAULT_WORKER_SOCKET_TIMEOUT = 30.0
DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_BARRIER_TIMEOUT = 120.0

# Monitoring dan instrumentasi (ADR-021).
# Jumlah pengiriman TASK besar yang boleh berjalan serentak agar sembilan kiriman 4 MiB
# tidak berebut bandwidth sekaligus.
DEFAULT_MAX_CONCURRENT_SENDS = 4
# Satu pengiriman yang lebih lambat dari ini dicatat sebagai peringatan.
SLOW_SEND_WARN_SEC = 2.0
# Interval baris status hidup Master saat run berjalan.
PROGRESS_INTERVAL_SEC = 1.0

# Default kompresi dan task decomposition (PLAN.md bagian Default dan asumsi).
MIB = 1024 * 1024
DEFAULT_CHUNK_MB = 4
DEFAULT_REPEAT = 1
DEFAULT_ALGO = "lzma"
DEFAULT_LEVEL = 6
SIM_SECONDS_PER_MB = 0.02

# Sampling psutil dan nama berkas metrik (PLAN.md P7-T1, EXPERIMENTS.md bagian 3).
SYSTEM_SAMPLE_INTERVAL = 1.0
SYSTEM_CSV_NAME = "system.csv"
BENCH_ENV_NAME = "env.json"

# Default jumlah proses untuk baseline local parallel; sama dengan config/worker.toml.
DEFAULT_PROCS = 4

EXIT_OK = 0
EXIT_ERROR = 1
# Worker keluar karena pesan KILL dari Master (E5 pada node fisik). Launcher memakai kode
# ini untuk berhenti, bukan mengulang Worker yang sengaja dimatikan.
EXIT_KILLED = 3
