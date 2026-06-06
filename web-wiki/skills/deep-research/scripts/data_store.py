#!/usr/bin/env python3
"""
data_store.py
-----------
Manages local research artifacts:
  - cache/     raw scraped page text (keyed by URL hash)
  - rounds/    per-round CSV snapshots
  - research_data.json  full fact + source database

Usage:
    store = DataStore("my_research")
    store.cache_page(url, text)
    page = store.get_cached_page(url)
    store.save_round_csv(round_num, all_facts)
    store.save_database(state)
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
from datetime import datetime
from typing import Optional


class DataStore:
    """Manages all local research artefacts."""

    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self.cache_dir = os.path.join(output_dir, "cache")
        self.rounds_dir = os.path.join(output_dir, "rounds")
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs(self.rounds_dir, exist_ok=True)
        self.data_path = os.path.join(output_dir, "research_data.json")

    @staticmethod
    def _url_hash(url: str) -> str:
        """Generate short hash for URL filename."""
        return hashlib.sha256(url.encode()).hexdigest()[:16]

    def cache_page(self, url: str, text: str) -> None:
        """Save raw page text to cache."""
        path = os.path.join(self.cache_dir, self._url_hash(url) + ".txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"URL: {url}\nCAPTURED: {datetime.now().isoformat()}\n\n{text}")

    def get_cached_page(self, url: str) -> Optional[str]:
        """Retrieve cached page text, or None if not cached."""
        path = os.path.join(self.cache_dir, self._url_hash(url) + ".txt")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        return None

    def save_round_csv(self, round_num: int, all_facts: list[dict],
                      all_sources: list[dict]) -> str:
        """Write CSV snapshot of facts collected so far. Returns path."""
        path = os.path.join(self.rounds_dir, f"round_{round_num:03d}_facts.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "fact_id", "round_collected", "subtopic", "fact_text",
                "source_url", "source_domain", "credibility", "relevance",
            ])
            for i, fact in enumerate(all_facts):
                writer.writerow([
                    i + 1,
                    fact.get("round", "?"),
                    fact.get("subtopic", ""),
                    fact.get("text", ""),
                    fact.get("source_url", ""),
                    fact.get("source_domain", ""),
                    fact.get("credibility", ""),
                    fact.get("relevance", ""),
                ])
        return path

    def save_database(self, state: dict) -> None:
        """Save full research database to JSON."""
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_database(self) -> dict:
        """Load research database from JSON."""
        if os.path.exists(self.data_path):
            try:
                with open(self.data_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def get_cache_path(self) -> str:
        return self.cache_dir

    def get_rounds_path(self) -> str:
        return self.rounds_dir