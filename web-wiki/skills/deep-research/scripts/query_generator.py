#!/usr/bin/env python3
"""
Query Generator for Deep Research
Generates diverse search queries based on research topic.
"""

import json
import argparse
import textwrap

DEFAULT_QUERIES = {
    "academic": [
        "site:.edu",
        "site:.gov",
        "research paper",
        "academic study"
    ],
    "industry": [
        "industry analysis",
        "market report",
        "company profile"
    ],
    "news": [
        "news 2026",
        "press release",
        "announcement"
    ],
    "verification": [
        "site:crunchbase.com",
        "site:linkedin.com",
        "site:pitchbook.com"
    ],
    "critical": [
        "criticism",
        "failure",
        "problems",
        "controversy"
    ]
}

def generate_queries(topic, mode="standard"):
    """Generate diverse queries for a research topic."""
    
    queries = []
    
    # Core topic variations
    queries.append(topic)
    queries.append(f'"{topic}" startup')
    queries.append(f'"{topic}" company')
    
    # Academic sources
    queries.append(f'"{topic}" {DEFAULT_QUERIES["academic"][0]}')
    queries.append(f'"{topic}" {DEFAULT_QUERIES["academic"][2]}')
    
    # Verification sources
    queries.append(f'"{topic}" {DEFAULT_QUERIES["verification"][0]}')
    
    # News and recent
    queries.append(f'"{topic}" {DEFAULT_QUERIES["news"][1]}')
    
    if mode in ("deep", "ultra"):
        # Industry analysis
        queries.append(f'"{topic}" {DEFAULT_QUERIES["industry"][0]}')
        
        # Critical perspectives
        queries.append(f'"{topic}" {DEFAULT_QUERIES["critical"][0]}')
        
        # Specific year coverage
        for year in [2024, 2025, 2026]:
            queries.append(f'"{topic}" {year}')
    
    return queries

def generate_strategy_prompt(topic, mode="standard"):
    """Generate the prompt for LLM strategy creation."""
    
    return textwrap.dedent(f"""\
    Generate a research strategy for: {topic}

    Consider these angles:
    1. Core topic exploration
    2. Academic/research sources (site:.edu, papers)
    3. Industry databases (Crunchbase, PitchBook)
    4. News and press coverage
    5. Professional networks (LinkedIn)
    6. Critical analysis (failures, problems)
    7. Recent developments ({2024}, {2025}, {2026})
    8. Geographic or demographic specific angles

    Return JSON:
    {{
        "strategies": [
            {{
                "name": "Strategy name",
                "description": "What we'll find",
                "priority": "high|medium|low",
                "queries": ["query1", "query2", "query3"]
            }}
        ]
    }}

    Generate 8-15 strategies with 3-5 queries each.
    Mode: {mode}
    """)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate research queries")
    parser.add_argument("topic", help="Research topic")
    parser.add_argument("--mode", choices=["quick", "standard", "deep", "ultra"], 
                       default="standard", help="Research depth mode")
    parser.add_argument("--format", choices=["list", "json"], default="list",
                       help="Output format")
    args = parser.parse_args()
    
    queries = generate_queries(args.topic, args.mode)
    
    if args.format == "json":
        print(json.dumps({"queries": queries, "count": len(queries)}, indent=2))
    else:
        print(f"Generated {len(queries)} queries for: {args.topic}\n")
        for i, q in enumerate(queries, 1):
            print(f"  {i}. {q}")
