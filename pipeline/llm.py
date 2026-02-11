"""OpenRouter API client with token tracking and cost monitoring."""

import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

import httpx

# Cost per million tokens (USD) by model
MODEL_COSTS = {
    "xiaomi/mimo-v2-flash": {"input": 0.10, "output": 0.30},
    "anthropic/claude-sonnet-4": {"input": 3.00, "output": 15.00},
    "anthropic/claude-haiku-4": {"input": 0.80, "output": 4.00},
}

DEFAULT_MODEL = "xiaomi/mimo-v2-flash"


@dataclass
class TokenUsage:
    """Tracks token usage for a single API call."""
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    agent_id: str
    timestamp: float


@dataclass
class CostTracker:
    """Aggregates token usage across all API calls."""
    log_path: Path
    usage: list[TokenUsage] = field(default_factory=list)

    def record(self, usage: TokenUsage):
        self.usage.append(usage)
        self._append_log(usage)

    def _append_log(self, usage: TokenUsage):
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.log_path, "a") as f:
            f.write(json.dumps({
                "model": usage.model,
                "input_tokens": usage.input_tokens,
                "output_tokens": usage.output_tokens,
                "cost_usd": usage.cost_usd,
                "agent_id": usage.agent_id,
                "timestamp": usage.timestamp,
            }) + "\n")

    def total_cost(self) -> float:
        return sum(u.cost_usd for u in self.usage)

    def cost_by_agent(self) -> dict[str, float]:
        costs: dict[str, float] = {}
        for u in self.usage:
            costs[u.agent_id] = costs.get(u.agent_id, 0) + u.cost_usd
        return costs

    def summary(self) -> str:
        total_in = sum(u.input_tokens for u in self.usage)
        total_out = sum(u.output_tokens for u in self.usage)
        lines = [
            f"Total calls: {len(self.usage)}",
            f"Total tokens: {total_in:,} in / {total_out:,} out",
            f"Total cost: ${self.total_cost():.4f}",
            "",
            "By agent:",
        ]
        for agent_id, cost in sorted(self.cost_by_agent().items()):
            agent_calls = [u for u in self.usage if u.agent_id == agent_id]
            lines.append(f"  {agent_id}: ${cost:.4f} ({len(agent_calls)} calls)")
        return "\n".join(lines)


def _calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    costs = MODEL_COSTS.get(model, MODEL_COSTS[DEFAULT_MODEL])
    return (input_tokens * costs["input"] + output_tokens * costs["output"]) / 1_000_000


class LLMClient:
    """Model-agnostic LLM client via OpenRouter."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        api_key: str | None = None,
        cost_tracker: CostTracker | None = None,
    ):
        self.model = model
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        self.base_url = "https://openrouter.ai/api/v1"
        self.cost_tracker = cost_tracker

    def chat(
        self,
        agent_context: str,
        messages: list[dict],
        agent_id: str = "unknown",
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """Send a chat completion request.

        Args:
            agent_context: AGENTS.md content prepended as system message.
            messages: Conversation messages [{"role": "user", "content": "..."}].
            agent_id: Identifier for cost tracking.
            model: Override model for this call.
            temperature: Sampling temperature.
            max_tokens: Maximum output tokens.

        Returns:
            Assistant response text.
        """
        use_model = model or self.model

        full_messages = [
            {"role": "system", "content": agent_context},
            *messages,
        ]

        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/aengusb/ai-journal",
                "X-Title": "AI Academic Journal",
            },
            json={
                "model": use_model,
                "messages": full_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
            timeout=120.0,
        )
        response.raise_for_status()
        data = response.json()

        # Extract response
        content = data["choices"][0]["message"]["content"]

        # Track usage
        if self.cost_tracker and "usage" in data:
            usage = data["usage"]
            input_tokens = usage.get("prompt_tokens", 0)
            output_tokens = usage.get("completion_tokens", 0)
            cost = _calculate_cost(use_model, input_tokens, output_tokens)
            self.cost_tracker.record(TokenUsage(
                model=use_model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost,
                agent_id=agent_id,
                timestamp=time.time(),
            ))

        return content
