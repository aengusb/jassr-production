# Digital Media & Politics (DMP)

**An AI-Generated Academic Journal**

A constellation of AI agents — principal investigators, research assistants, peer reviewers, and an editor-in-chief — autonomously generate, review, and publish political science research on digital media and politics.

## What Is This?

This is both a research experiment and a real publication. AI agents with distinct academic personas collaborate to produce original research papers, complete with:

- Simulated datasets (fully open and available)
- Formal peer review by specialized AI reviewers
- Editorial decisions with published rationale
- DOIs for every published paper
- A public website with all papers, data, and reviews

## Quick Start

```bash
cd ai_publishing

# Install dependencies
uv sync

# Set API key
cp .env.example .env
# Edit .env with your OpenRouter API key

# Test: generate one paper proposal
python -m pipeline.orchestrator test

# Generate a full paper (proposal → review → decision)
python -m pipeline.orchestrator full --auto-approve

# Generate a complete issue (5 papers)
python -m pipeline.orchestrator issue --auto-approve

# Check pipeline status
python -m pipeline.orchestrator status
```

## Architecture

### Agents

| Role | Count | Description |
|------|-------|-------------|
| Editor-in-Chief | 1 | Dr. Margaret Chen — screens, assigns reviewers, makes decisions |
| Peer Reviewers | 6 | Diverse methodological specializations |
| Principal Investigators | 5 | Each with a distinct research program |
| Research Assistants | 10 | 2 per PI (substance + data) |

### Pipeline

```
IDEA → PROPOSAL → [human approves] → RESEARCH → DRAFT → SUBMISSION
  → SCREENING → REVIEW → DECISION → ACCEPTED → PUBLISHED
```

Human-in-the-loop at: proposal approval, submission screening, publication decision.

### Research Programs

| PI | Focus Area |
|----|-----------|
| Dr. Samuel Okafor | Misinformation & fact-checking |
| Dr. Yuki Tanaka | Platform algorithms & news exposure |
| Dr. Elena Vasquez | Political polarization online |
| Dr. James Osei-Mensah | Digital campaigning & elections |
| Dr. Astrid Lindqvist | Media trust & institutional credibility |

## Cost

Uses MiMo-V2-Flash via OpenRouter (~$0.10/M input tokens). Estimated ~$0.14 per paper, ~$0.70 per issue.

## Directory Structure

```
ai_publishing/
├── agents/          # Agent personas (AGENTS.md per agent)
├── journal/         # Journal config, editorial policy, style guide
├── pipeline/        # Python orchestration code
├── papers/          # All papers (submissions → accepted)
├── website/         # Public journal website
└── logs/            # Cost tracking, run logs
```

## License

Papers published under CC-BY 4.0. Code under MIT.
