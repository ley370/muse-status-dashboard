#!/usr/bin/env python3
"""公开推送前的只读隐私扫描。

用法: python3 privacy_scan.py <目录> [--extra-keywords 词1,词2]
查: 私有网段 IP、邮箱、常见凭据模式、内网域名后缀、自定义关键词。
命中即退出码 1 并逐行报告; 无命中退出码 0。
占位符 (example.com / 192.0.2.x 等文档保留地址) 自动放行。
扫描只能查模式, 发布前仍须人工通读。
"""
import re
import sys
from pathlib import Path

PATTERNS = [
    ("私有网段IP", re.compile(r"\b(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b")),
    ("邮箱", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")),
    ("凭据模式", re.compile(r"(?i)(api[_-]?key|secret|token|password|passwd)\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
    ("令牌前缀", re.compile(r"\b(?:ghp|gho|github_pat|sk|AKIA)[-_A-Za-z0-9]{16,}\b")),
    ("内网域名", re.compile(r"(?<!Path)\b[\w-]+\.(?:local|lan|internal)\b|\b[\w-]+\.ddns\.[\w.]+\b")),
    ("私钥头", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]
ALLOW = re.compile(r"example\.(?:com|org|net)|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|user@example")
SKIP_DIRS = {".git", "__pycache__", "node_modules"}
TEXT_SUFFIX = {".md", ".txt", ".py", ".sh", ".ps1", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ""}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1])
    extra = []
    if "--extra-keywords" in sys.argv:
        raw = sys.argv[sys.argv.index("--extra-keywords") + 1]
        extra = [w for w in raw.split(",") if w.strip()]
    hits = 0
    scanned = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(p in SKIP_DIRS for p in path.parts):
            continue
        if path.suffix.lower() not in TEXT_SUFFIX:
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="strict").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        for i, line in enumerate(lines, 1):
            if ALLOW.search(line):
                continue
            for name, pat in PATTERNS:
                if pat.search(line):
                    print(f"[命中:{name}] {path.relative_to(root)}:{i}: {line.strip()[:160]}")
                    hits += 1
            for word in extra:
                if word in line:
                    print(f"[命中:关键词:{word}] {path.relative_to(root)}:{i}: {line.strip()[:160]}")
                    hits += 1
    print(f"扫描文件 {scanned} 个, 命中 {hits} 处")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
