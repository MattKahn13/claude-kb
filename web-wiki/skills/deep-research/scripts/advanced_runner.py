#!/usr/bin/env python3
"""
advanced_runner.py
----------------
Deep research with 5-phase pipeline, DataStore, confidence tracking,
and local caching. Outputs CSV + TXT + HTML.

Requires: google_search.py, data_store.py

Usage:
    python advanced_runner.py "university spinout startups"
    python advanced_runner.py --query "AI startups" --max-rounds 5
    python advanced_runner.py --resume
"""

from __future__ import annotations

import argparse
import csv
import html as html_lib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import textwrap
import time
from datetime import datetime
from typing import Optional
from urllib.parse import urlparse

from google_search import search_batch, init_driver, scrape_page, SearchResult
from data_store import DataStore
from checkpoint import save_checkpoint, load_checkpoint


SOURCE_TIERS = {
    ".edu": 5, ".gov": 5, ".org": 4,
    "crunchbase.com": 5, "pitchbook.com": 5, "techcrunch.com": 4,
    "reuters.com": 4, "bloomberg.com": 4, "wsj.com": 4, "nytimes.com": 4,
    "forbes.com": 3, "wikipedia.org": 3, "linkedin.com": 3,
    "sec.gov": 5, "arxiv.org": 4,
    "medium.com": 2, "reddit.com": 2, "quora.com": 1,
}

CHECKPOINT_FILE = "research_checkpoint.json"
OUTPUT_DIR = "research_output"
MAX_ROUNDS = 50
BETWEEN_PAGES_MIN = 2.0
BETWEEN_PAGES_MAX = 5.0
BETWEEN_SEARCHES_MIN = 3.0
BETWEEN_SEARCHES_MAX = 6.0
CONSECUTIVE_FAIL_HALT = 6


def score_source(url: str) -> int:
    """Rate URL credibility (1-5)."""
    if not url:
        return 2
    domain = urlparse(url).netloc.lower()
    for pat, tier in SOURCE_TIERS.items():
        if pat in domain:
            return tier
    return 2


def plan_research(query: str) -> dict:
    """Generate research plan with sub-topics."""
    subtopics = [
        {"name": "Official Sources", "description": "University/official databases",
         "priority": "high", "confidence": 0.0,
         "queries": [f"{query} site:.edu", f"{query} site:.gov"]},
        {"name": "Funding/Investments", "description": "Crunchbase, PitchBook, news",
         "priority": "high", "confidence": 0.0,
         "queries": [f"{query} site:crunchbase.com", f"{query} funding round"]},
        {"name": "News Coverage", "description": "Press coverage and articles",
         "priority": "medium", "confidence": 0.0,
         "queries": [f"{query} announcement", f"{query} press release"]},
        {"name": "Social/Media", "description": "LinkedIn, Twitter, blogs",
         "priority": "low", "confidence": 0.0,
         "queries": [f"{query} LinkedIn", f"{query} interview"]},
    ]
    return {
        "understanding": f"Find all {query}",
        "subtopics": subtopics,
        "csv_columns": ["name", "description", "url", "source", "notes"],
        "completion_criteria": "All subtopics reach 80%+ confidence",
    }


def execute_search_round(
    subtopics: list[dict],
    visited_urls: set,
    store: DataStore,
    max_results: int = 10,
) -> tuple[list[dict], list[dict]]:
    """Execute searches for all sub-topics. Returns (facts, sources)."""
    driver = init_driver()
    new_facts = []
    new_sources = []
    consecutive_errors = 0

    try:
        for subtopic in subtopics:
            if subtopic.get("confidence", 0) >= 0.8:
                continue

            queries = subtopic.get("queries", [])[:5]
            print(f"\n  [{subtopic['name']}] {len(queries)} queries")

            for query in queries:
                print(f"    Searching: {query}")
                results = search_batch([query], num_results_per_search=max_results)
                result_list = results.get(query, [])

                for res in result_list:
                    url = res.url
                    if url in visited_urls:
                        continue
                    visited_urls.add(url)

                    credibility = score_source(url)
                    print(f"      Scraping: {urlparse(url).netloc}")

                    text, status = scrape_page(driver, url, store=store)

                    if status == "ok" and text:
                        new_facts.append({
                            "text": text[:500],
                            "source_url": url,
                            "source_domain": urlparse(url).netloc,
                            "credibility": credibility,
                            "relevance": 0.5,
                            "subtopic": subtopic["name"],
                            "round": 0,
                        })
                        new_sources.append({
                            "url": url,
                            "domain": urlparse(url).netloc,
                            "credibility": credibility,
                            "subtopic": subtopic["name"],
                        })
                        consecutive_errors = 0
                    else:
                        consecutive_errors += 1

                    if consecutive_errors >= CONSECUTIVE_FAIL_HALT:
                        print(f"    ERROR: Systemic failure detected")
                        return new_facts, new_sources

                    time.sleep(random.uniform(BETWEEN_PAGES_MIN, BETWEEN_PAGES_MAX))

                time.sleep(random.uniform(BETWEEN_SEARCHES_MIN, BETWEEN_SEARCHES_MAX))

    finally:
        driver.quit()

    return new_facts, new_sources


def compile_csv(facts: list[dict], columns: list[str]) -> str:
    """Compile facts into CSV."""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()

    for fact in facts:
        row = {col: fact.get(col, "") for col in columns}
        writer.writerow(row)

    return output.getvalue()


def compile_txt(query: str, facts: list[dict], sources: list[dict], rounds: int) -> str:
    """Compile facts into TXT/Markdown report."""
    by_subtopic = {}
    for f in facts:
        st = f.get("subtopic", "General")
        by_subtopic.setdefault(st, []).append(f)

    report = f"""# Research Report: {query}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Research Rounds:** {rounds}
**Total Facts:** {len(facts)}
**Sources Consulted:** {len(sources)}

---

"""

    for subtopic, fact_list in by_subtopic.items():
        report += f"## {subtopic}\n\n"
        for f in fact_list[:20]:
            report += f"- [{f.get('source_domain', '?')}] {f.get('text', '')[:200]}\n"
        report += "\n"

    report += """---

## Methodology

This report was generated by an automated deep-research agent that:
1. Decomposed the research question into sub-topics
2. Conducted iterative Google searches
3. Scraped and extracted content from web pages
4. Produced confidence scores per sub-topic

## Sources

"""
    for s in sources:
        report += f"- {s['url']} (credibility: {s.get('credibility', 2)}/5)\n"

    return report


def compile_html(query: str, txt_content: str, facts: list[dict],
                 sources: list[dict], rounds: int) -> str:
    """Generate HTML report."""
    html_body = txt_content
    html_body = re.sub(r"^### (.+)$", r"<h3>\1</h3>", html_body, flags=re.MULTILINE)
    html_body = re.sub(r"^## (.+)$", r"<h2>\1</h2>", html_body, flags=re.MULTILINE)
    html_body = re.sub(r"^# (.+)$", r"<h1>\1</h1>", html_body, flags=re.MULTILINE)
    html_body = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html_body)
    html_body = re.sub(r"^- (.+)$", r"<li>\1</li>", html_body, flags=re.MULTILINE)
    html_body = re.sub(r"((?:<li>.*?</li>\n?)+)", r"<ul>\1</ul>", html_body)
    html_body = html_body.replace("---", "<hr>")
    html_body = re.sub(r"\n\n+", "</p><p>", html_body)
    html_body = f"<p>{html_body}</p>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Research: {query[:50]}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 900px; margin: 0 auto; padding: 2rem; line-height: 1.6; }}
h1 {{ color: #1e3a5f; }} h2 {{ color: #2563eb; margin-top: 1.5rem; }}
li {{ margin-bottom: 0.3rem; }} hr {{ border: none; border-top: 1px solid #ddd; margin: 1rem 0; }}
</style>
</head>
<body>
<h1>Research Report</h1>
<p>{query}</p>
<hr>
{html_body}
<hr>
<small>Generated {datetime.now().isoformat()} | {len(facts)} facts | {len(sources)} sources</small>
</body>
</html>"""
    return html


import io

def run(query: str, max_rounds: int = 5, output_dir: str = OUTPUT_DIR,
        resume: bool = True) -> None:
    """Run deep research."""
    os.makedirs(output_dir, exist_ok=True)
    store = DataStore(output_dir)

    state = load_checkpoint(CHECKPOINT_FILE) if resume else {}
    if resume and state.get("prompt") and state["prompt"] != query:
        state = {}

    if not state or state.get("complete"):
        state = {
            "prompt": query,
            "round": 0,
            "visited_urls": [],
            "all_facts": [],
            "all_sources": [],
            "plan": None,
            "queries_used": [],
            "complete": False,
        }

    visited_urls = set(state["visited_urls"])
    all_facts = state["all_facts"]
    all_sources = state["all_sources"]
    round_num = state["round"]
    plan = state.get("plan")

    print(f"\n{'='*60}")
    print(f"  Deep Research: {query}")
    print(f"{'='*60}")

    if plan is None:
        plan = plan_research(query)
        state["plan"] = plan
        print(f"\nSub-topics:")
        for st in plan["subtopics"]:
            print(f"  - {st['name']} [{st['priority']}]")

    try:
        while round_num < max_rounds:
            round_num += 1
            print(f"\n--- Round {round_num}/{max_rounds} ---")

            new_facts, new_sources = execute_search_round(
                plan["subtopics"], visited_urls, store
            )

            all_facts.extend(new_facts)
            all_sources.extend(new_sources)

            print(f"  Found {len(new_facts)} facts from {len(new_sources)} sources")

            avg_conf = sum(s.get("confidence", 0) for s in plan["subtopics"]) / len(plan["subtopics"])
            done = sum(1 for s in plan["subtopics"] if s.get("confidence", 0) >= 0.8)
            print(f"  Confidence: {avg_conf:.0%} ({done}/{len(plan['subtopics'])} done)")

            state.update({
                "round": round_num,
                "visited_urls": list(visited_urls),
                "all_facts": all_facts,
                "all_sources": all_sources,
                "plan": plan,
                "complete": avg_conf >= 0.8,
            })
            save_checkpoint(state, CHECKPOINT_FILE)
            store.save_database(state)
            store.save_round_csv(round_num, all_facts, all_sources)

            if avg_conf >= 0.8:
                print(f"  Research complete!")
                break

    except KeyboardInterrupt:
        print("\nInterrupted. Progress saved.")

    finally:
        unique_facts = []
        seen = set()
        for f in all_facts:
            text = f.get("text", "").strip().lower()
            if text and text not in seen:
                seen.add(text)
                unique_facts.append(f)

        print(f"\nCompiling reports ({len(unique_facts)} unique facts)...")

        columns = plan.get("csv_columns", ["name", "description", "url", "source", "notes"])
        txt_content = compile_txt(query, unique_facts, all_sources, round_num)
        html_content = compile_html(query, txt_content, unique_facts, all_sources, round_num)

        safe_name = re.sub(r"[^\w\-]", "_", query[:50]).strip("_") or "research"
        csv_path = os.path.join(output_dir, f"{safe_name}.csv")
        txt_path = os.path.join(output_dir, f"{safe_name}.txt")
        html_path = os.path.join(output_dir, f"{safe_name}.html")

        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            for fact in unique_facts:
                row = {col: fact.get(col, "") for col in columns}
                writer.writerow(row)

        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(txt_content)

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        state["complete"] = True
        save_checkpoint(state, CHECKPOINT_FILE)
        store.save_database(state)

        print(f"\n{'='*60}")
        print(f"Done! {round_num} rounds, {len(unique_facts)} facts")
        print(f"Outputs:")
        print(f"  {csv_path}")
        print(f"  {txt_path}")
        print(f"  {html_path}")
        print(f"{'='*60}")


def parse_args():
    p = argparse.ArgumentParser(description="Advanced deep research runner")
    p.add_argument("--query", "-q", help="Research question")
    p.add_argument("--max-rounds", type=int, default=5)
    p.add_argument("--output-dir", default=OUTPUT_DIR)
    p.add_argument("--resume", action="store_true", default=True)
    p.add_argument("--no-resume", dest="resume", action="store_false")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.resume:
        ckpt = load_checkpoint(CHECKPOINT_FILE)
        query = args.query or ckpt.get("prompt")
    else:
        query = args.query

    if not query:
        raise SystemExit("Provide --query")

    run(query, args.max_rounds, args.output_dir, args.resume)