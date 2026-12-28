"""The CLI, the package, and the project metadata agree on the version."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from tender.cli import main


def test_version_flag_matches_the_project_version(capsys: pytest.CaptureFixture[str]) -> None:
    pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
    version = tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]["version"]
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out == f"tender {version}\n"
