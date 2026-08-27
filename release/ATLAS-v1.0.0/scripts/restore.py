"""Standalone CLI script to restore database from backup archive."""

import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.core.backup import restore_database_from_backup, verify_backup_integrity


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/restore.py <path_to_backup.sql.gz>")
        sys.exit(1)

    backup_path = sys.argv[1]
    print(f"=== Restoring Database from {backup_path} ===")

    if not verify_backup_integrity(backup_path):
        print(f"[ERROR] Backup archive {backup_path} is invalid or corrupted.")
        sys.exit(1)

    res = restore_database_from_backup(backup_path)
    print(f"[OK] Restore completed successfully: {res['archive_path']}")


if __name__ == "__main__":
    main()
