import os
import re
import sys
from typing import List, Tuple, Dict, Any

# High-precision patterns with boundary markers to prevent false positives on anchor tags (e.g. task-center)
SECRET_REGEXES: List[Tuple[str, re.Pattern]] = [
    ("OpenAI API Key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("Google AI API Key", re.compile(r"\bAIzaSy[A-Za-z0-9_-]{33}\b")),
    ("Anthropic API Key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{32,}\b")),
    ("Groq API Key", re.compile(r"\bgsk_[A-Za-z0-9]{48,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("AWS Secret Key", re.compile(r"(?i)aws_secret_access_key\s*=\s*[\"']?[A-Za-z0-9/+=]{40}[\"']?")),
    ("GitHub Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{36,}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[0-9]{10,}-[0-9]{10,}-[A-Za-z0-9]{24,}\b")),
    ("Stripe Secret Key", re.compile(r"\b[rs]k_live_[0-9a-zA-Z]{24,}\b")),
    ("HuggingFace Token", re.compile(r"\bhf_[A-Za-z0-9]{34,}\b")),
    ("RSA/EC/SSH Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]

# Standard safe test fixtures and documentation placeholders
SAFE_DUMMY_PATTERNS = [
    "mock-", "test-", "example", "your_", "your-", "dummy", "xxxx", "000000",
    "placeholder", "AIzaSyYourGemini", "gsk_YourGroq", "sk-ant-api03-dummy", "AQ.Ab8RN"
]

IGNORED_DIRS = {
    ".git", "node_modules", "dist", ".venv", "venv", "__pycache__",
    ".pytest_cache", "build", "tests", "release"
}
IGNORED_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".webp", ".ico", ".pdf", ".pyc", ".gz",
    ".map", ".db", ".sqlite", ".sqlite3"
}
IGNORED_FILES = {".gitignore"}


def scan_repository_for_secrets(root_dir: str) -> Dict[str, Any]:
    """Scans all files in root_dir for sensitive credentials and sensitive secret files."""
    findings: List[Dict[str, Any]] = []
    sensitive_files: List[str] = []

    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        for file in files:
            filepath = os.path.join(root, file)
            rel_path = os.path.relpath(filepath, root_dir)

            # 1. Check for sensitive secret file types that must not exist in clean repos
            lower_file = file.lower()
            if lower_file in [".env", "id_rsa", "id_dsa", "id_ed25519", "private.key", "server.key"] or \
               lower_file.endswith((".pem", ".key", ".p12", ".pfx", ".crt", ".cer", ".keystore")):
                if not lower_file.endswith(".example") and not lower_file.endswith(".template") and not lower_file.endswith(".sample"):
                    sensitive_files.append(rel_path)

            ext = os.path.splitext(file)[1].lower()
            if ext in IGNORED_EXTENSIONS or file in IGNORED_FILES:
                continue

            # 2. Check file contents against regex patterns
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    for line_num, line in enumerate(f, start=1):
                        for secret_type, regex in SECRET_REGEXES:
                            matches = regex.findall(line)
                            for match in matches:
                                if any(dummy.lower() in match.lower() for dummy in SAFE_DUMMY_PATTERNS):
                                    continue
                                findings.append({
                                    "file": rel_path,
                                    "line": line_num,
                                    "secret_type": secret_type,
                                    "snippet": match[:6] + "..." + match[-4:] if len(match) > 10 else match,
                                })
            except Exception:
                pass

    return {
        "findings": findings,
        "sensitive_files": sensitive_files,
    }


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    print(f"=== Scanning ATLAS Workspace for Secrets: {root} ===\n")

    results = scan_repository_for_secrets(root)
    findings = results["findings"]
    sensitive_files = results["sensitive_files"]

    has_error = False

    if sensitive_files:
        has_error = True
        print(f"[ALERT] {len(sensitive_files)} sensitive file(s) found on disk:")
        for sf in sensitive_files:
            print(f"  - {sf}")

    if findings:
        has_error = True
        print(f"\n[ALERT] {len(findings)} unredacted secret credential(s) detected in source code:")
        for item in findings:
            print(f"  - {item['file']}:{item['line']} -> {item['secret_type']} ({item['snippet']})")

    if not has_error:
        print("[OK] Secret scan clean: 0 sensitive credential files and 0 live API secrets detected.")
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
