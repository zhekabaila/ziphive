"""CLI Master: `python -m pcomp.master` (PLAN.md P4-T1)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from pcomp import constants
from pcomp.banner import try_print_banner
from pcomp.config import ConfigError, load_master_config
from pcomp.logging_setup import setup_logging
from pcomp.master.server import MasterServer
from pcomp.nodeinfo import format_ram

OVERRIDE_KEYS = (
    "host",
    "port",
    "input",
    "out",
    "algo",
    "level",
    "chunk_mb",
    "repeat",
    "expect_workers",
    "min_workers",
    "scheduler",
    "heartbeat_interval",
    "heartbeat_timeout",
    "max_attempts",
    "max_concurrent_sends",
)


def build_parser() -> argparse.ArgumentParser:
    """Parser argumen Master; CLI menimpa nilai TOML."""
    parser = argparse.ArgumentParser(prog="pcomp.master", description="Master ZipHive")
    parser.add_argument("--config", default=str(constants.DEFAULT_MASTER_CONFIG))
    parser.add_argument("--host")
    parser.add_argument("--port", type=int)
    parser.add_argument("--input")
    parser.add_argument("--out")
    parser.add_argument("--algo", choices=["gzip", "bz2", "lzma", "sim"])
    parser.add_argument("--level", type=int)
    parser.add_argument("--chunk-mb", type=int)
    parser.add_argument("--repeat", type=int)
    parser.add_argument("--expect-workers", type=int)
    parser.add_argument(
        "--min-workers",
        type=int,
        help="jumlah Worker minimal untuk mulai lebih awal dari --expect-workers (0 = sama)",
    )
    parser.add_argument(
        "--max-concurrent-sends",
        type=int,
        help="batas kiriman TASK besar yang berjalan serentak",
    )
    parser.add_argument("--scheduler", choices=["dynamic", "static"])
    parser.add_argument("--heartbeat-interval", type=float, help="detik antar heartbeat")
    parser.add_argument("--heartbeat-timeout", type=float, help="detik batas Worker dianggap mati")
    parser.add_argument("--max-attempts", type=int, help="batas percobaan sebelum dead-letter")
    parser.add_argument(
        "--barrier-timeout",
        type=float,
        default=constants.DEFAULT_BARRIER_TIMEOUT,
        help="detik menunggu Worker sebelum mulai atau berhenti",
    )
    parser.add_argument(
        "--inject-kills",
        type=int,
        default=0,
        help="jumlah Worker yang dimatikan Master untuk E5 (0 = nonaktif)",
    )
    parser.add_argument(
        "--inject-kill-fraction",
        type=float,
        default=0.5,
        help="fraksi task selesai saat KILL dikirim (E5)",
    )
    parser.add_argument("--group-config", default=str(constants.DEFAULT_GROUP_CONFIG))
    parser.add_argument("--log-level", default="INFO")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Jalankan Master; exit code bukan nol bila ada task gagal atau tanpa Worker."""
    args = build_parser().parse_args(argv)
    try_print_banner(Path(args.group_config))
    overrides = {key: getattr(args, key) for key in OVERRIDE_KEYS}
    try:
        config = load_master_config(Path(args.config), overrides)
    except (FileNotFoundError, ConfigError) as exc:
        setup_logging(level=args.log_level)
        print(f"MASTER GAGAL: {exc}", file=sys.stderr)
        return constants.EXIT_ERROR

    # Log Master selalu disimpan di folder keluaran run agar insiden dapat dibedah
    # setelah terminal ditutup (ADR-021).
    log_file = Path(config.out) / "logs" / "master.log"
    setup_logging(level=args.log_level, log_file=log_file)

    try:
        server = MasterServer(
            config,
            barrier_timeout=args.barrier_timeout,
            inject_kills=args.inject_kills,
            inject_kill_fraction=args.inject_kill_fraction,
        )
    except (FileNotFoundError, OSError, ValueError) as exc:
        print(f"MASTER GAGAL: {exc}", file=sys.stderr)
        return constants.EXIT_ERROR

    code = server.run()
    if server.last_error:
        print(f"MASTER GAGAL: {server.last_error}", file=sys.stderr)
    elif server.metrics:
        metrics = server.metrics
        print(f"tasks        : {metrics['tasks']}")
        print(f"tasks_ok     : {metrics['tasks_ok']}")
        print(f"tasks_failed : {metrics['tasks_failed']}")
        print(f"workers      : {metrics['workers']}")
        print(f"total_mb     : {metrics['total_mb']}")
        print(f"ratio        : {metrics['ratio']}")
        print(f"time_s       : {metrics['time_s']}")
        print(f"throughput   : {metrics['throughput_mbs']} MB/s")
        print(f"worker_deaths: {metrics.get('worker_deaths', 0)}")
        print_worker_table(metrics.get("worker_stats", []))
        print(f"log          : {log_file}")
    if code == constants.EXIT_OK:
        print("MASTER OK")
    else:
        print("MASTER FAILED")
    return code


def print_worker_table(rows: list[dict[str, Any]]) -> None:
    """Cetak ringkasan per Worker: task, waktu kerja, kegagalan, dan spesifikasi."""
    if not rows:
        return
    print("")
    print(f"{'ID':<12}{'TASK':>6}{'BUSY(s)':>10}{'FAIL':>6}{'CORE':>6}{'RAM':>10}  OS")
    for row in sorted(rows, key=lambda item: str(item.get("worker_id", ""))):
        print(
            f"{str(row.get('worker_id', '')):<12}"
            f"{int(row.get('tasks_done', 0)):>6}"
            f"{float(row.get('busy_sec', 0.0)):>10.2f}"
            f"{int(row.get('tasks_failed', 0)):>6}"
            f"{int(row.get('cores', 0)):>6}"
            f"{format_ram(int(row.get('ram_total_mb', 0))):>10}  "
            f"{row.get('os', '-')}"
        )
