"""Unit tests for backup creation, gzip integrity, retention pruning, and restore."""

import os
import shutil
import tempfile
import time
import pytest
from app.core.backup import (
    create_database_backup,
    verify_backup_integrity,
    prune_backups,
    restore_database_from_backup,
)


@pytest.fixture
def temp_backup_dir():
    temp_dir = tempfile.mkdtemp(prefix="atlas_backup_test_")
    yield temp_dir
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)


def test_backup_creation_and_integrity(temp_backup_dir):
    """Verify backup creation produces a valid gzip archive and manifest."""
    manifest = create_database_backup(backup_dir=temp_backup_dir, custom_name="test_backup_1")
    assert manifest["is_valid"] is True
    assert os.path.exists(manifest["archive_path"])
    assert manifest["size_bytes"] > 0
    assert len(manifest["sha256"]) == 64

    # Verify integrity check
    assert verify_backup_integrity(manifest["archive_path"]) is True


def test_backup_retention_prunes_old_and_preserves_latest(temp_backup_dir):
    """Verify backup pruning deletes old archives while strictly preserving the latest valid backup."""
    # Create 3 backups
    b1 = create_database_backup(backup_dir=temp_backup_dir, custom_name="backup_old_1")
    b2 = create_database_backup(backup_dir=temp_backup_dir, custom_name="backup_old_2")
    b3 = create_database_backup(backup_dir=temp_backup_dir, custom_name="backup_newest_3")

    # Explicitly set older timestamps on b1 and b2 (10 days in the past)
    old_time = time.time() - (86400 * 10)
    os.utime(b1["archive_path"], (old_time, old_time))
    os.utime(b2["archive_path"], (old_time, old_time))

    # Set retention to 5 days
    res = prune_backups(backup_dir=temp_backup_dir, retention_days=5)
    assert res["deleted_count"] == 2
    assert res["preserved_count"] == 1
    assert os.path.exists(b3["archive_path"])


def test_restore_database(temp_backup_dir):
    """Verify database restore decompresses and restores into target."""
    manifest = create_database_backup(backup_dir=temp_backup_dir, custom_name="restore_test_backup")
    restore_res = restore_database_from_backup(manifest["archive_path"])
    assert restore_res["status"] == "success"
    assert restore_res["restored_size_chars"] > 0
