"""UT-NODE-13.. dan UT-MON-04..: spesifikasi node serta pembaca hasil run (ADR-021)."""

from __future__ import annotations

import json
from pathlib import Path

from pcomp.metrics.system import Sample
from pcomp.monitor import (
    death_reasons,
    format_summary,
    heartbeat_gaps,
    registration_times,
    summarise_run,
    task_latencies,
)
from pcomp.nodeinfo import collect_node_info, format_ram, physical_cores


def test_collect_node_info_lengkap() -> None:
    """UT-NODE-13: identitas mesin terisi dan konsisten."""
    info = collect_node_info("uji")

    assert info["hostname"] == "uji"
    assert info["cores"] >= 1
    assert info["cpu_logical"] >= info["cores"]
    assert info["ram_total_mb"] > 0
    assert info["os"]
    assert info["python"]
    assert info["cpu_model"]


def test_physical_cores_minimal_satu() -> None:
    """UT-NODE-14: jumlah core fisik tidak pernah nol."""
    assert physical_cores(1) >= 1


def test_format_ram() -> None:
    """UT-NODE-15: RAM tidak diketahui ditampilkan sebagai tanda hubung."""
    assert format_ram(0) == "-"
    assert format_ram(2048) == "2.0 GiB"


def test_death_reasons_dan_registrasi() -> None:
    """UT-MON-04: alasan kematian dihitung dan waktu registrasi relatif terhadap event awal."""
    events = [
        {"ts": 100.0, "event": "worker_registered", "worker_id": "a"},
        {"ts": 110.0, "event": "worker_dead", "worker_id": "a", "reason": "heartbeat timeout"},
        {"ts": 112.0, "event": "worker_rejoined", "worker_id": "a"},
        {"ts": 120.0, "event": "worker_dead", "worker_id": "a", "reason": "heartbeat timeout"},
    ]

    assert death_reasons(events) == {"heartbeat timeout": 2}
    assert registration_times(events) == {"a": 0.0}


def test_task_latencies_memakai_assign_terakhir() -> None:
    """UT-MON-05: latensi dihitung dari `task_assigned` terakhir sebelum `task_done`."""
    events = [
        {"ts": 10.0, "event": "task_assigned", "task_id": 1},
        {"ts": 12.0, "event": "task_assigned", "task_id": 1},
        {"ts": 15.0, "event": "task_done", "task_id": 1},
        {"ts": 16.0, "event": "task_done", "task_id": 2},
    ]

    assert task_latencies(events) == [3.0]


def test_heartbeat_gaps() -> None:
    """UT-MON-06: hanya jeda di atas ambang yang dilaporkan."""
    samples = [
        Sample(ts=value, role="worker", worker_id="a") for value in (0.0, 1.0, 2.0, 25.0, 26.0)
    ]

    assert heartbeat_gaps(samples, 3.0) == {"a": [23.0]}


def test_summarise_run_membaca_berkas(tmp_path: Path) -> None:
    """UT-MON-07: ringkasan run dibaca dari events.jsonl dan metrics.json."""
    out_dir = tmp_path / "out"
    out_dir.mkdir()
    events = [
        {"ts": 1.0, "event": "run_started", "tasks": 2, "expect_workers": 2, "workers": 1},
        {"ts": 2.0, "event": "worker_registered", "worker_id": "a"},
        {"ts": 3.0, "event": "worker_dead", "worker_id": "a", "reason": "gagal kirim task"},
    ]
    (out_dir / "events.jsonl").write_text(
        "".join(json.dumps(item) + "\n" for item in events), encoding="utf-8"
    )
    (out_dir / "metrics.json").write_text(
        json.dumps(
            {
                "tasks": 2,
                "tasks_ok": 2,
                "time_s": 3.5,
                "throughput_mbs": 1.0,
                "tasks_retried": 0,
            }
        ),
        encoding="utf-8",
    )

    report = summarise_run(out_dir)

    assert report["events"] == 3
    assert report["finished"] is True
    assert report["death_reasons"] == {"gagal kirim task": 1}
    assert report["arrivals"] == {"a": 1.0}
    text = format_summary(report)
    assert "2/2 task" in text
    assert "gagal kirim task 1" in text
