---
name: profit-radar
description: >
  Automated business opportunity radar. Scans daily information feeds (fetched articles,
  daily reports, social signals), uses LLM analysis to identify high-value business
  opportunities, and generates structured opportunity cards in an Obsidian wiki.
author: Nous Research / Hermes Ecosystem
version: 1.0.0
type: skill
tags: [business, opportunity, analysis, llm, obsidian, automation]
inputs:
  scan:
    description: Full weekly scan — collects recent signals and prepares LLM analysis prompt
    trigger: "profit scan"
    parameters:
      days:
        type: integer
        description: Number of days to look back for signals
        default: 7
  analyze:
    description: Process LLM JSON output and generate opportunity cards
    trigger: "profit analyze <json>"
    parameters:
      json:
        type: string
        description: JSON array of opportunity analyses from LLM
  analyze-single:
    description: Analyze a single URL or text for opportunity potential
    trigger: "profit analyze-single <url-or-text>"
    parameters:
      source:
        type: string
        description: URL or text content to analyze
  review:
    description: List all existing opportunity cards with current status
    trigger: "profit review"
outputs:
  - type: markdown
    path: wiki/topics/opportunity-{name}.md
    description: Structured opportunity card with YAML frontmatter
dependencies:
  - python >= 3.11
  - obsidian (for wiki storage)
  - llm (for analysis — any provider)
workflow: |
  1. User triggers `profit-radar scan`
  2. System collects recent data from `raw/`, `wiki/reports/`
  3. System assembles LLM analysis prompt with scoring criteria
  4. LLM analyzes signals and returns JSON opportunity objects
  5. System generates structured opportunity cards in `wiki/topics/`
  6. User reviews cards and optionally publishes via social_publisher.py
---

# Profit Radar Skill

## Overview

Profit Radar is an automated business opportunity intelligence system. It continuously monitors your personal learning feed (articles, daily reports, fetched content) and uses LLM-powered analysis to identify commercially viable opportunities that match your existing technical capabilities.

## How It Works

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Data Sources    │     │  Profit      │     │  Output          │
│                  │     │  Radar       │     │                  │
│ • Daily reports  │────▶│              │────▶│ • Opportunity    │
│ • Fetched URLs   │     │  Scan +      │     │   cards (.md)    │
│ • Social signals │     │  LLM Analyze │     │ • Social posts   │
│ • RSS feeds      │     │              │     │ • Feishu docs    │
└─────────────────┘     └──────────────┘     └─────────────────┘
```

## Usage

### 1. Scan — Collect recent signals

```bash
python3 profit_radar.py scan
```

This collects data from the last 7 days and outputs a structured prompt ready for any LLM.

### 2. Analyze — Generate opportunity cards

Pipe the LLM's JSON response back into the tool:

```bash
python3 profit_radar.py scan \
  | jq -r '.prompt' \
  | llm-prompt \
  | python3 profit_radar.py analyze
```

Or manually:

```bash
echo '[{"title":"My Opportunity","demand":8,...}]' | python3 profit_radar.py analyze
```

### 3. Review — Check existing opportunities

```bash
python3 profit_radar.py review
```

### 4. Publish — Share to social platforms

```bash
python3 scripts/social_publisher.py preview sample/opportunity-card.md
python3 scripts/social_publisher.py publish sample/opportunity-card.md --platform x
```

## Scoring Dimensions

| Dimension | Range | Description |
|-----------|-------|-------------|
| demand | 1-10 | Market size × willingness to pay |
| tech_match | 1-10 | Coverage by existing Agent skill stack |
| entry_barrier | 1-10 | Ease of getting started (higher = easier) |
| leverage | 1-10 | Scalability potential (higher = more scalable) |
| trend | 1-10 | Growth trajectory / market tailwinds |

**Threshold**: Only opportunities with total score ≥ 35/50 AND tech_match ≥ 6 are surfaced.

## Output Format

Each opportunity generates a markdown card with YAML frontmatter in `wiki/topics/`:

```yaml
---
type: opportunity
status: actionable
score: 39/50
dimensions:
  demand: 8/10
  tech_match: 9/10
  entry_barrier: 7/10
  leverage: 6/10
  trend: 9/10
estimated_revenue: "$1,000-4,000/month"
tags: [opportunity, cross-border-ecommerce]
---
```

## Integration Points

- **Hermes Agent**: Direct skill invocation via `profit-radar` trigger
- **Obsidian Wiki**: Cards stored in `wiki/topics/` with backlinks and tags
- **Social Publisher**: Multi-platform distribution (X, LinkedIn, WeChat, Feishu)
- **Learning Butler**: Shares data pipeline (fetchers, reports) with the broader learning system

## Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `PROFIT_RADAR_VAULT` | `~/Documents/笔记` | Obsidian vault path |
| `PROFIT_RADAR_TOPICS` | `wiki/topics` | Opportunity card output directory |
| `PROFIT_RADAR_REPORTS` | `wiki/reports` | Daily reports directory |
| `FEISHU_WEBHOOK_URL` | — | Webhook URL for Feishu publishing |

## Example Output

See [`sample/opportunity-card.md`](sample/opportunity-card.md) for a complete example.

## License

MIT — see repository root for details.
