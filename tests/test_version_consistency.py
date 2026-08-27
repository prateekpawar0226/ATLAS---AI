"""Tests verifying single source of version truth across ATLAS v1.0.0."""

import json
import os
import pytest
from app.core.config import settings
from app.release.engine import release_gate_engine


def test_version_constants():
    """Validates that settings and release engine share the exact 1.0.0 version string."""
    assert settings.VERSION == "1.0.0"
    assert getattr(settings, "RELEASE_CANDIDATE", "") == "1.0.0-rc.1"


def test_frontend_package_version():
    """Validates frontend package.json version matches backend version."""
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    package_json_path = os.path.join(root_dir, "frontend", "package.json")

    assert os.path.exists(package_json_path), "frontend/package.json must exist"
    with open(package_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data.get("version") == "1.0.0", f"Expected frontend version 1.0.0, got {data.get('version')}"


def test_release_scorecard_version_metadata():
    """Validates that the release scorecard reports version 1.0.0."""
    scorecard = release_gate_engine.evaluate_all()
    assert scorecard.version == "1.0.0"
    assert scorecard.release_candidate == "1.0.0-rc.1"
