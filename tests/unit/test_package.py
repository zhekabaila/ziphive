"""UT-BOOT-01: paket pcomp dapat diimpor dan versinya konsisten."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pcomp
import pcomp.bench
import pcomp.master
import pcomp.metrics
import pcomp.tools
import pcomp.worker
from pcomp import constants


def test_package_importable() -> None:
    assert pcomp.__version__ == constants.__version__


def test_version_format() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", pcomp.__version__)


def test_project_constants() -> None:
    assert constants.PROJECT_NAME == "ZipHive"
    assert constants.PACKAGE_NAME == "pcomp"


def test_protocol_version_matches_protocol_doc(repo_root: Path) -> None:
    """PROTOCOL.md dan constants menyebut versi protokol yang sama."""
    text = (repo_root / "PROTOCOL.md").read_text(encoding="utf-8")
    match = re.search(r"PROTOCOL_VERSION\s*=\s*(\d+)", text)
    assert match is not None
    assert int(match.group(1)) == constants.PROTOCOL_VERSION


def test_pyproject_version_matches_constants(repo_root: Path) -> None:
    """Versi di pyproject.toml harus sama dengan constants.__version__."""
    with (repo_root / "pyproject.toml").open("rb") as handle:
        metadata = tomllib.load(handle)
    assert metadata["project"]["version"] == constants.__version__
