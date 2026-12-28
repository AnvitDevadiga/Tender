"""Damaged evidence bundles are reported as problems, never as crashes."""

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


@pytest.mark.parametrize("digest", [b"", b"\xff"])
def test_unreadable_digest_is_reported(bundle: Path, digest: bytes) -> None:
    (bundle / "manifest.sha256").write_bytes(digest)
    assert verify_bundle(bundle) == ["manifest digest does not match manifest.json"]


@pytest.mark.parametrize("payload", [b"{bad", b"\xff\xfe\x00"])
def test_manifest_that_is_not_json_is_reported(bundle: Path, payload: bytes) -> None:
    write_manifest(bundle, payload)
    assert verify_bundle(bundle) == ["manifest.json is not valid JSON"]


@pytest.mark.parametrize("manifest", [[], {}, {"files": None}, {"files": ["report.json"]}])
def test_manifest_without_a_file_list_is_reported(bundle: Path, manifest: Any) -> None:
    write_manifest(bundle, json.dumps(manifest).encode())
    assert verify_bundle(bundle) == ["manifest.json does not list the bundle files"]
