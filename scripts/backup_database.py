"""PostgreSQL Database Backup CLI Script."""

import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.core.backup import create_database_backup, prune_backups, verify_backup_integrity


def main():
    print("=== ATLAS Database Backup Runner ===")
    manifest = create_database_backup()
    archive_path = manifest["archive_path"]
    print(f"[OK] Database backup written to: {archive_path}")
    print(f"     Size: {manifest['size_bytes']} bytes")
    print(f"     SHA-256 Digest: {manifest['sha256']}")

    is_valid = verify_backup_integrity(archive_path)
    print(f"[OK] Integrity Verification: {'PASSED' if is_valid else 'FAILED'}")

    print("\n=== Backup Retention Pruning ===")
    prune_res = prune_backups()
    print(f"[OK] Pruned: {prune_res['deleted_count']} archives | Preserved: {prune_res['preserved_count']} archives")


if __name__ == "__main__":
    main()
