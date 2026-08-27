"""Tests verifying release artifact packaging and strict hygiene exclusion rules."""

import os
import zipfile
import pytest
from scripts.build_release_package import build_release_bundle, is_excluded


def test_exclusion_rule_logic():
    """Validates that sensitive file patterns are properly flagged by is_excluded."""
    assert is_excluded("/path/to/.env") is True
    assert is_excluded("/path/to/.env.production") is True
    assert is_excluded("/path/to/.env.example") is False
    assert is_excluded("/path/to/.env.production.example") is False
    assert is_excluded("/path/to/node_modules/package") is True
    assert is_excluded("/path/to/__pycache__/module.pyc") is True
    assert is_excluded("/path/to/data.sqlite3") is True


def test_build_release_package_execution():
    """Validates building of release package and verifies archive contents."""
    zip_path, digest = build_release_bundle()

    assert os.path.exists(zip_path), "Release archive must exist"
    assert len(digest) == 64, "SHA-256 digest must be valid hex"

    # Inspect zip contents
    with zipfile.ZipFile(zip_path, "r") as zf:
        namelist = zf.namelist()

        # Check required files present
        assert any("backend/app/main.py" in n for n in namelist)
        assert any("start.bat" in n for n in namelist)
        assert any("stop.bat" in n for n in namelist)
        assert any("CHANGELOG.md" in n for n in namelist)
        assert any("README.md" in n for n in namelist)

        # Check strictly excluded items are absent
        for name in namelist:
            assert "node_modules" not in name, f"node_modules found in release zip: {name}"
            assert "__pycache__" not in name, f"__pycache__ found in release zip: {name}"
            assert not (name.endswith(".env") or ".env.local" in name), f"Secret file in zip: {name}"
