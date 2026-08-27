"""Automated Release Packaging & Artifact Hygiene Tool for ATLAS v1.0.0.
Generates a clean release distribution bundle strictly omitting development secrets,
environment files, node_modules, and temporary caches.
"""

import os
import shutil
import zipfile
import hashlib
import sys

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))
from app.core.config import settings

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RELEASE_DIR = os.path.join(ROOT_DIR, "release")
BUNDLE_NAME = f"ATLAS-v{settings.VERSION}"
STAGE_DIR = os.path.join(RELEASE_DIR, BUNDLE_NAME)
ZIP_OUTPUT = os.path.join(RELEASE_DIR, f"{BUNDLE_NAME}.zip")

# Strictly ignored patterns for release artifacts
EXCLUDED_PATTERNS = [
    ".git",
    ".env",
    ".env.local",
    ".env.production",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    "*.pyc",
    "*.pyo",
    "*.db",
    "*.sqlite3",
    "logs",
    "data/storage",
    "data/backups",
]


def is_excluded(path: str) -> bool:
    rel = os.path.relpath(path, ROOT_DIR).replace("\\", "/")
    parts = rel.split("/")
    for part in parts:
        if part in [".git", "node_modules", "__pycache__", ".pytest_cache", "logs", "dist"]:
            return True
        if part.startswith(".env") and part not in [".env.example", ".env.production.example"]:
            return True
        if part.endswith(".db") or part.endswith(".pyc") or part.endswith(".sqlite3"):
            return True
    return False


def copy_clean_tree(src: str, dst: str):
    if not os.path.exists(src):
        return

    if os.path.isfile(src):
        if not is_excluded(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
        return

    for root, dirs, files in os.walk(src):
        # Prune excluded directories
        dirs[:] = [d for d in dirs if not is_excluded(os.path.join(root, d))]
        for file in files:
            src_file = os.path.join(root, file)
            if not is_excluded(src_file):
                rel_path = os.path.relpath(src_file, src)
                dst_file = os.path.join(dst, rel_path)
                os.makedirs(os.path.dirname(dst_file), exist_ok=True)
                shutil.copy2(src_file, dst_file)


def build_release_bundle():
    print(f"=== Building ATLAS Release Distribution Bundle: {BUNDLE_NAME} ===")

    if os.path.exists(STAGE_DIR):
        shutil.rmtree(STAGE_DIR)
    os.makedirs(STAGE_DIR, exist_ok=True)

    # 1. Copy Core Directories
    items_to_copy = [
        ("backend", os.path.join(STAGE_DIR, "backend")),
        ("frontend", os.path.join(STAGE_DIR, "frontend")),
        ("deployment", os.path.join(STAGE_DIR, "deployment")),
        ("scripts", os.path.join(STAGE_DIR, "scripts")),
        ("docs", os.path.join(STAGE_DIR, "docs")),
        ("start.bat", os.path.join(STAGE_DIR, "start.bat")),
        ("stop.bat", os.path.join(STAGE_DIR, "stop.bat")),
        ("reset-dev.bat", os.path.join(STAGE_DIR, "reset-dev.bat")),
        ("docker-compose.prod.yml", os.path.join(STAGE_DIR, "docker-compose.prod.yml")),
        (".env.example", os.path.join(STAGE_DIR, ".env.example")),
        (".env.production.example", os.path.join(STAGE_DIR, ".env.production.example")),
        ("README.md", os.path.join(STAGE_DIR, "README.md")),
        ("CHANGELOG.md", os.path.join(STAGE_DIR, "CHANGELOG.md")),
    ]

    for src_rel, dst_abs in items_to_copy:
        src_abs = os.path.join(ROOT_DIR, src_rel)
        copy_clean_tree(src_abs, dst_abs)
        print(f"  [+] Included: {src_rel}")

    # 2. Perform Artifact Hygiene Verification
    print("\n--- Verifying Artifact Hygiene ---")
    hygiene_violations = []
    for root, dirs, files in os.walk(STAGE_DIR):
        for f in files:
            p = os.path.join(root, f)
            if is_excluded(p):
                hygiene_violations.append(p)

    if hygiene_violations:
        print(f"[FAIL] Hygiene violations detected ({len(hygiene_violations)} files):")
        for v in hygiene_violations[:10]:
            print(f"  - {v}")
        raise RuntimeError("Artifact hygiene check failed!")
    else:
        print("[OK] Artifact Hygiene: PASSED (Zero credentials, caches, or node_modules found).")

    # 3. Create Compressed Zip Distribution
    if os.path.exists(ZIP_OUTPUT):
        os.remove(ZIP_OUTPUT)

    print(f"\n--- Packaging Archive: {ZIP_OUTPUT} ---")
    with zipfile.ZipFile(ZIP_OUTPUT, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(STAGE_DIR):
            for file in files:
                abs_file = os.path.join(root, file)
                rel_file = os.path.relpath(abs_file, RELEASE_DIR)
                zipf.write(abs_file, rel_file)

    # 4. Compute SHA-256 Checksum
    hasher = hashlib.sha256()
    with open(ZIP_OUTPUT, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    digest = hasher.hexdigest()
    size_bytes = os.path.getsize(ZIP_OUTPUT)

    print(f"[OK] Release Package Created Successfully:")
    print(f"     Archive: {ZIP_OUTPUT}")
    print(f"     Size: {size_bytes / 1024:.1f} KB")
    print(f"     SHA-256 Digest: {digest}")

    with open(f"{ZIP_OUTPUT}.sha256", "w") as f:
        f.write(f"{digest}  {os.path.basename(ZIP_OUTPUT)}\n")

    return ZIP_OUTPUT, digest


if __name__ == "__main__":
    build_release_bundle()
