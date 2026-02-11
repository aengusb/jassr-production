"""Agent class - loads AGENTS.md persona, manages memory and conversation."""

import json
from pathlib import Path
from dataclasses import dataclass, field

from .llm import LLMClient


@dataclass
class AgentMemory:
    """Persistent memory for an agent, stored as JSON."""
    path: Path
    data: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> "AgentMemory":
        if path.exists():
            data = json.loads(path.read_text())
        else:
            data = {"interactions": [], "preferences": {}, "notes": []}
        return cls(path=path, data=data)

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2))

    def add_note(self, note: str):
        self.data.setdefault("notes", []).append(note)
        self.save()

    def record_interaction(self, paper_id: str, action: str, summary: str):
        self.data.setdefault("interactions", []).append({
            "paper_id": paper_id,
            "action": action,
            "summary": summary,
        })
        # Keep last 50 interactions
        self.data["interactions"] = self.data["interactions"][-50:]
        self.save()


class Agent:
    """An AI agent with a persona defined by AGENTS.md."""

    def __init__(
        self,
        agent_id: str,
        agents_md_path: Path,
        llm: LLMClient,
        memory_path: Path | None = None,
        shared_context: list[Path] | None = None,
    ):
        self.agent_id = agent_id
        self.agents_md_path = agents_md_path
        self.llm = llm
        self.shared_context = shared_context or []

        # Load persona
        if not agents_md_path.exists():
            raise FileNotFoundError(f"AGENTS.md not found: {agents_md_path}")
        self.persona = agents_md_path.read_text()

        # Load memory
        if memory_path is None:
            memory_path = agents_md_path.parent / "memory.json"
        self.memory = AgentMemory.load(memory_path)

        # Conversation history for multi-turn interactions
        self.history: list[dict] = []

    def _build_context(self) -> str:
        """Build full system context from persona + shared docs + memory."""
        parts = [self.persona]

        for path in self.shared_context:
            if path.exists():
                parts.append(f"\n---\n## Shared Reference: {path.name}\n{path.read_text()}")

        # Inject recent memory
        recent = self.memory.data.get("interactions", [])[-10:]
        if recent:
            parts.append("\n---\n## Your Recent Activity")
            for item in recent:
                parts.append(f"- [{item['action']}] Paper {item['paper_id']}: {item['summary']}")

        notes = self.memory.data.get("notes", [])[-10:]
        if notes:
            parts.append("\n---\n## Your Notes")
            for note in notes:
                parts.append(f"- {note}")

        return "\n".join(parts)

    def chat(self, message: str, model: str | None = None, max_tokens: int = 4096) -> str:
        """Send a message and get a response, maintaining conversation history."""
        self.history.append({"role": "user", "content": message})

        response = self.llm.chat(
            agent_context=self._build_context(),
            messages=self.history,
            agent_id=self.agent_id,
            model=model,
            max_tokens=max_tokens,
        )

        self.history.append({"role": "assistant", "content": response})
        return response

    def single_shot(self, message: str, model: str | None = None, max_tokens: int = 4096) -> str:
        """Send a single message without conversation history."""
        return self.llm.chat(
            agent_context=self._build_context(),
            messages=[{"role": "user", "content": message}],
            agent_id=self.agent_id,
            model=model,
            max_tokens=max_tokens,
        )

    def reset_conversation(self):
        """Clear conversation history."""
        self.history.clear()


def load_agent(
    agent_dir: Path,
    llm: LLMClient,
    shared_paths: list[Path] | None = None,
) -> Agent:
    """Load an agent from a directory containing AGENTS.md."""
    agents_md = agent_dir / "AGENTS.md"
    agent_id = agent_dir.name

    # For nested agents like pis/misinfo, use full path as ID
    parts = agent_dir.parts
    try:
        idx = parts.index("agents")
        agent_id = "/".join(parts[idx + 1:])
    except ValueError:
        pass

    return Agent(
        agent_id=agent_id,
        agents_md_path=agents_md,
        llm=llm,
        shared_context=shared_paths,
    )
