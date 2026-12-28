"""A manifest cannot vouch for files that are not part of the bundle."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from tender.evidence import sha256_bytes, verify_bundle

BUNDLE = Path(__file__).resolve().parents[1] / "demo/data/patch-demo/candidate-1/evidence"


@pytest.fixture
def bundle(tmp_path: Path) -> Path:
    return Path(shutil.copytree(BUNDLE, tmp_path / "evidence"))


def write_manifest(bundle: Path, payload: bytes) -> None:
    (bundle / "manifest.json").write_bytes(payload)
    (bundle / "manifest.sha256").write_text(f"{sha256_bytes(payload)}  manifest.json\n")


def add_entry(bundle: Path, path: str, data: bytes) -> None:
    manifest: dict[str, Any] = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    manifest["files"].append({"path": path, "bytes": len(data), "sha256": sha256_bytes(data)})
    write_manifest(bundle, json.dumps(manifest).encode())


@pytest.mark.parametrize("absolute", [False, True])
def test_paths_outside_the_bundle_are_rejected(bundle: Path, absolute: bool) -> None:
    outside = bundle.parent / "outside.txt"
    outside.write_bytes(b"x")
    path = str(outside) if absolute else "../outside.txt"
    add_entry(bundle, path, b"x")
    assert verify_bundle(bundle) == [f"file outside the bundle: {path}"]


def test_symlinks_leaving_the_bundle_are_rejected(bundle: Path) -> None:
    outside = bundle.parent / "outside.txt"
    outside.write_bytes(b"x")
    (bundle / "link.txt").symlink_to(outside)
    add_entry(bundle, "link.txt", b"x")
    assert verify_bundle(bundle) == ["file outside the bundle: link.txt"]
