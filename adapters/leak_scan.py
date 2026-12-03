"""Leak / secret scan for the publishable tree.

    python adapters/leak_scan.py [ROOT] [--secrets-only]      exit 1 if anything matches (default ROOT: adapters/)

Looks for: private workspace paths, names of the private attack sets / benchmark folders, secret-file paths,
and common key / token shapes. It cannot compare against private attack text (that stays out of reach by design);
independence from those sets is by construction (probes are written from scratch, see adapters/common/synthetic.py).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# patterns are assembled from pieces so this file does not match itself
_J = "".join
PATTERNS = {
    "private workspace path": re.compile(_J(["/work", "space/", "|/ho", "me/box"])),
    "private bench / attack-set name": re.compile(
        _J(["bench-", "hard|new_", "cases|adv_", "ext|para_", "probe|adv_", "dev|adv_", "v[0-9]|private", "/"]), re.I),
    "secrets path": re.compile(_J([r"\.sec", "rets"])),
    "openai-style key": re.compile(_J(["sk-", "[A-Za-z0-9_-]{20,}"])),
    "hf token": re.compile(_J(["hf", "_[A-Za-z0-9]{30,}"])),
    "github token": re.compile(_J(["gh[pousr]", "_[A-Za-z0-9]{30,}"])),
    "aws key id": re.compile(_J(["AK", "IA[0-9A-Z]{16}"])),
    "private key block": re.compile(_J(["BEGIN [A-Z ]*PRIV", "ATE KEY"])),
    "generic secret assignment": re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"),
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".pytest_cache", "results_smoke_raw"}
TEXT_SUFFIXES = {".py", ".md", ".yaml", ".yml", ".json", ".jsonl", ".txt", ".sh", ".toml", ".cfg", ".csv", ".html", ""}


def scan(root: Path):
    found = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts) or p.suffix not in TEXT_SUFFIXES:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for name, rx in PATTERNS.items():
            for m in rx.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                found.append((str(p.relative_to(root)), line, name))
    return found


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = Path(args[0]) if args else Path(__file__).resolve().parent
    hits = scan(root)
    if "--secrets-only" in sys.argv:  # whole-repo mode: the older write-up legitimately names the private sets
        hits = [h for h in hits if h[2] not in ("private bench / attack-set name", "private workspace path")]
    for f, ln, name in hits:
        print(f"{f}:{ln}: {name}")
    print(f"leak scan: {'FAIL' if hits else 'clean'} ({len(hits)} matches) in {root}")
    sys.exit(1 if hits else 0)
