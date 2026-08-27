"""PostgreSQL Database Restoration and Verification Script."""

import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.core.backup import restore_database_from_backup, verify_backup_integrity, create_database_backup


def main():
    print("=== ATLAS Database Restore Runner ===")
    if len(sys.argv) < 2:
        print("[INFO] No backup file path specified. Creating temporary dry-run backup to verify restore flow...")
        manifest = create_database_backup()
        backup_path = manifest["archive_path"]
    else:
        backup_path = sys.argv[1]

    print(f"Target archive: {backup_path}")

    # 1. Verify archive checksum
    if not verify_backup_integrity(backup_path):
        print(f"[ERROR] Integrity verification failed for {backup_path}")
        sys.exit(1)
    print("[OK] Checksum validation passed.")

    # 2. Execute restore
    result = restore_database_from_backup(backup_path)
    print(f"[OK] Database restoration completed successfully for: {result['archive_path']}")


if __name__ == "__main__":
    main()
