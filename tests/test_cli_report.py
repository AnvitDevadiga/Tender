"""`tender report render` explains unreadable input instead of raising."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tender.cli import main

REPORT = Path(__file__).resolve().parents[1] / "demo/data/patch-demo/candidate-1/report.json"


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (None, "cannot read"),
        (b"{bad", "cannot read"),
        (b"\xff", "cannot read"),
        (b"[]", "not a report"),
        (b"{}", "not a report"),
    ],
)
def test_render_reports_unreadable_input(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], content: bytes | None, message: str
) -> None:
    report = tmp_path / "report.json"
    if content is not None:
        report.write_bytes(content)

    with pytest.raises(SystemExit) as exit_info:
        main(["report", "render", str(report)])

    assert exit_info.value.code == 2
    error = capsys.readouterr().err
    assert message in error and str(report) in error


def test_render_json_prints_the_report(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["report", "render", str(REPORT), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out) == json.loads(REPORT.read_text(encoding="utf-8"))
