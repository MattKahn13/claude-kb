"""UserPromptSubmit hook: surface KB entries based on keyword triggers.

Wire into settings.json under hooks.UserPromptSubmit. Set CLAUDE_KB_ROOT.
Requires PyYAML: pip install pyyaml

Registry schema (triggers/registry.yaml):
  triggers:
    - id: writing-email
      when:
        - keyword: "email"
      loads:
        - style/email/INDEX.md
"""
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("UserPromptSubmit-router: PyYAML not installed; skipping.", file=sys.stderr)
    sys.exit(0)

ROOT = Path(os.environ.get("CLAUDE_KB_ROOT", "")).expanduser()

def main() -> int:
    if not ROOT or not ROOT.exists():
        return 0
    registry_path = ROOT / "triggers" / "registry.yaml"
    if not registry_path.exists():
        return 0
    prompt = sys.stdin.read().lower()
    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
    triggers = registry.get("triggers", []) or []
    surfaced = set()
    for t in triggers:
        for cond in t.get("when", []) or []:
            kw = cond.get("keyword")
            if kw and kw.lower() in prompt:
                for entry in t.get("loads", []) or []:
                    surfaced.add(entry)
                break
    chunks = []
    for entry in sorted(surfaced):
        p = ROOT / entry
        if p.is_file():
            chunks.append(f"=== {entry} ===\n{p.read_text(encoding='utf-8')}")
    if chunks:
        print("\n\n".join(chunks))
    return 0

if __name__ == "__main__":
    sys.exit(main())
