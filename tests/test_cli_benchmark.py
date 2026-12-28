"""Benchmark commands explain unusable input files instead of raising."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tender.cli import main

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = str(ROOT / "experiments/retry-ablation-v1.toml")
DATASET = str(ROOT / "benchmarks/tasks.jsonl")


@pytest.mark.parametrize("command", ["validate-benchmark", "run-experiment"])
@pytest.mark.parametrize(
    ("option", "content", "message"),
    [
        ("--manifest", None, "No such file"),
        ("--manifest", "not toml", "cannot load"),
        ("--manifest", 'name = "x"', "missing field 'dataset'"),
        ("--dataset", None, "No such file"),
        ("--dataset", "{bad", "line 1"),
    ],
)
def test_unusable_input_is_explained(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: str,
    option: str,
    content: str | None,
    message: str,
) -> None:
    broken = tmp_path / "input"
    if content is not None:
        broken.write_text(content, encoding="utf-8")
    files = {"--manifest": MANIFEST, "--dataset": DATASET, option: str(broken)}

    with pytest.raises(SystemExit) as exit_info:
        main([command, *(part for pair in files.items() for part in pair)])

    assert exit_info.value.code == 2
    error = capsys.readouterr().err
    assert f"cannot load {broken}" in error and message in error


def test_validate_benchmark_summarizes_the_dataset(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate-benchmark", "--manifest", MANIFEST, "--dataset", DATASET]) == 0
    assert json.loads(capsys.readouterr().out)["tasks"] > 0
