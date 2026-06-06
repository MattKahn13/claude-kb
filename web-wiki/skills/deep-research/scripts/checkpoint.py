import json
import argparse
import os
from datetime import datetime

DEFAULT_CHECKPOINT = "research_checkpoint.json"

def save_checkpoint(data, path=None):
    path = path or DEFAULT_CHECKPOINT
    data["_meta"] = {
        "saved_at": datetime.now().isoformat(),
        "version": "1.0"
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Checkpoint saved: {path}")

def load_checkpoint(path=None):
    path = path or DEFAULT_CHECKPOINT
    if not os.path.exists(path):
        print(f"No checkpoint found: {path}")
        return None
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"Checkpoint loaded: {path} ({data.get('_meta', {}).get('saved_at', 'unknown')})")
    return data

def show_checkpoint(path=None):
    data = load_checkpoint(path)
    if not data:
        return
    print("\n=== Checkpoint Summary ===")
    print(f"Total records: {len(data.get('records', {}))}")
    print(f"Rounds completed: {data.get('round', 0)}")
    print(f"Queries used: {len(data.get('queries_used', []))}")
    print(f"URLs visited: {len(data.get('urls_visited', []))}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Manage research checkpoints")
    parser.add_argument("--save", nargs="+", help="Save key=value pairs")
    parser.add_argument("--load", action="store_true", help="Load checkpoint")
    parser.add_argument("--show", action="store_true", help="Show checkpoint summary")
    parser.add_argument("--path", help="Checkpoint file path")
    args = parser.parse_args()

    if args.save:
        data = {}
        for item in args.save:
            if "=" in item:
                k, v = item.split("=", 1)
                data[k] = v
        save_checkpoint(data, args.path)
    elif args.load:
        load_checkpoint(args.path)
    elif args.show:
        show_checkpoint(args.path)
    else:
        parser.print_help()
