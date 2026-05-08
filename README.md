<div align="center">

# 📡 Profit Radar

### Automated Business Opportunity Intelligence — from Daily Signals to Actionable Cards

[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/your-org/profit-radar/pulls)
[![Obsidian](https://img.shields.io/badge/Obsidian-integrated-7C3AED.svg)](https://obsidian.md)
[![Hermes](https://img.shields.io/badge/Hermes-skill-FF6B6B.svg)](SKILL.md)
[![Maintained](https://img.shields.io/badge/maintained-yes-22AA22.svg)](#)

**Turn your daily information intake into a structured business opportunity pipeline.**

Profit Radar integrates with your existing knowledge base (Obsidian, personal wiki) and LLM to automatically surface business opportunities you're uniquely positioned to execute — based on what you're already reading and learning.

</div>

---

## 🌟 Features

| Feature | Description |
|---------|-------------|
| **🧠 LLM-Powered Analysis** | Uses any LLM to analyze your daily feed and identify commercially viable opportunities |
| **📊 5-Dimension Scoring** | Evaluates demand, tech fit, barrier-to-entry, scalability, and trend alignment |
| **📝 Structured Opportunity Cards** | Generates rich markdown cards with YAML frontmatter for your knowledge base |
| **🔄 Signal Aggregation** | Collects from daily reports, fetched articles, social feeds, and RSS — all from your existing pipeline |
| **📱 Multi-Platform Publishing** | Built-in publisher for X/Twitter, LinkedIn, WeChat, and Feishu/Lark |
| **🏗️ Hermes Skill Integration** | First-class Hermes Agent skill with natural language triggers |
| **🔍 Continuous Review** | Track opportunity lifecycle — from `identified` → `validating` → `actionable` |
| **🎯 Tech-Stack Aware** | Scores opportunities against your actual technical capabilities |
| **🪶 Lightweight** | Pure Python, no external databases, no heavy infrastructure |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **An LLM** (OpenAI, Claude, local, or any API-compatible model)
- **An Obsidian vault** (or any markdown-based knowledge base)
- **Data sources** (daily reports, RSS feeds, social scrapers — or use your own)

### Installation

```bash
# Install from pip (coming soon)
pip install profit-radar

# Or clone and run directly
git clone https://github.com/your-org/profit-radar.git
cd profit-radar

# No dependencies beyond Python standard library
# (bring your own LLM client)
```

### Configure

```bash
# Point to your Obsidian vault (default: ~/Documents/笔记)
export PROFIT_RADAR_VAULT="/path/to/your/vault"

# Optional: Feishu/Lark webhook for publishing
export FEISHU_WEBHOOK_URL="https://open.feishu.cn/open-apis/bot/v2/hook/..."
```

### First Scan

```bash
# Step 1: Scan your week's data
python3 profit_radar.py scan

# Step 2: Pipe to your LLM (example with Claude)
python3 profit_radar.py scan \
  | jq -r '.prompt' \
  | claude - \
  | python3 profit_radar.py analyze

# Step 3: Review what was found
python3 profit_radar.py review
```

---

## 📖 Usage Examples

### Weekly Opportunity Scan

```bash
# Full pipeline: scan → LLM → cards
profit-radar scan \
  | jq -r '.prompt' \
  | llm "Analyze these signals for business opportunities" \
  | profit-radar analyze
```

### Single Article Analysis

```bash
# Analyze a specific article or idea
python3 profit_radar.py analyze-single "https://example.com/trending-product-idea"
```

### Review Dashboard

```bash
# See all opportunities at a glance
$ python3 profit_radar.py review

📋 Existing Opportunity Cards (3):
   [actionable] (39/50) — opportunity-cross-border-agent-service
   [identifying] (36/50) — opportunity-ai-social-data-radar
   [validating] (37/50) — opportunity-amazon-seller-skill-pack
```

### Social Publishing

```bash
# Preview how a card looks on different platforms
python3 scripts/social_publisher.py preview sample/opportunity-card.md

# Publish to X/Twitter (dry-run by default)
python3 scripts/social_publisher.py publish sample/opportunity-card.md --platform x

# Batch publish all current opportunities
python3 scripts/social_publisher.py batch ./wiki/topics/ --platform linkedin
```

### As a Hermes Skill

Invoke directly from your Hermes Agent:

```
> profit-radar scan
📡 Scanning last 7 days...
✨ Found 2 new opportunities

> profit-radar review
📋 Current portfolio: 5 opportunities (3 actionable)

> profit-radar analyze-single https://news.ycombinator.com/item?id=123
🔍 Analyzing...
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PROFIT RADAR SYSTEM                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐    ┌──────────────────┐    ┌──────────────────┐  │
│  │  DATA SOURCES │    │   PROFIT RADAR   │    │     OUTPUTS       │  │
│  │              │    │                  │    │                  │  │
│  │ • Daily      │───▶│ 1. scan()        │───▶│ • Markdown cards │  │
│  │   reports    │    │   Collect signals │   │   (wiki/topics/) │  │
│  │              │    │                  │    │                  │  │
│  │ • RSS feeds  │───▶│ 2. LLM Prompt    │───▶│ • Social posts   │  │
│  │              │    │   Assemble +      │   │   (X, LinkedIn,  │  │
│  │ • Fetched    │───▶│   score           │   │    WeChat)       │  │
│  │   articles   │    │                  │    │                  │  │
│  │              │    │ 3. analyze()     │───▶│ • Feishu docs    │  │
│  │ • Social     │───▶│   Parse LLM JSON  │   │                  │  │
│  │   signals    │    │   + Generate card │   │ • Review         │  │
│  │              │    │                  │    │   dashboard      │  │
│  └──────────────┘    └──────────────────┘    └──────────────────┘  │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    SCORING ENGINE                            │  │
│  │                                                              │  │
│  │  demand(1-10) + tech_match(1-10) + entry_barrier(1-10)      │  │
│  │  + leverage(1-10) + trend(1-10)  →  total /50               │  │
│  │                                                              │  │
│  │  Threshold: total ≥ 35 & tech_match ≥ 6                     │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                  DEPLOYMENT OPTIONS                          │  │
│  │                                                              │  │
│  │  Local CLI  │  Cron Job  │  Hermes Agent  │  CI/CD Pipeline │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                    │
└─────────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
Daily Sources ──▶ profit_radar scan ──▶ LLM Analysis ──▶ profit_radar analyze ──▶ wiki/topics/
                                                                                        │
                                                                                   social_publisher
                                                                                        │
                                                                              ┌─────────┼─────────┐
                                                                              ▼         ▼         ▼
                                                                            X/Twitter  LinkedIn  Feishu
```

---

## 📂 Project Structure

```
profit-radar/
├── profit_radar.py              # Core analysis engine (CLI)
├── SKILL.md                     # Hermes Agent skill definition
├── README.md                    # This file
├── LICENSE                      # MIT License
│
├── scripts/
│   ├── social_publisher.py      # Multi-platform social publisher
│   └── ...                      # (contributed scripts welcome!)
│
├── sample/
│   └── opportunity-card.md      # Example output card
│
└── wiki/                        # Your Obsidian vault (user-managed)
    └── topics/                  ← Opportunity cards land here
```

---

## 📝 Opportunity Card Format

Each opportunity is a structured Markdown file with YAML frontmatter, designed for Obsidian's graph view and query system:

```yaml
---
type: opportunity
status: actionable    # identified | validating | actionable | completed | abandoned
score: 39/50          # Total of 5 dimensions
created: 2026-05-08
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

Sections: **Signal Summary**, **Demand Validation**, **Technical Feasibility**, **First Action**, **Competitive Landscape**, **Risks**, **Signal Source**.

See [`sample/opportunity-card.md`](sample/opportunity-card.md) for a complete example.

---

## 🤖 Integration with Hermes Agent

Profit Radar is a first-class skill in the [Hermes Agent](https://github.com/NousResearch/hermes) ecosystem. Once registered via `SKILL.md`, you can:

- **Trigger scans naturally**: "Hey Hermes, run profit radar for this week"
- **Query opportunities**: "What's my highest-scoring opportunity right now?"
- **Publish findings**: "Share the cross-border opportunity on LinkedIn"

```yaml
# In your Hermes agent configuration
skills:
  - name: profit-radar
    path: /path/to/profit-radar/SKILL.md
    triggers:
      - "profit scan"
      - "profit analyze"
      - "profit review"
```

---

## ⚙️ Advanced Configuration

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `PROFIT_RADAR_VAULT` | `~/Documents/笔记` | Root path to your knowledge base |
| `PROFIT_RADAR_TOPICS` | `wiki/topics` | Directory for opportunity cards (relative to vault) |
| `PROFIT_RADAR_REPORTS` | `wiki/reports` | Directory for daily reports |
| `PROFIT_RADAR_SCRIPTS` | `system/scripts/learning_butler` | Scripts directory (for learning profile) |
| `FEISHU_WEBHOOK_URL` | — | Webhook for Feishu bot publishing |

### Cron Setup (Weekly Scan)

```cron
# Every Sunday at 10:00 AM
0 10 * * 0 cd /path/to/profit-radar && \
  python3 profit_radar.py scan | \
  jq -r '.prompt' | \
  llm "Analyze these signals" | \
  python3 profit_radar.py analyze >> /var/log/profit-radar.log 2>&1
```

### Custom Scoring Thresholds

Edit the analysis prompt in `profit_radar.py` to adjust scoring:

```python
# Default: only show opportunities with total >= 35 AND tech_match >= 6
# Change to be more aggressive:
# "Only include opportunities with total score >= 25/50"
```

---

## 🧪 Use Cases

- **Indie Hackers / Solopreneurs**: Turn daily reading into a structured opportunity pipeline
- **Product Managers**: Surface market gaps your team is uniquely positioned to fill
- **Investors**: Track signals across your portfolio's domains
- **Researchers**: Identify commercial applications of your research
- **Consultants**: Generate leads from your industry reading

---

## 🛣️ Roadmap

- [ ] **Plugin system** for custom data sources and output targets
- [ ] **Web dashboard** for visual opportunity portfolio management
- [ ] **Historical tracking** — score opportunities over time, detect trends
- [ ] **Automated validation** — suggest landing page copy, customer interview scripts
- [ ] **Competitor monitoring** — alert when new competitors enter tracked opportunity spaces
- [ ] **GitHub Actions workflow** for serverless weekly scans

---

## 🤝 Contributing

Contributions are welcome! This project follows a **service-oriented architecture** — the core engine is intentionally small and modular.

- **Bug reports & feature requests**: Open an issue
- **New data source adapters**: Add a script in `scripts/`
- **Platform publishers**: Extend `scripts/social_publisher.py`
- **Documentation**: PRs welcome for README improvements and examples

Please see the [contributing guidelines](CONTRIBUTING.md) (WIP) for details.

---

## 📄 License

[MIT](LICENSE) — free to use, modify, and distribute. Built as part of the [Hermes Agent](https://github.com/NousResearch/hermes) open-source ecosystem.

---

## 💬 Community

- **Show HN**: We'd love your feedback on [Hacker News](#)
- **ProductHunt**: Upcoming launch — stay tuned
- **Discussions**: Use GitHub Discussions for questions and ideas

---

<div align="center">

**Made with 🧠 by [Nous Research](https://nousresearch.com/)**

*If your daily reading isn't generating business ideas, you're not reading — you're just consuming.*

</div>
