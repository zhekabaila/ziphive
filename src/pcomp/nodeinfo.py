"""Identitas perangkat untuk REGISTER dan tabel node Master (ADR-021).

Worker mengirim spesifikasi mesinnya agar Master dapat menampilkan siapa berada di mana
dan berapa kapasitas sebenarnya. Semua nilai berasal dari stdlib dan psutil, tanpa
perintah shell, sehingga aman di macOS, Linux, dan Windows.
"""

from __future__ import annotations

import platform
import socket
from typing import Any

import psutil

from pcomp import constants

CPU_MODEL_MAX_CHARS = 64


def logical_cores() -> int:
    """Jumlah core logis; minimal 1 agar pembagian tidak pernah nol."""
    return max(1, psutil.cpu_count(logical=True) or 1)


def physical_cores(logical: int | None = None) -> int:
    """Jumlah core fisik; bila sistem tidak melaporkan, pakai separuh core logis."""
    reported = psutil.cpu_count(logical=False)
    if reported:
        return max(1, int(reported))
    return max(1, (logical if logical is not None else logical_cores()) // 2)


def total_ram_mb() -> int:
    """Total RAM dalam MiB (dibulatkan ke bawah)."""
    try:
        return int(psutil.virtual_memory().total // constants.MIB)
    except OSError:  # pragma: no cover - platform tanpa informasi memori
        return 0


def cpu_model() -> str:
    """Nama prosesor seadanya; platform.processor() bisa kosong di Linux."""
    name = platform.processor() or platform.machine() or "unknown"
    return name.strip()[:CPU_MODEL_MAX_CHARS]


def os_name() -> str:
    """Nama sistem operasi dan rilisnya, mis. `Darwin 24.1.0`."""
    return f"{platform.system()} {platform.release()}".strip()


def python_version() -> str:
    """Versi Python yang menjalankan Worker."""
    return platform.python_version()


def collect_node_info(hostname: str | None = None) -> dict[str, Any]:
    """Kumpulkan field REGISTER yang menjelaskan mesin ini."""
    logical = logical_cores()
    return {
        "hostname": hostname or socket.gethostname(),
        "cores": physical_cores(logical),
        "cpu_logical": logical,
        "cpu_model": cpu_model(),
        "ram_total_mb": total_ram_mb(),
        "os": os_name(),
        "python": python_version(),
    }


def format_ram(ram_total_mb: int) -> str:
    """Tampilkan RAM sebagai GiB dengan satu desimal; `-` bila tidak diketahui."""
    if ram_total_mb <= 0:
        return "-"
    return f"{ram_total_mb / 1024:.1f} GiB"
