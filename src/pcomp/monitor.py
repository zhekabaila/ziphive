"""Pembaca berkas run Master untuk membedah insiden (ADR-021).

Dipakai setelah atau selama run:

    python -m pcomp.monitor --out output
    python -m pcomp.monitor --out output --follow

Modul ini hanya membaca `events.jsonl`, `system.csv`, dan `metrics.json`, sehingga bisa
dijalankan di laptop Master tanpa mengganggu run yang sedang berjalan.
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from collections import Counter
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from pcomp import constants
from pcomp.metrics.events import read_events
from pcomp.metrics.system import Sample, read_system_csv

EVENTS_NAME = "events.jsonl"
METRICS_NAME = "metrics.json"
# Jarak antar heartbeat Worker yang lebih besar dari ini dianggap macet, bukan jitter.
DEFAULT_GAP_THRESHOLD = 3.0


def load_metrics(out_dir: Path) -> dict[str, Any]:
    """Baca `metrics.json`; dict kosong bila run belum selesai."""
    path = out_dir / METRICS_NAME
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def load_events(out_dir: Path) -> list[dict[str, Any]]:
    """Baca `events.jsonl`; daftar kosong bila belum ada."""
    path = out_dir / EVENTS_NAME
    if not path.is_file():
        return []
    return read_events(path)


def _count(events: Iterable[dict[str, Any]], name: str) -> int:
    return sum(1 for event in events if event.get("event") == name)


def death_reasons(events: Sequence[dict[str, Any]]) -> dict[str, int]:
    """Hitung alasan `worker_dead` (heartbeat timeout, gagal kirim task, koneksi putus)."""
    counter: Counter[str] = Counter(
        str(event.get("reason", "?")) for event in events if event.get("event") == "worker_dead"
    )
    return dict(counter)


def registration_times(events: Sequence[dict[str, Any]]) -> dict[str, float]:
    """Waktu registrasi pertama tiap Worker, relatif terhadap event paling awal."""
    if not events:
        return {}
    origin = min(float(event.get("ts", 0.0)) for event in events)
    first: dict[str, float] = {}
    for event in events:
        if event.get("event") not in ("worker_registered", "worker_rejoined"):
            continue
        worker_id = str(event.get("worker_id", "?"))
        first.setdefault(worker_id, round(float(event.get("ts", 0.0)) - origin, 2))
    return first


def task_latencies(events: Sequence[dict[str, Any]]) -> list[float]:
    """Selisih `task_assigned` terakhir ke `task_done` untuk setiap task yang selesai."""
    assigned: dict[int, float] = {}
    latencies: list[float] = []
    for event in events:
        name = event.get("event")
        if name == "task_assigned":
            assigned[int(event["task_id"])] = float(event.get("ts", 0.0))
        elif name == "task_done":
            task_id = int(event["task_id"])
            started = assigned.get(task_id)
            if started is not None:
                latencies.append(max(0.0, float(event.get("ts", 0.0)) - started))
    return latencies


def heartbeat_gaps(
    samples: Sequence[Sample], threshold: float = DEFAULT_GAP_THRESHOLD
) -> dict[str, list[float]]:
    """Jarak antar sampel heartbeat per Worker yang melebihi `threshold` detik."""
    times: dict[str, list[float]] = {}
    for sample in samples:
        if sample.role != "worker" or not sample.worker_id:
            continue
        times.setdefault(sample.worker_id, []).append(sample.ts)
    gaps: dict[str, list[float]] = {}
    for worker_id, values in times.items():
        ordered = sorted(values)
        found = [
            round(second - first, 2)
            for first, second in zip(ordered, ordered[1:], strict=False)
            if second - first > threshold
        ]
        if found:
            gaps[worker_id] = found
    return gaps


def latency_summary(latencies: Sequence[float]) -> dict[str, float]:
    """Ringkas latensi task: jumlah, median, rata-rata, dan maksimum."""
    if not latencies:
        return {"n": 0, "median": 0.0, "mean": 0.0, "max": 0.0}
    return {
        "n": len(latencies),
        "median": round(statistics.median(latencies), 3),
        "mean": round(statistics.fmean(latencies), 3),
        "max": round(max(latencies), 3),
    }


def summarise_run(out_dir: Path, *, gap_threshold: float = DEFAULT_GAP_THRESHOLD) -> dict[str, Any]:
    """Kumpulkan ringkasan satu run dari berkas keluaran Master."""
    events = load_events(out_dir)
    samples = read_system_csv(out_dir / constants.SYSTEM_CSV_NAME)
    metrics = load_metrics(out_dir)
    run_started = [event for event in events if event.get("event") == "run_started"]
    return {
        "out_dir": str(out_dir),
        "events": len(events),
        "finished": bool(metrics),
        "dead": _count(events, "worker_dead"),
        "rejoined": _count(events, "worker_rejoined"),
        "disconnected": _count(events, "worker_disconnected"),
        "requeued": _count(events, "task_requeued"),
        "death_reasons": death_reasons(events),
        "arrivals": registration_times(events),
        "barrier": run_started[0] if run_started else None,
        "latency": latency_summary(task_latencies(events)),
        "gaps": heartbeat_gaps(samples, gap_threshold),
        "metrics": metrics,
    }


def format_summary(report: dict[str, Any]) -> str:
    """Susun ringkasan menjadi teks yang dapat dibaca operator."""
    lines: list[str] = [f"Folder run   : {report['out_dir']}"]
    barrier = report.get("barrier")
    if isinstance(barrier, dict):
        lines.append(
            "Barrier      : {} Worker hadir dari {} yang diharapkan".format(
                barrier.get("workers", "?"), barrier.get("expect_workers", "?")
            )
        )
    lines.append(
        "Worker       : {} mati, {} gabung ulang".format(report["dead"], report["rejoined"])
    )
    reasons = report.get("death_reasons") or {}
    if reasons:
        detail = ", ".join(f"{name} {count}" for name, count in sorted(reasons.items()))
        lines.append(f"Alasan mati  : {detail}")
    gaps = report.get("gaps") or {}
    if gaps:
        stalled = ", ".join(
            f"{worker_id} {max(values):.1f} dtk" for worker_id, values in sorted(gaps.items())
        )
        lines.append(f"Heartbeat gap: {stalled}")
    latency = report.get("latency") or {}
    if latency.get("n"):
        lines.append(
            "Latensi task : median {median:.2f} dtk, rata-rata {mean:.2f} dtk, "
            "maks {max:.2f} dtk ({n} task)".format(**latency)
        )
    metrics = report.get("metrics") or {}
    if metrics:
        lines.append(
            "Hasil        : {tasks_ok}/{tasks} task, {time_s:.2f} dtk, "
            "{throughput_mbs:.2f} MB/s, retry {tasks_retried}".format(
                tasks_ok=metrics.get("tasks_ok", 0),
                tasks=metrics.get("tasks", 0),
                time_s=float(metrics.get("time_s", 0.0)),
                throughput_mbs=float(metrics.get("throughput_mbs", 0.0)),
                tasks_retried=metrics.get("tasks_retried", 0),
            )
        )
        lines.append("Worker mati  : {}".format(metrics.get("worker_deaths", report["dead"])))
    return "\n".join(lines)


def status_line(events: Sequence[dict[str, Any]], total: int) -> str:
    """Satu baris status untuk mode `--follow`."""
    done = _count(events, "task_done")
    failed = _count(events, "task_failed")
    return (
        f"done {done + failed}/{total or '?'} · task gagal {failed} · "
        f"Worker mati {_count(events, 'worker_dead')} · "
        f"gabung ulang {_count(events, 'worker_rejoined')}"
    )


def build_parser() -> argparse.ArgumentParser:
    """Parser CLI pemantau."""
    parser = argparse.ArgumentParser(prog="pcomp.monitor", description="Pemantau hasil run")
    parser.add_argument("--out", default="output", help="folder keluaran Master")
    parser.add_argument("--follow", action="store_true", help="pantau terus sampai run selesai")
    parser.add_argument(
        "--interval", type=float, default=2.0, help="detik antar pembacaan pada mode --follow"
    )
    parser.add_argument(
        "--gap-threshold", type=float, default=DEFAULT_GAP_THRESHOLD, help="ambang gap heartbeat"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Cetak ringkasan run; dengan `--follow`, cetak status berkala sampai selesai."""
    args = build_parser().parse_args(argv)
    out_dir = Path(args.out)
    if not args.follow:
        print(format_summary(summarise_run(out_dir, gap_threshold=args.gap_threshold)))
        return constants.EXIT_OK
    try:
        while True:
            report = summarise_run(out_dir, gap_threshold=args.gap_threshold)
            print(status_line(load_events(out_dir), int(report["metrics"].get("tasks", 0))))
            if report["finished"]:
                break
            time.sleep(max(0.2, args.interval))
    except KeyboardInterrupt:
        return constants.EXIT_OK
    print("")
    print(format_summary(summarise_run(out_dir, gap_threshold=args.gap_threshold)))
    return constants.EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
