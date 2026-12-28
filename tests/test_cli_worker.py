"""The worker command names its missing setting instead of raising."""

from __future__ import annotations

import pytest

from tender.cli import main


def test_worker_requires_a_workspace_root(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("TENDER_WORKSPACE_ROOT", raising=False)
    with pytest.raises(SystemExit) as exit_info:
        main(["worker"])
    assert exit_info.value.code == 2
    assert "TENDER_WORKSPACE_ROOT" in capsys.readouterr().err
