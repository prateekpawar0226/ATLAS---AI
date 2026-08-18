"""Storage and disk health monitoring for local and production deployment."""

import os
import shutil
from typing import Dict, Any
from app.core.config import settings


def get_directory_size_bytes(path: str) -> int:
    """Calculates total size of files inside a directory."""
    if not os.path.exists(path):
        return 0
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            fp = os.path.join(root, f)
            try:
                total += os.path.getsize(fp)
            except OSError:
                pass
    return total


def get_storage_health() -> Dict[str, Any]:
    """Inspects storage paths, disk capacity, and warning thresholds."""
    # Ensure storage paths exist
    os.makedirs(settings.STORAGE_DIR, exist_ok=True)
    os.makedirs(settings.BACKUP_DIR, exist_ok=True)

    try:
        total, used, free = shutil.disk_usage(os.path.abspath(settings.STORAGE_DIR))
        used_pct = round((used / total) * 100.0, 2) if total > 0 else 0.0

        status = "healthy"
        if used_pct >= settings.STORAGE_WARNING_THRESHOLD_PERCENT:
            status = "warning"
        if used_pct >= 95.0:
            status = "critical"

        return {
            "status": status,
            "disk_total_bytes": total,
            "disk_used_bytes": used,
            "disk_free_bytes": free,
            "disk_used_percent": used_pct,
            "uploads_size_bytes": get_directory_size_bytes(settings.STORAGE_DIR),
            "backups_size_bytes": get_directory_size_bytes(settings.BACKUP_DIR),
            "uploads_path": settings.STORAGE_DIR,
            "backups_path": settings.BACKUP_DIR,
        }
    except Exception as e:
        return {
            "status": "unknown",
            "error": str(e),
        }
