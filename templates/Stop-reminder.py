"""Stop hook: remind Claude to capture lessons before the session ends."""
import os
import sys

if os.environ.get("CLAUDE_KB_ROOT"):
    print("Stop check: any new patterns this session worth capturing via /lesson?")
sys.exit(0)
