"""Standalone CLI script to execute routine operational maintenance."""

import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.session import SessionLocal
from app.core.maintenance import run_system_maintenance


def main():
    print("=== ATLAS System Maintenance Execution ===")
    if SessionLocal is None:
        print("[ERROR] Database session not configured.")
        sys.exit(1)

    db = SessionLocal()
    try:
        results = run_system_maintenance(db)
        print(f"[OK] Maintenance completed in {results['duration_ms']}ms.")
        print(f"     - Expired Tokens Pruned: {results['tokens_pruned']}")
        print(f"     - Expired Reviews Marked: {results['reviews_expired']}")
        print(f"     - Expired Reservations: {results['reservations_expired']}")
        print(f"     - Backups Pruned: {results['backups_pruned']} (Preserved: {results['backups_preserved']})")
    except Exception as e:
        print(f"[WARNING] Database unreachable or maintenance failed: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
