#!/usr/bin/env python3
import argparse
import json
import time
import textwrap
from gap_analysis import analyze_records
from checkpoint import save_checkpoint, load_checkpoint
from google_search import search_batch, SearchResult

SOURCE_TIERS = {
    ".edu": 5, ".gov": 5, ".org": 4,
    "crunchbase.com": 5, "pitchbook.com": 5, "techcrunch.com": 4,
    "linkedin.com": 3, "reuters.com": 4, "bloomberg.com": 4,
    "forbes.com": 3, "wikipedia.org": 3,
    "medium.com": 2, "reddit.com": 2, "quora.com": 1,
}

def score_source(url):
    if not url:
        return 2
    url = url.lower()
    for pat, tier in SOURCE_TIERS.items():
        if pat in url:
            return tier
    return 2

def generate_search_queries(research_goal, existing_queries):
    return [
        f"{research_goal} site:.edu",
        f"{research_goal} site:.gov",
        f"{research_goal} site:crunchbase.com",
        f"{research_goal} \"founded by\"",
        f"{research_goal} startup",
        f"{research_goal} press release",
        f"{research_goal} funding",
    ]

def run_research(query, max_rounds=5, checkpoint_path="research_checkpoint.json", num_results=10):
    print(f"\n{'='*60}")
    print(f"  Deep Research: {query}")
    print(f"{'='*60}\n")

    checkpoint = load_checkpoint(checkpoint_path) or {
        "query": query,
        "records": {},
        "queries_used": [],
        "search_results": {},
        "urls_visited": [],
        "round": 0,
    }

    for round_num in range(checkpoint["round"], max_rounds):
        print(f"\n--- Round {round_num + 1}/{max_rounds} ---")
        checkpoint["round"] = round_num + 1

        gap = analyze_records(json.dumps({"records": checkpoint["records"]}), 
                             ["description", "url", "status"])

        if gap["complete"] > 0 and gap["complete"] == gap["total"]:
            print(f"Research complete! {gap['complete']} records collected.")
            break

        queries = generate_search_queries(query, checkpoint["queries_used"])
        print(f"Generated {len(queries)} search queries")

        print("\nExecuting Google searches...")
        search_results = search_batch(queries, num_results_per_search=num_results)
        checkpoint["search_results"].update(search_results)

        for q, results in search_results.items():
            checkpoint["queries_used"].append(q)
            print(f"  {q}: {len(results)} results")

        save_checkpoint(checkpoint, checkpoint_path)
        time.sleep(1)

    print(f"\nResearch stopped at round {checkpoint['round']}")
    print(f"Records: {len(checkpoint['records'])}")
    print(f"Queries: {len(checkpoint['queries_used'])}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run deep research campaign")
    parser.add_argument("--query", required=True, help="Research question/goal")
    parser.add_argument("--max-rounds", type=int, default=5, help="Max research rounds")
    parser.add_argument("--num-results", type=int, default=10, help="Results per search")
    parser.add_argument("--resume", action="store_true", help="Resume from checkpoint")
    parser.add_argument("--checkpoint", default="research_checkpoint.json", help="Checkpoint path")
    args = parser.parse_args()

    run_research(args.query, args.max_rounds, args.checkpoint, args.num_results)
