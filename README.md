# ScholarFlow

**AI Scholarship Manager for GameFi Ecosystems**

ScholarFlow is a multi-agent AI pipeline that automates scholarship program management for GameFi guilds. It scores applicants, monitors performance, detects fraud, calculates payouts, and generates operational reports — all powered by MiMo API.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     ScholarFlow Pipeline                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐                                           │
│  │  Scholar Tracker  │  (deterministic ingestion)                │
│  └────────┬─────────┘                                           │
│           │                                                      │
│           ▼                                                      │
│  ┌──────────────────────────────────────────┐                   │
│  │         asyncio.gather() — PARALLEL       │                   │
│  │  ┌───────────────────┐ ┌───────────────┐ │                   │
│  │  │ Performance Scorer│ │Payout Calculator│ │                   │
│  │  │   (mimo-v2.5)     │ │  (mimo-v2.5)   │ │                   │
│  │  └───────────────────┘ └───────────────┘ │                   │
│  └──────────────────┬───────────────────────┘                   │
│                     │                                            │
│                     ▼                                            │
│  ┌──────────────────┐                                           │
│  │  Fraud Detector   │  (mimo-v2.5pro — deep reasoning)         │
│  └────────┬─────────┘                                           │
│           │                                                      │
│           ▼                                                      │
│  ┌──────────────────┐                                           │
│  │   Ops Reporter    │  (mimo-v2.5 — synthesis)                 │
│  └──────────────────┘                                           │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Agents

| Agent | Model | Role |
|-------|-------|------|
| Scholar Tracker | deterministic | Ingests and validates scholar roster data |
| Performance Scorer | mimo-v2.5 | Scores scholars on win rate, MMR, quests, consistency |
| Payout Calculator | mimo-v2.5 | Calculates split payouts with performance bonuses |
| Fraud Detector | mimo-v2.5pro | Detects account sharing, botting, earnings manipulation |
| Ops Reporter | mimo-v2.5 | Synthesizes all data into actionable recommendations |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
cd scholarflow
uvicorn backend.app:app --reload --port 8000

# Run CLI commands
python -m cli.main evaluate
python -m cli.main report
python -m cli.main demo

# Run tests
pytest tests/ -v

# Open dashboard
open demo.html
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check and agent list |
| `/api/pipeline/run` | GET | Execute full multi-agent pipeline |
| `/api/scholars` | GET | List all scholars |
| `/api/scholars/{id}/performance` | GET | Get scholar performance score |
| `/api/scholars/{id}/payout` | GET | Get scholar payout recommendation |
| `/api/fraud/alerts` | GET | Get all fraud alerts |
| `/api/report` | GET | Get ops report |
| `/api/token-usage` | GET | Get token usage statistics |
| `/dashboard` | GET | Serve demo dashboard |

## Project Structure

```
scholarflow/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── models/
│   │   └── schemas.py         # Pydantic data models
│   └── services/
│       └── pipeline.py        # Multi-agent pipeline orchestration
├── cli/
│   └── main.py                # Click CLI (evaluate/report/demo)
├── tests/
│   └── test_pipeline.py       # 12 tests covering pipeline + API
├── data/
│   └── sample_data.json       # Scholar/earnings/performance data
├── demo.html                  # Static dark GameFi dashboard
├── requirements.txt           # Python dependencies
├── PRD.md                     # Product requirements document
└── README.md                  # This file
```

## MiMo API Integration

ScholarFlow demonstrates real multi-agent orchestration:

- **mimo-v2.5** handles classification, scoring, and tactical recommendations across 3 agents
- **mimo-v2.5pro** handles deeper strategic reasoning for fraud detection and scenario evaluation
- **Parallel execution** via `asyncio.gather()` proves concurrent multi-agent workflows
- **Deterministic mock responses** enable reproducible demos without live API calls
- **Estimated token consumption**: ~8M tokens/day at production scale

### Token Usage Per Pipeline Run

- Scholar Tracker: 0 tokens (deterministic)
- Performance Scorer: ~2,450 tokens (mimo-v2.5)
- Payout Calculator: ~1,980 tokens (mimo-v2.5)
- Fraud Detector: ~3,200 tokens (mimo-v2.5pro)
- Ops Reporter: ~1,850 tokens (mimo-v2.5)
- **Total: ~9,480 tokens per evaluation cycle**

## Key Metrics Tracked

- **Scholar ROI**: Earnings vs. guild investment per scholar
- **Retention**: Consistency scores and activity patterns
- **Fraud Rate**: Percentage of scholars flagged for suspicious activity
- **Payout Fairness**: Split ratio adherence with performance-based bonuses

## Grant Narrative

ScholarFlow is not a generic chatbot wrapper. It demonstrates:

1. **Real multi-agent workflow** — 5 specialized agents with distinct responsibilities
2. **Parallel execution** — Performance and Payout agents run concurrently
3. **Model differentiation** — mimo-v2.5 for tactical work, mimo-v2.5pro for deep reasoning
4. **Clear product utility** — Solves real guild management pain points
5. **Visual outputs** — Dark GameFi dashboard with KPIs, charts, and agent activity feed
6. **Measurable metrics** — Token usage, performance scores, fraud detection rates
7. **Explainable AI** — Every recommendation includes reasoning and confidence

## Tech Stack

- **Backend**: FastAPI + Python 3.11
- **AI Layer**: MiMo API (mimo-v2.5, mimo-v2.5pro)
- **CLI**: Click
- **Models**: Pydantic v2
- **Testing**: pytest + pytest-asyncio
- **Dashboard**: Static HTML/CSS (dark navy + teal #14b8a6)
- **Orchestration**: asyncio with parallel agent execution
