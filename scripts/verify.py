"""Banned-string + frontmatter sanity scan. Run before any commit on KB content."""
import re
import sys
from pathlib import Path

BANNED = [
    r"\bMatt\b", r"\bKahn\b", r"\bCornell\b", r"GSE LLC", r"\bParcelle\b",
    r"\bEnvi\b", r"Andrew Marous", r"Bob Upham", r"Bob Ottum", r"\bLaszlo\b",
    r"\bHarald\b", r"\bLauren\b", r"\bA&L\b", r"mjk366", r"MattKahn13",
    r"parcelle-agency-kb", r"\benvi-kb\b", r"\bmatt-kb\b", r"andrewmarous",
]
ALLOWLIST_PATHS = {"scripts/verify.py", "LICENSE", "CONTRIBUTING.md"}

def scan(root: Path) -> int:
    fails = 0
    for p in root.rglob("*"):
        if not p.is_file(): continue
        if p.suffix not in {".md", ".py", ".yaml", ".yml", ".txt", ""}: continue
        rel = p.relative_to(root).as_posix()
        if rel in ALLOWLIST_PATHS: continue
        if ".git" in p.parts: continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for pat in BANNED:
            for m in re.finditer(pat, text, re.IGNORECASE):
                line = text[:m.start()].count("\n") + 1
                print(f"BANNED {rel}:{line}: {m.group()!r}")
                fails += 1
        if "—" in text:
            idx = text.index("—")
            line = text[:idx].count("\n") + 1
            print(f"EM-DASH {rel}:{line}")
            fails += 1
    return fails

if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    fails = scan(root)
    if fails:
        print(f"\n{fails} issues found.")
        sys.exit(1)
    print("Clean.")
