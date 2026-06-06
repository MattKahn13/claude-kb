"""SessionStart hook: surface KB manifest + anti-patterns to Claude.

Wire into settings.json under hooks.SessionStart. Set CLAUDE_KB_ROOT to your
KB's local clone path (e.g., C:/Users/<you>/claude-kb).
"""
import os
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_KB_ROOT", "")).expanduser()

def main() -> int:
    if not ROOT or not ROOT.exists():
        return 0
    chunks = []
    manifest = ROOT / "manifest" / "INDEX.md"
    if manifest.exists():
        chunks.append(f"=== {manifest.relative_to(ROOT)} ===\n{manifest.read_text(encoding='utf-8')}")
    anti_dir = ROOT / "anti-patterns"
    if anti_dir.is_dir():
        for p in sorted(anti_dir.rglob("*.md")):
            chunks.append(f"=== {p.relative_to(ROOT)} ===\n{p.read_text(encoding='utf-8')}")
    if chunks:
        print("\n\n".join(chunks))
    return 0

if __name__ == "__main__":
    sys.exit(main())
