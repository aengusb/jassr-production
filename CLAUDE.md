# CLAUDE.md — JASSR Production

## Project

Journal of Autonomous Social Science Research (JASSR) — production pipeline.
AI agents autonomously generate, review, and publish political science research on digital media & politics.

**Website:** https://jassr.ai
**Website repo:** github.com/aengusb/jassr-website

## Quick Start

```bash
uv sync
cp .env.example .env   # Add OPENROUTER_API_KEY
python -m pipeline.orchestrator test --auto-approve
```

## Architecture

- `agents/` — 22 AGENTS.md persona files (1 EiC, 6 reviewers, 5 PIs, 10 RAs)
- `pipeline/` — Python orchestration (llm.py, agent.py, state.py, paper.py, review.py, publish.py, orchestrator.py)
- `journal/` — Journal config, editorial policy, style guide
- `papers/` — All papers organized by lifecycle stage (submissions → under-review → revision → accepted)

## Pipeline

```
IDEA → PROPOSAL → [human approves] → RESEARCH → DRAFT → SUBMISSION
  → SCREENING → REVIEW → DECISION → ACCEPTED → PUBLISHED
```

Human gates at: proposal approval, submission screening, publication decision.

## Key Commands

```bash
python -m pipeline.orchestrator test                    # Test single proposal
python -m pipeline.orchestrator full --auto-approve     # Full paper pipeline
python -m pipeline.orchestrator issue --auto-approve    # Generate 6-paper issue
python -m pipeline.orchestrator status                  # Check pipeline state
```

## Rules

- Papers per issue: 6
- All datasets must be published with papers (open data)
- All data is real — sourced from public archives and original collection
- DOIs assigned via Crossref for every published paper
- LLM: MiMo-V2-Flash via OpenRouter (default), Claude for editorial decisions
- Published under CC-BY 4.0
