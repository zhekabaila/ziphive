"""CLI Worker: `python -m pcomp.worker` (PLAN.md P4-T3)."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from pcomp import constants
from pcomp.banner import try_print_banner
from pcomp.config import ConfigError, load_worker_config
from pcomp.logging_setup import setup_logging
from pcomp.worker.client import WorkerClient

OVERRIDE_KEYS = (
    "master",
    "worker_id",
    "procs",
    "throttle",
    "fail_after_tasks",
    "fail_after_sec",
    "task_fail_rate",
    "seed",
    "socket_timeout",
)


def build_parser() -> argparse.ArgumentParser:
    """Parser argumen Worker; CLI menimpa nilai TOML."""
    parser = argparse.ArgumentParser(prog="pcomp.worker", description="Worker ZipHive")
    parser.add_argument("--config", default=str(constants.DEFAULT_WORKER_CONFIG))
    parser.add_argument("--master", help="alamat Master host:port")
    parser.add_argument("--id", dest="worker_id", help="identitas Worker")
    parser.add_argument("--procs", type=int, help="jumlah proses kompresi")
    parser.add_argument(
        "--throttle",
        type=float,
        help="detik jeda per task untuk meniru Worker lambat (0 = tanpa jeda)",
    )
    parser.add_argument(
        "--fail-after-tasks",
        type=int,
        help="keluar paksa setelah K task selesai (0 = nonaktif)",
    )
    parser.add_argument(
        "--fail-after-sec",
        type=float,
        help="keluar paksa setelah S detik (0 = nonaktif)",
    )
    parser.add_argument(
        "--task-fail-rate",
        type=float,
        help="peluang task gagal (0.0 sampai 1.0) untuk menguji retry",
    )
    parser.add_argument("--seed", type=int, help="seed kegagalan task deterministik")
    parser.add_argument(
        "--socket-timeout",
        type=float,
        help="detik batas tunggu pesan Master sebelum Worker menyimpulkan Master hilang",
    )
    parser.add_argument(
        "--protocol-version",
        type=int,
        default=constants.PROTOCOL_VERSION,
        help="versi protokol yang dikirim saat REGISTER (untuk uji penolakan)",
    )
    parser.add_argument("--group-config", default=str(constants.DEFAULT_GROUP_CONFIG))
    parser.add_argument("--log-level", default="INFO")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Jalankan Worker sampai Master mengirim SHUTDOWN."""
    args = build_parser().parse_args(argv)
    try_print_banner(Path(args.group_config))
    overrides = {key: getattr(args, key) for key in OVERRIDE_KEYS}
    try:
        config = load_worker_config(Path(args.config), overrides)
    except (FileNotFoundError, ConfigError) as exc:
        setup_logging(level=args.log_level)
        print(f"WORKER GAGAL: {exc}", file=sys.stderr)
        return constants.EXIT_ERROR

    # Log Worker disimpan sendiri agar penyebab putus tidak hilang saat terminal ditutup.
    # Launcher laptop fisik sudah menyimpan seluruh stdout ke berkas yang sama, jadi ia
    # menyalakan PCOMP_LOG_SUPPRESS_FILE untuk menghindari baris ganda (ADR-021).
    log_file: Path | None = None
    if not os.environ.get("PCOMP_LOG_SUPPRESS_FILE"):
        log_file = Path("logs") / f"worker-{config.worker_id}.log"
    setup_logging(
        level=args.log_level,
        log_file=log_file,
        prefix=f"[{config.worker_id}]",
    )

    client = WorkerClient(config, protocol_version=args.protocol_version)
    code = client.run()
    if code == constants.EXIT_OK:
        print(f"WORKER OK ({config.worker_id})")
    else:
        reason = getattr(client, "exit_reason", "") or "tanpa alasan"
        print(f"WORKER FAILED ({config.worker_id}): {reason}")
    return code
