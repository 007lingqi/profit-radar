#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Social Publisher — Multi-platform Opportunity Card Publisher

Publishes Profit Radar opportunity cards to multiple social platforms:
- X/Twitter (via syndication-friendly format)
- LinkedIn (via API-compatible structured post)
- Feishu/Lark (via webhook/document)
- WeChat (via formatted markdown)

Part of the Profit Radar → Social Distribution pipeline.

Usage:
  python3 social_publisher.py publish <card-path> [--platform x|linkedin|feishu|all]
  python3 social_publisher.py preview <card-path>
  python3 social_publisher.py batch <directory> [--platform all]
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime
from pathlib import Path
from typing import Optional


# ── Parsers ───────────────────────────────────────────────────────────

def parse_opportunity_card(card_path: str) -> dict:
    """Parse a Profit Radar opportunity card (.md) into structured data."""
    path = Path(card_path)
    if not path.exists():
        raise FileNotFoundError(f"Card not found: {card_path}")

    content = path.read_text(encoding="utf-8")

    # Parse YAML frontmatter
    fm_match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    frontmatter = {}
    if fm_match:
        raw = fm_match.group(1)
        for line in raw.strip().split("\n"):
            if ":" in line:
                key, _, val = line.partition(":")
                frontmatter[key.strip()] = val.strip().strip('"').strip("'")

    # Parse body sections
    sections = {
        "title": "",
        "signal_summary": "",
        "demand_validation": "",
        "tech_feasibility": "",
        "first_action": "",
        "competition": "",
        "risks": "",
    }

    # Extract title
    title_match = re.search(r"# Opportunity:\s*(.+)", content)
    if title_match:
        sections["title"] = title_match.group(1).strip()

    # Extract body sections
    current_section = None
    current_lines = []
    for line in content.split("\n"):
        header_match = re.match(r"^## (.+)", line)
        if header_match:
            if current_section:
                sections[current_section] = "\n".join(current_lines).strip()
            section_name = header_match.group(1).strip().lower().replace(" ", "_")
            # Map display names to keys
            section_map = {
                "signal_summary": "signal_summary",
                "demand_validation": "demand_validation",
                "technical_feasibility": "tech_feasibility",
                "first_action": "first_action",
                "competitive_landscape": "competition",
                "risks": "risks",
                "signal_source": "source",
            }
            current_section = None
            for k, v in section_map.items():
                if section_name.replace(" ", "_") == k:
                    current_section = v
                    break
            current_lines = []
        elif current_section and line.strip() and not line.startswith("- [") and not line.startswith("---"):
            current_lines.append(line)

    # Catch last section
    if current_section:
        sections[current_section] = "\n".join(current_lines).strip()

    return {
        "title": sections.get("title", frontmatter.get("title", "Untitled")),
        "score": frontmatter.get("score", "?/50"),
        "status": frontmatter.get("status", "identified"),
        "estimated_revenue": frontmatter.get("estimated_revenue", "TBD"),
        "signal_summary": sections.get("signal_summary", ""),
        "first_action": sections.get("first_action", ""),
        "demand_validation": sections.get("demand_validation", ""),
        "risks": sections.get("risks", ""),
    }


# ── Formatters ────────────────────────────────────────────────────────

def format_for_x(card: dict) -> str:
    """Format opportunity card for X/Twitter (280+ chars via thread or notes)."""
    title = card["title"][:80]
    signal = card["signal_summary"][:200]
    action = card["first_action"][:150]
    revenue = card.get("estimated_revenue", "TBD")

    post = f"🔍 Opportunity Radar\n\n"
    post += f"📌 {title}\n\n"
    post += f"💡 {signal}\n\n"
    if action:
        post += f"🎯 First move: {action}\n\n"
    post += f"💰 Est. Revenue: {revenue}\n"
    post += f"#BusinessOpportunity #ProfitRadar"

    # X has 280-char limit; format as thread if needed
    if len(post) > 280:
        post = f"🔍 {title}\n\n{signal[:180]}\n\n💰 {revenue}\n#ProfitRadar"

    return post


def format_for_linkedin(card: dict) -> str:
    """Format opportunity card for LinkedIn post (long-form)."""
    title = card["title"]
    signal = card["signal_summary"]
    action = card["first_action"]
    demand = card.get("demand_validation", "")
    risks = card.get("risks", "")

    post = f"""🔍 **Business Opportunity Spot: {title}**

📊 **Signal Summary**
{signal}

📈 **Market Validation**
{demand[:300] if demand else "Identified through daily intelligence scanning."}

🎯 **Recommended First Action**
{action}

⚠️ **Key Risks to Watch**
{risks[:200] if risks else "Standard execution risk — validate before scaling."}

---
Generated by Profit Radar — automated business opportunity intelligence.
#BusinessOpportunities #MarketIntelligence #AI #ProfitRadar
"""
    return post


def format_for_feishu(card: dict) -> str:
    """Format opportunity card for Feishu/Lark document."""
    title = card["title"]
    score = card["score"]
    signal = card["signal_summary"]
    action = card["first_action"]

    doc = f"""# Opportunity: {title}

**Score:** {score} | **Status:** {card["status"]} | **Est. Revenue:** {card.get("estimated_revenue", "TBD")}

---

## Signal Summary

{signal}

## First Action

{action}

---

*Auto-generated by Profit Radar • {datetime.now().strftime("%Y-%m-%d %H:%M")}*
"""
    return doc


def format_for_wechat(card: dict) -> str:
    """Format opportunity card for WeChat moments / group message."""
    title = card["title"][:60]
    signal = card["signal_summary"][:150]
    action = card["first_action"][:120]

    msg = f"""📡 **商业机会雷达**

━━━━━━━━━━━━━━━━━━
**{title}**
━━━━━━━━━━━━━━━━━━

💡 {signal}

🎯 **第一行动**
{action}

#商业机会 #ProfitRadar
"""
    return msg


# ── Publisher (Stub — real integration required) ──────────────────────

def publish_to_x(text: str, dry_run: bool = True):
    """Publish to X/Twitter. Requires API credentials."""
    if dry_run:
        print(f"\n[X/Twitter — DRY RUN] Would post ({len(text)} chars):")
        print(text[:200] + "..." if len(text) > 200 else text)
        return {"platform": "x", "status": "dry_run", "char_count": len(text)}

    # Real implementation would use tweepy or x-api
    # import tweepy
    # client = tweepy.Client(consumer_key=..., ...)
    # response = client.create_tweet(text=text)
    raise NotImplementedError("X/Twitter API integration not configured")


def publish_to_linkedin(text: str, dry_run: bool = True):
    """Publish to LinkedIn. Requires API credentials."""
    if dry_run:
        print(f"\n[LinkedIn — DRY RUN] Would post ({len(text)} chars):")
        print(text[:200] + "..." if len(text) > 200 else text)
        return {"platform": "linkedin", "status": "dry_run", "char_count": len(text)}

    raise NotImplementedError("LinkedIn API integration not configured")


def publish_to_feishu(text: str, webhook_url: Optional[str] = None, dry_run: bool = True):
    """Publish to Feishu/Lark via webhook."""
    if dry_run:
        print(f"\n[Feishu — DRY RUN] Would send ({len(text)} chars):")
        print(text[:200] + "..." if len(text) > 200 else text)
        return {"platform": "feishu", "status": "dry_run", "char_count": len(text)}

    if not webhook_url:
        webhook_url = os.environ.get("FEISHU_WEBHOOK_URL", "")
    if not webhook_url:
        raise ValueError("Feishu webhook URL not configured. Set FEISHU_WEBHOOK_URL env var.")

    # import requests
    # payload = {"msg_type": "post", "content": {"post": {"zh_cn": {"content": [...]}}}}
    # requests.post(webhook_url, json=payload)
    raise NotImplementedError("Feishu webhook integration not configured")


# ── CLI ───────────────────────────────────────────────────────────────

def preview_card(card_path: str):
    """Preview an opportunity card in all formats."""
    card = parse_opportunity_card(card_path)
    print(f"\n{'=' * 60}")
    print(f"  Preview: {card['title']}")
    print(f"  Score: {card['score']}  |  Status: {card['status']}")
    print(f"{'=' * 60}")

    print("\n─── X/Twitter ───")
    print(format_for_x(card))

    print("\n─── LinkedIn ───")
    print(format_for_linkedin(card))

    print("\n─── WeChat ───")
    print(format_for_wechat(card))

    print(f"\n{'=' * 60}")
    print(f"  Total char counts: X={len(format_for_x(card))}, "
          f"LinkedIn={len(format_for_linkedin(card))}, "
          f"WeChat={len(format_for_wechat(card))}")
    print(f"{'=' * 60}")


def publish_card(card_path: str, platform: str = "all", dry_run: bool = True):
    """Publish an opportunity card to the specified platform."""
    card = parse_opportunity_card(card_path)
    print(f"\n📤 Publishing: {card['title']} → {platform}")

    results = []
    platform = platform.lower()

    if platform in ("x", "twitter", "all"):
        text = format_for_x(card)
        results.append(publish_to_x(text, dry_run=dry_run))

    if platform in ("linkedin", "all"):
        text = format_for_linkedin(card)
        results.append(publish_to_linkedin(text, dry_run=dry_run))

    if platform in ("feishu", "all"):
        text = format_for_feishu(card)
        results.append(publish_to_feishu(text, dry_run=dry_run))

    if platform in ("wechat", "all"):
        text = format_for_wechat(card)
        # WeChat uses the same format as X for preview
        if dry_run:
            print(f"\n[WeChat — DRY RUN] Would send ({len(text)} chars):")
            print(text[:200] + "..." if len(text) > 200 else text)
            results.append({"platform": "wechat", "status": "dry_run", "char_count": len(text)})

    return results


def batch_publish(directory: str, platform: str = "all", dry_run: bool = True):
    """Publish all opportunity cards in a directory."""
    dir_path = Path(directory)
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    cards = sorted(dir_path.glob("opportunity-*.md"))
    if not cards:
        print(f"No opportunity cards found in {directory}")
        return

    print(f"\n📦 Found {len(cards)} cards to publish")
    for card_path in cards:
        publish_card(str(card_path), platform=platform, dry_run=dry_run)
        print("-" * 40)


def main():
    parser = argparse.ArgumentParser(
        description="Social Publisher — Multi-platform Opportunity Card Publisher"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # publish
    publish_parser = subparsers.add_parser("publish", help="Publish a card to social platforms")
    publish_parser.add_argument("card_path", help="Path to the opportunity card (.md)")
    publish_parser.add_argument("--platform", default="all",
                                choices=["x", "twitter", "linkedin", "feishu", "wechat", "all"],
                                help="Target platform (default: all)")
    publish_parser.add_argument("--no-dry-run", action="store_true",
                                help="Actually publish (not dry run)")

    # preview
    preview_parser = subparsers.add_parser("preview", help="Preview a card in all formats")
    preview_parser.add_argument("card_path", help="Path to the opportunity card (.md)")

    # batch
    batch_parser = subparsers.add_parser("batch", help="Batch publish all cards in a directory")
    batch_parser.add_argument("directory", help="Directory containing opportunity cards")
    batch_parser.add_argument("--platform", default="all",
                              choices=["x", "twitter", "linkedin", "feishu", "wechat", "all"])
    batch_parser.add_argument("--no-dry-run", action="store_true")

    args = parser.parse_args()

    if args.command == "preview":
        preview_card(args.card_path)
    elif args.command == "publish":
        publish_card(args.card_path, args.platform, dry_run=not args.no_dry_run)
    elif args.command == "batch":
        batch_publish(args.directory, args.platform, dry_run=not args.no_dry_run)


if __name__ == "__main__":
    main()
