#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Profit Radar — Automated Business Opportunity Radar

A system that scans daily information feeds, uses LLM analysis to identify
high-value business opportunities, and generates structured opportunity cards
for a knowledge base.

Part of the Hermes/Obsidian Agent Ecosystem.

Commands:
  profit-scan       Full scan of this week's information → outputs analysis prompt
  profit-analyze    Process LLM JSON output → generate opportunity cards
  profit-analyze-single <URL/text>   Single-source opportunity assessment
  profit-review     Review existing opportunity card statuses
"""

import os
import sys
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# ── Paths (configurable via environment variables) ──────────────────────
VAULT = Path(os.environ.get("PROFIT_RADAR_VAULT", str(Path.home() / "Documents/笔记")))
TOPICS_DIR = VAULT / Path(os.environ.get("PROFIT_RADAR_TOPICS", "wiki/topics"))
REPORTS_DIR = VAULT / Path(os.environ.get("PROFIT_RADAR_REPORTS", "wiki/reports"))
SCRIPT_DIR = VAULT / Path(os.environ.get("PROFIT_RADAR_SCRIPTS", "system/scripts/learning_butler"))


# ── Data Collection ────────────────────────────────────────────────────

def get_recent_fetches(days: int = 7) -> list[str]:
    """Retrieve raw content from the last N days."""
    raw_dir = VAULT / "raw"
    if not raw_dir.exists():
        return []

    today = datetime.now()
    texts = []
    for d in range(days):
        day = today - timedelta(days=d)
        day_dir = raw_dir / day.strftime("%Y-%m-%d")
        if day_dir.exists():
            for f in sorted(day_dir.iterdir()):
                if f.suffix in (".md", ".txt"):
                    texts.append(f.read_text(encoding="utf-8", errors="replace")[:2000])
    return texts


def get_recent_reports(days: int = 7) -> list[tuple[str, str]]:
    """Retrieve daily reports from the last N days."""
    reports = []
    today = datetime.now()
    for d in range(days):
        day = today - timedelta(days=d)
        fname = REPORTS_DIR / f"{day.strftime('%Y-%m-%d')}-日报.md"
        if fname.exists():
            content = fname.read_text(encoding="utf-8")
            if len(content) > 100:
                reports.append((day.strftime("%Y-%m-%d"), content[:3000]))
    return reports


def get_learning_profile() -> dict:
    """Read the user's learning profile for context-aware analysis."""
    profile_path = SCRIPT_DIR / "learning_profile.json"
    if profile_path.exists():
        return json.loads(profile_path.read_text(encoding="utf-8"))
    return {}


def list_existing_opportunities() -> list[str]:
    """List all existing opportunity cards."""
    opps = []
    if TOPICS_DIR.exists():
        for f in sorted(TOPICS_DIR.iterdir()):
            if f.name.startswith("opportunity-") and f.suffix == ".md":
                opps.append(f.stem)
    return opps


# ── Opportunity Card Generation ───────────────────────────────────────

def generate_opportunity_card(analysis: dict) -> Path:
    """Generate a structured opportunity card and write it to the topics directory."""
    title = analysis.get("title", "Unnamed Opportunity")
    safe_name = re.sub(r'[^\w\-]', '', title.replace(' ', '-'))[:40]
    fname = TOPICS_DIR / f"opportunity-{safe_name}.md"

    score = (
        analysis.get("demand", 0)
        + analysis.get("tech_match", 0)
        + analysis.get("entry_barrier", 0)
        + analysis.get("leverage", 0)
        + analysis.get("trend", 0)
    )

    created_date = datetime.now().strftime("%Y-%m-%d")

    source_title = analysis.get("source_title", "")
    source_url = analysis.get("source_url", "")

    frontmatter = f"""---
type: opportunity
status: {analysis.get("status", "identified")}
score: {score}/50
created: {created_date}
dimensions:
  demand: {analysis.get("demand", 0)}/10
  tech_match: {analysis.get("tech_match", 0)}/10
  entry_barrier: {analysis.get("entry_barrier", 0)}/10
  leverage: {analysis.get("leverage", 0)}/10
  trend: {analysis.get("trend", 0)}/10
estimated_revenue: "{analysis.get("estimated_revenue", "TBD")}"
source_signal:
  - title: "{source_title}"
    url: "{source_url}"
    date: "{created_date}"
related_project: "{analysis.get("related_project", "")}"
tags: [opportunity, {analysis.get("tag1", "uncategorized")}, {analysis.get("tag2", "")}]
---

# Opportunity: {title}

## Signal Summary
{analysis.get("signal_summary", "")}

## Demand Validation
{analysis.get("demand_validation", "")}

## Technical Feasibility
{analysis.get("tech_feasibility", "")}

## First Action
{analysis.get("first_action", "")}

## Competitive Landscape
{analysis.get("competition", "")}

## Risks
{analysis.get("risks", "")}

## Signal Source
- [{source_title}]({source_url})
"""
    TOPICS_DIR.mkdir(parents=True, exist_ok=True)
    fname.write_text(frontmatter, encoding="utf-8")
    print(f"✅ Opportunity card generated: {fname.name}")
    return fname


# ── Input Assembly ────────────────────────────────────────────────────

def collect_input_for_analysis() -> str:
    """Assemble recent signals into a single analysis input."""
    reports = get_recent_reports(7)
    fetches = get_recent_fetches(7)
    existing_opps = list_existing_opportunities()

    sections = []

    if reports:
        sections.append("=== Recent Daily Reports ===")
        for date, content in reports[:5]:
            sections.append(f"\n--- {date} ---\n{content}")

    if fetches:
        sections.append("\n\n=== Recent Fetched Content ===")
        for text in fetches[:5]:
            sections.append(f"\n---\n{text[:1500]}")

    if existing_opps:
        sections.append(f"\n\n=== Existing Opportunity Cards ===\n" + "\n".join(f"- {o}" for o in existing_opps))

    return "\n\n".join(sections)


# ── Commands ──────────────────────────────────────────────────────────

def scan():
    """Execute a full scan: collect information and prepare the LLM analysis prompt."""
    print("=" * 60)
    print("  Profit Radar — Weekly Business Opportunity Scan")
    print(f"  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)

    input_text = collect_input_for_analysis()
    print(f"\n📡 Collected {len(input_text)} characters of input data")
    print(f"📋 Existing opportunity cards: {len(list_existing_opportunities())}")

    analysis_prompt = f"""You are a business opportunity radar analyst. Your task is to identify high-value business opportunities from the following learning inputs.

Scoring criteria (each dimension 1-10):
- demand: Market demand (target user size + willingness to pay)
- tech_match: Technical fit (how well existing Agent skill stack covers this)
- entry_barrier: Ease of entry (higher score = easier to start)
- leverage: Scalability (higher score = more scalable)
- trend: Growth trajectory (higher score = growing market)

Output format (strict JSON array, 0-3 opportunities):

[
  {{
    "title": "Opportunity Name",
    "status": "identified or validating or actionable",
    "demand": 7,
    "tech_match": 8,
    "entry_barrier": 6,
    "leverage": 7,
    "trend": 8,
    "estimated_revenue": "$500-2,000/month",
    "source_title": "Source article title",
    "source_url": "Source URL",
    "tag1": "cross-border-ecommerce",
    "tag2": "agent",
    "related_project": "Related project name",
    "signal_summary": "Summary of signals that led to this opportunity (2-3 sentences)",
    "demand_validation": "Demand validation logic (target users, willingness to pay, market data)",
    "tech_feasibility": "Technical feasibility analysis (strengths and gaps in existing Agent stack)",
    "first_action": "First action (what can be done this weekend to validate)",
    "competition": "Competitive landscape analysis",
    "risks": "Primary risks"
  }}
]

If no opportunities worth tracking are found, return an empty array.

INPUT TO ANALYZE:
{input_text}

NOTES:
- Output ONLY the JSON array, no other text.
- Only include opportunities with total score >= 35/50 AND tech_match >= 6.
- Evaluate technical feasibility against the user's tech stack: Hermes + Skills + browser automation + Claude Code + agent-browser + Obscura.
"""

    output_file = SCRIPT_DIR / ".profit_scan_result.json"
    result = {
        "analyzed_at": datetime.now().isoformat(),
        "input_chars": len(input_text),
        "existing_opportunities": list_existing_opportunities(),
        "prompt": analysis_prompt,
        "ready_for_llm": True,
    }
    output_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n✏️ Analysis prompt written to: {output_file}")
    print(f"\n💡 Ready for LLM analysis. Feed the output:")
    print(f"  cat {output_file} | jq -r '.prompt' | your-llm | python3 profit_radar.py analyze")
    print(f"  or directly:")
    print(f"  echo '<llm-json>' | python3 profit_radar.py analyze")

    return result


def process_llm_output(llm_json: str):
    """Process LLM JSON output and generate opportunity cards."""
    try:
        opportunities = json.loads(llm_json)
    except json.JSONDecodeError:
        print("❌ LLM output is not valid JSON")
        print("   Expected format: [{\"title\": \"...\", ...}]")
        return []

    if not opportunities:
        print("📭 No high-value business opportunities found this week")
        return []

    cards = []
    for opp in opportunities:
        fname = generate_opportunity_card(opp)
        cards.append(str(fname))

    print(f"\n🎯 Generated {len(cards)} opportunity card(s)")
    for c in cards:
        print(f"   📄 {c}")
    return cards


def analyze_single(url_or_text: str):
    """Analyze a single piece of content for business opportunity potential."""
    print(f"\n🔍 Analyzing: {url_or_text[:80]}")
    print("Use this prompt with your LLM:\n")

    prompt = f"""Analyze the following content for business opportunity potential. If a trackable opportunity is found, output JSON.

Scoring criteria (each dimension 1-10):
- demand: Demand size
- tech_match: Technical fit (Hermes + Skills + agent-browser + Claude Code)
- entry_barrier: Ease of entry (higher = easier)
- leverage: Scalability (higher = more scalable)
- trend: Growth trajectory

Content:
{url_or_text}

Output JSON:
{{
  "is_opportunity": true/false,
  "title": "Opportunity Name",
  "score": 35,
  "analysis": "Analysis rationale",
  "first_action": "First action step"
}}
"""

    print(prompt)


def review():
    """Review all existing opportunity cards with current status."""
    opps = list_existing_opportunities()
    if not opps:
        print("📭 No opportunity cards exist yet")
        return

    print(f"\n📋 Existing Opportunity Cards ({len(opps)}):")
    for o in opps:
        fpath = TOPICS_DIR / f"{o}.md"
        if fpath.exists():
            content = fpath.read_text(encoding="utf-8")
            status_match = re.search(r"status:\s*(\w+)", content)
            score_match = re.search(r"score:\s*(\d+)/50", content)
            status = status_match.group(1) if status_match else "unknown"
            score = score_match.group(1) if score_match else "?"
            print(f"   [{status}] ({score}/50) — {o}")


# ── CLI Entrypoint ────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 profit_radar.py <command>")
        print()
        print("Commands:")
        print("  scan             Full scan of weekly info → analysis prompt output")
        print("  analyze          Process LLM output → generate opportunity cards")
        print("  analyze-single <URL|text>   Single-source opportunity assessment")
        print("  review           Review existing opportunity card statuses")
        return

    cmd = sys.argv[1]

    if cmd == "scan":
        scan()
    elif cmd == "analyze":
        llm_out = sys.stdin.read().strip()
        if llm_out:
            process_llm_output(llm_out)
        else:
            result_file = SCRIPT_DIR / ".profit_scan_result.json"
            if result_file.exists():
                print("Please pipe LLM JSON output: echo '[...]' | python3 profit_radar.py analyze")
            else:
                print("Please run 'profit_radar.py scan' first")
    elif cmd == "analyze-single":
        if len(sys.argv) < 3:
            print("Please provide a URL or text to analyze")
            return
        analyze_single(sys.argv[2])
    elif cmd == "review":
        review()
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
