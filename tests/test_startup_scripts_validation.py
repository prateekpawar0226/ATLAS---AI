"""Tests verifying static structure and security of Windows startup and lifecycle scripts."""

import os
import re
import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def test_scripts_existence():
    """Validates that all mandatory Windows lifecycle batch files exist at the repo root."""
    start_bat = os.path.join(ROOT_DIR, "start.bat")
    stop_bat = os.path.join(ROOT_DIR, "stop.bat")
    reset_bat = os.path.join(ROOT_DIR, "reset-dev.bat")

    assert os.path.exists(start_bat), "start.bat must exist in repository root"
    assert os.path.exists(stop_bat), "stop.bat must exist in repository root"
    assert os.path.exists(reset_bat), "reset-dev.bat must exist in repository root"


def test_start_script_structure():
    """Validates start.bat path resolution, prerequisite detection, and health checks."""
    start_bat = os.path.join(ROOT_DIR, "start.bat")
    with open(start_bat, "r", encoding="utf-8") as f:
        content = f.read()

    assert "%~dp0" in content, "start.bat must resolve root directory via %~dp0"
    assert "python --version" in content, "start.bat must check Python prerequisite"
    assert "node --version" in content, "start.bat must check Node.js prerequisite"
    assert "health" in content, "start.bat must probe health readiness before opening browser"
    assert "logs\\startup" in content, "start.bat must log to logs/startup directory"


def test_stop_script_safety():
    """Validates stop.bat terminates services without destructive data volume deletion."""
    stop_bat = os.path.join(ROOT_DIR, "stop.bat")
    with open(stop_bat, "r", encoding="utf-8") as f:
        content = f.read()

    assert "%~dp0" in content, "stop.bat must resolve root directory via %~dp0"
    assert "docker compose down -v" not in content, "stop.bat must NOT delete volumes by default"


def test_reset_dev_script_safeguards():
    """Validates reset-dev.bat contains explicit development-only confirmation prompts."""
    reset_bat = os.path.join(ROOT_DIR, "reset-dev.bat")
    with open(reset_bat, "r", encoding="utf-8") as f:
        content = f.read()

    assert "WARNING" in content or "DESTRUCTIVE" in content
    assert "Are you sure" in content or "set /p" in content
    assert "seed_beta.py" in content


def test_no_hardcoded_secrets_in_batch_scripts():
    """Validates that no credentials, JWTs, or API keys are hardcoded in batch scripts."""
    scripts = ["start.bat", "stop.bat", "reset-dev.bat"]
    secret_patterns = [
        re.compile(r"sk-[a-zA-Z0-9]{20,}"),
        re.compile(r"AKIA[0-9A-Z]{16}"),
        re.compile(r"Bearer\s+[a-zA-Z0-9_\-\.]{20,}"),
    ]

    for script_name in scripts:
        script_path = os.path.join(ROOT_DIR, script_name)
        with open(script_path, "r", encoding="utf-8") as f:
            content = f.read()
        for pattern in secret_patterns:
            assert not pattern.search(content), f"Found potential secret pattern in {script_name}"
