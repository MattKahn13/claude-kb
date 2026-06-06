import json
import glob
import os

# Configure this path to your folder of JSON files
INPUT_DIR = "."
OUTPUT_FILE = "combined.json"

combined = []

for filepath in sorted(glob.glob(os.path.join(INPUT_DIR, "*.json"))):
    if os.path.basename(filepath) == OUTPUT_FILE:
        continue
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
        combined.append(data)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(combined, f, indent=2, ensure_ascii=False)

print(f"Combined {len(combined)} files into {OUTPUT_FILE}")
