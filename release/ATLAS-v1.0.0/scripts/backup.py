"""Standalone CLI script to execute automated database backup and retention pruning."""

import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.core.backup import create_database_backup, prune_backups


def main():
    print("=== ATLAS Database Backup Execution ===")
    manifest = create_database_backup()
    print(f"[OK] Backup created successfully: {manifest['archive_path']}")
    print(f"     Size: {manifest['size_bytes']} bytes | SHA-256: {manifest['sha256']}")

    print("\n=== Pruning Old Backups ===")
    prune_res = prune_backups()
    print(f"[OK] Pruning complete. Deleted: {prune_res['deleted_count']} | Preserved: {prune_res['preserved_count']}")


if __name__ == "__main__":
    main()
