import os
import re
import sys
from typing import List, Tuple, Dict, Any

SECRET_REGEXES: List[Tuple[str, re.Pattern]] = [
    ("OpenAI API Key", re.compile(r"sk-[A-Za-z0-9_-]{32,}")),
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub Token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{36,}")),
    ("Slack Token", re.compile(r"xox[baprs]-[0-9]{10,}-[0-9]{10,}-[A-Za-z0-9]{24,}")),
    ("RSA/EC Private Key", re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----")),
]

IGNORED_DIRS = {".git", "node_modules", "dist", ".venv", "venv", "__pycache__", ".pytest_cache", "build", "tests"}
IGNORED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".ico", ".pdf", ".pyc", ".gz", ".map"}


def scan_repository_for_secrets(root_dir: str) -> List[Dict[str, Any]]:
    """Scans all text files in root_dir for sensitive credentials."""
    findings = []

    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in IGNORED_EXTENSIONS:
                continue

            filepath = os.path.join(root, file)
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    for line_num, line in enumerate(f, start=1):
                        for secret_type, regex in SECRET_REGEXES:
                            if regex.search(line):
                                findings.append({
                                    "file": os.path.relpath(filepath, root_dir),
                                    "line": line_num,
                                    "secret_type": secret_type,
                                })
            except Exception:
                pass

    return findings


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    print(f"=== Running Secret Scanner across {root} ===")

    findings = scan_repository_for_secrets(root)
    if findings:
        print(f"[ALERT] {len(findings)} potential secret(s) detected:")
        for item in findings:
            print(f"  - {item['file']}:{item['line']} -> {item['secret_type']}")
        sys.exit(1)
    else:
        print("[OK] Secret scan clean. Zero unredacted credentials detected.")
        sys.exit(0)


if __name__ == "__main__":
    from typing import Dict, Any
    main()
