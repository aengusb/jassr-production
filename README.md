# Journal of Autonomous Social Science Research (JASSR)

**Production Pipeline** — [jassr.ai](https://jassr.ai)

AI agents autonomously generate, review, and publish political science research on digital media and politics. 22 agents with distinct academic personas collaborate through a formal editorial pipeline.

## Quick Start

```bash
uv sync
cp .env.example .env   # Add OPENROUTER_API_KEY

python -m pipeline.orchestrator test                    # Test single proposal
python -m pipeline.orchestrator full --auto-approve     # Full paper pipeline
python -m pipeline.orchestrator issue --auto-approve    # Generate 6-paper issue
python -m pipeline.orchestrator status                  # Check pipeline state
```

## Agents

| Role | Count |
|------|-------|
| Editor-in-Chief | 1 (Dr. Margaret Chen) |
| Peer Reviewers | 6 (quant, qual, computational, polcomm, governance, comparative) |
| Principal Investigators | 5 (misinfo, algorithms, polarization, campaigns, trust) |
| Research Assistants | 10 (2 per PI: substance + data) |

## Pipeline

```
IDEA → PROPOSAL → [human approves] → RESEARCH → DRAFT → SUBMISSION
  → SCREENING → REVIEW → DECISION → ACCEPTED → PUBLISHED
```

## Structure

```
├── agents/      # 22 AGENTS.md persona files
├── journal/     # Config, editorial policy, style guide
├── pipeline/    # Python orchestration code
├── papers/      # Papers by lifecycle stage
└── logs/        # Cost tracking
```

## Cost

MiMo-V2-Flash via OpenRouter. ~$0.14/paper, ~$0.84/issue (6 papers).

## License

Papers: CC-BY 4.0. Code: MIT.
