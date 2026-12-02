"""UT-CFG-01..02: pemuatan TOML dan override dari argumen CLI."""

from __future__ import annotations

from pathlib import Path

import pytest

from pcomp import constants
from pcomp.config import ConfigError, load_master_config, load_toml, load_worker_config


def test_load_toml(tmp_path: Path) -> None:
    """UT-CFG-01: file TOML terbaca menjadi dict."""
    path = tmp_path / "contoh.toml"
    path.write_text('host = "127.0.0.1"\nport = 6000\n', encoding="utf-8")
    assert load_toml(path) == {"host": "127.0.0.1", "port": 6000}


def test_load_toml_missing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_toml(tmp_path / "tidak-ada.toml")


def test_load_toml_invalid(tmp_path: Path) -> None:
    path = tmp_path / "rusak.toml"
    path.write_text("ini bukan = = toml", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_toml(path)


def test_master_defaults_from_repo(repo_root: Path) -> None:
    """UT-CFG-01b: config/master.toml bawaan repo dapat dimuat."""
    config = load_master_config(repo_root / "config" / "master.toml")
    assert config.port == 5050
    assert config.algo == "lzma"
    assert config.level == 6
    assert config.chunk_mb == 4
    assert config.scheduler == "dynamic"
    assert config.expect_workers == 9
    assert config.heartbeat_interval == 2.0
    # ADR-021: 60 dtk = 2 x batas satu pengiriman; Master punya thread pengirim terpisah.
    assert config.heartbeat_timeout == 60.0
    assert config.max_attempts == 5
    assert config.min_workers == 0
    assert config.max_concurrent_sends == 4


def test_worker_defaults_from_repo(repo_root: Path) -> None:
    config = load_worker_config(repo_root / "config" / "worker.toml")
    assert config.worker_id == "w1"
    assert config.procs == 4
    assert config.throttle == 0.0
    assert config.seed == 0


def test_cli_override_master(repo_root: Path) -> None:
    """UT-CFG-02: nilai CLI menimpa TOML, nilai None diabaikan."""
    config = load_master_config(
        repo_root / "config" / "master.toml",
        overrides={"port": 6000, "scheduler": "static", "level": None},
    )
    assert config.port == 6000
    assert config.scheduler == "static"
    assert config.level == 6


def test_cli_override_worker(repo_root: Path) -> None:
    config = load_worker_config(
        repo_root / "config" / "worker.toml",
        overrides={"procs": 8, "worker_id": "w9"},
    )
    assert config.procs == 8
    assert config.worker_id == "w9"


def test_invalid_port_rejected(repo_root: Path) -> None:
    with pytest.raises(ConfigError):
        load_master_config(repo_root / "config" / "master.toml", overrides={"port": 0})


def test_invalid_scheduler_rejected(repo_root: Path) -> None:
    with pytest.raises(ConfigError):
        load_master_config(repo_root / "config" / "master.toml", overrides={"scheduler": "acak"})


def test_invalid_procs_rejected(repo_root: Path) -> None:
    with pytest.raises(ConfigError):
        load_worker_config(repo_root / "config" / "worker.toml", overrides={"procs": 0})


def test_missing_field_rejected(tmp_path: Path) -> None:
    path = tmp_path / "kurang.toml"
    path.write_text('host = "0.0.0.0"\n', encoding="utf-8")
    with pytest.raises(ConfigError):
        load_master_config(path)


def test_wrong_type_rejected(repo_root: Path) -> None:
    with pytest.raises(ConfigError):
        load_master_config(repo_root / "config" / "master.toml", overrides={"port": "5050"})


def test_worker_socket_timeout_dari_repo(repo_root: Path) -> None:
    """UT-CFG-03: batas kirim Master tidak boleh melebihi heartbeat timeout (ADR-021).

    Sejak Master memakai thread pengirim terpisah, pembacaan pesan tidak terhalang kiriman
    payload; yang wajib dijaga adalah anggaran timeout: satu kiriman harus selesai jauh
    sebelum Worker dinyatakan mati.
    """
    config = load_worker_config(repo_root / "config" / "worker.toml")
    assert config.socket_timeout == 30.0
    master = load_master_config(repo_root / "config" / "master.toml")
    assert master.heartbeat_timeout >= 2 * constants.DEFAULT_SOCKET_TIMEOUT


def test_worker_socket_timeout_override_cli(repo_root: Path) -> None:
    """UT-CFG-04: opsi `--socket-timeout` menimpa nilai TOML."""
    config = load_worker_config(
        repo_root / "config" / "worker.toml", overrides={"socket_timeout": 45.0}
    )
    assert config.socket_timeout == 45.0


def test_worker_socket_timeout_tidak_valid_ditolak(repo_root: Path) -> None:
    """UT-CFG-05: batas tunggu socket nol atau negatif ditolak."""
    for value in (0.0, -1.0):
        with pytest.raises(ConfigError):
            load_worker_config(
                repo_root / "config" / "worker.toml", overrides={"socket_timeout": value}
            )


def test_min_workers_dan_batas_kirim(repo_root: Path) -> None:
    """UT-CFG-06: `min_workers` tidak boleh melebihi kuota dan batas kirim minimal 1."""
    config = load_master_config(repo_root / "config" / "master.toml", overrides={"min_workers": 5})
    assert config.min_workers == 5
    with pytest.raises(ConfigError):
        load_master_config(repo_root / "config" / "master.toml", overrides={"min_workers": 10})
    with pytest.raises(ConfigError):
        load_master_config(
            repo_root / "config" / "master.toml", overrides={"max_concurrent_sends": 0}
        )
