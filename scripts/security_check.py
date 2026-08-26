"""Fail when publication candidates appear to contain credentials or tokens."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".venv", "work", "__pycache__", ".pytest_cache"}
SKIP_FILES = {".env"}
PATTERNS = {
    "Google OAuth client secret": re.compile(r"GOCSPX-[A-Za-z0-9_-]{10,}"),
    "Google OAuth client ID": re.compile(r"\b\d{6,}-[a-z0-9]+\.apps\.googleusercontent\.com\b"),
    "Google refresh token": re.compile(r'"refresh_token"\s*:\s*"[^"\s]+"'),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "macOS local user path": re.compile("/" + r"Users/[^/\s]+/"),
    "Linux local user path": re.compile("/" + r"home/[^/\s]+/"),
    "Windows local user path": re.compile(r"[A-Za-z]:\\" + r"Users\\[^\\\s]+\\"),
}

findings: list[tuple[Path, str]] = []
for path in ROOT.rglob("*"):
    if not path.is_file() or path.name in SKIP_FILES or any(part in SKIP_DIRS for part in path.parts):
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    if path.name == ".env.example":
        continue
    for label, pattern in PATTERNS.items():
        if pattern.search(text):
            findings.append((path.relative_to(ROOT), label))

if findings:
    for path, label in findings:
        print(f"BLOCKED: {path} may contain a {label}")
    sys.exit(1)
print("Security check passed: no credential patterns found in publication candidates.")
