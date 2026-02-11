"""SQLite-backed state machine for paper lifecycle."""

import sqlite3
import time
from enum import Enum
from pathlib import Path
from dataclasses import dataclass


class PaperStatus(str, Enum):
    IDEA = "idea"
    PROPOSAL = "proposal"
    APPROVED = "approved"
    RESEARCH = "research"
    DRAFT = "draft"
    SUBMISSION = "submission"
    SCREENING = "screening"
    REVIEW_ASSIGNED = "review_assigned"
    UNDER_REVIEW = "under_review"
    DECISION = "decision"
    REVISION = "revision"
    ACCEPTED = "accepted"
    COPYEDIT = "copyedit"
    PUBLISHED = "published"
    REJECTED = "rejected"


# Valid transitions
TRANSITIONS: dict[PaperStatus, list[PaperStatus]] = {
    PaperStatus.IDEA: [PaperStatus.PROPOSAL],
    PaperStatus.PROPOSAL: [PaperStatus.APPROVED, PaperStatus.REJECTED],
    PaperStatus.APPROVED: [PaperStatus.RESEARCH],
    PaperStatus.RESEARCH: [PaperStatus.DRAFT],
    PaperStatus.DRAFT: [PaperStatus.SUBMISSION],
    PaperStatus.SUBMISSION: [PaperStatus.SCREENING],
    PaperStatus.SCREENING: [PaperStatus.REVIEW_ASSIGNED, PaperStatus.REJECTED],
    PaperStatus.REVIEW_ASSIGNED: [PaperStatus.UNDER_REVIEW],
    PaperStatus.UNDER_REVIEW: [PaperStatus.DECISION],
    PaperStatus.DECISION: [PaperStatus.REVISION, PaperStatus.ACCEPTED, PaperStatus.REJECTED],
    PaperStatus.REVISION: [PaperStatus.SUBMISSION],
    PaperStatus.ACCEPTED: [PaperStatus.COPYEDIT],
    PaperStatus.COPYEDIT: [PaperStatus.PUBLISHED],
    PaperStatus.PUBLISHED: [],
    PaperStatus.REJECTED: [],
}

# Stages requiring human approval
HUMAN_GATES = {
    PaperStatus.APPROVED,    # Proposal → Approved requires human greenlight
    PaperStatus.SCREENING,   # Quick human scan before review
    PaperStatus.ACCEPTED,    # Final publication decision
}


@dataclass
class PaperRecord:
    paper_id: str
    title: str
    pi_id: str
    status: str
    created_at: float
    updated_at: float
    volume: int | None = None
    issue: int | None = None
    doi: str | None = None
    metadata: str = "{}"


class PipelineState:
    """Manages paper state in SQLite."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS papers (
                paper_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                pi_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'idea',
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                volume INTEGER,
                issue INTEGER,
                doi TEXT,
                metadata TEXT DEFAULT '{}'
            );

            CREATE TABLE IF NOT EXISTS transitions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paper_id TEXT NOT NULL,
                from_status TEXT NOT NULL,
                to_status TEXT NOT NULL,
                timestamp REAL NOT NULL,
                actor TEXT,
                notes TEXT,
                FOREIGN KEY (paper_id) REFERENCES papers(paper_id)
            );

            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paper_id TEXT NOT NULL,
                reviewer_id TEXT NOT NULL,
                recommendation TEXT,
                content TEXT,
                timestamp REAL NOT NULL,
                FOREIGN KEY (paper_id) REFERENCES papers(paper_id)
            );

            CREATE INDEX IF NOT EXISTS idx_papers_status ON papers(status);
            CREATE INDEX IF NOT EXISTS idx_transitions_paper ON transitions(paper_id);
            CREATE INDEX IF NOT EXISTS idx_reviews_paper ON reviews(paper_id);
        """)
        self.conn.commit()

    def create_paper(self, paper_id: str, title: str, pi_id: str) -> PaperRecord:
        now = time.time()
        self.conn.execute(
            "INSERT INTO papers (paper_id, title, pi_id, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (paper_id, title, pi_id, PaperStatus.IDEA.value, now, now),
        )
        self.conn.commit()
        return self.get_paper(paper_id)

    def get_paper(self, paper_id: str) -> PaperRecord:
        row = self.conn.execute("SELECT * FROM papers WHERE paper_id = ?", (paper_id,)).fetchone()
        if not row:
            raise ValueError(f"Paper not found: {paper_id}")
        return PaperRecord(**dict(row))

    def list_papers(self, status: PaperStatus | None = None) -> list[PaperRecord]:
        if status:
            rows = self.conn.execute("SELECT * FROM papers WHERE status = ? ORDER BY updated_at DESC", (status.value,)).fetchall()
        else:
            rows = self.conn.execute("SELECT * FROM papers ORDER BY updated_at DESC").fetchall()
        return [PaperRecord(**dict(r)) for r in rows]

    def transition(self, paper_id: str, to_status: PaperStatus, actor: str = "system", notes: str = "") -> PaperRecord:
        paper = self.get_paper(paper_id)
        current = PaperStatus(paper.status)

        valid = TRANSITIONS.get(current, [])
        if to_status not in valid:
            raise ValueError(f"Invalid transition: {current.value} → {to_status.value}. Valid: {[s.value for s in valid]}")

        now = time.time()
        self.conn.execute(
            "UPDATE papers SET status = ?, updated_at = ? WHERE paper_id = ?",
            (to_status.value, now, paper_id),
        )
        self.conn.execute(
            "INSERT INTO transitions (paper_id, from_status, to_status, timestamp, actor, notes) VALUES (?, ?, ?, ?, ?, ?)",
            (paper_id, current.value, to_status.value, now, actor, notes),
        )
        self.conn.commit()
        return self.get_paper(paper_id)

    def set_doi(self, paper_id: str, doi: str):
        self.conn.execute("UPDATE papers SET doi = ?, updated_at = ? WHERE paper_id = ?", (doi, time.time(), paper_id))
        self.conn.commit()

    def assign_to_issue(self, paper_id: str, volume: int, issue: int):
        self.conn.execute(
            "UPDATE papers SET volume = ?, issue = ?, updated_at = ? WHERE paper_id = ?",
            (volume, issue, time.time(), paper_id),
        )
        self.conn.commit()

    def add_review(self, paper_id: str, reviewer_id: str, recommendation: str, content: str):
        self.conn.execute(
            "INSERT INTO reviews (paper_id, reviewer_id, recommendation, content, timestamp) VALUES (?, ?, ?, ?, ?)",
            (paper_id, reviewer_id, recommendation, content, time.time()),
        )
        self.conn.commit()

    def get_reviews(self, paper_id: str) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM reviews WHERE paper_id = ? ORDER BY timestamp", (paper_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    def get_history(self, paper_id: str) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM transitions WHERE paper_id = ? ORDER BY timestamp", (paper_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    def requires_human_approval(self, to_status: PaperStatus) -> bool:
        return to_status in HUMAN_GATES

    def next_paper_id(self, year: int = 2026) -> str:
        row = self.conn.execute(
            "SELECT COUNT(*) as cnt FROM papers WHERE paper_id LIKE ?", (f"{year}-%",)
        ).fetchone()
        count = row["cnt"] + 1
        return f"{year}-{count:03d}"

    def close(self):
        self.conn.close()
