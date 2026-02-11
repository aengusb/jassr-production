"""Paper lifecycle management - files, metadata, and stage transitions."""

import json
import shutil
import time
from pathlib import Path
from dataclasses import dataclass

import yaml

from .state import PaperStatus


PAPERS_DIR_MAPPING = {
    PaperStatus.IDEA: "submissions",
    PaperStatus.PROPOSAL: "submissions",
    PaperStatus.APPROVED: "submissions",
    PaperStatus.RESEARCH: "submissions",
    PaperStatus.DRAFT: "submissions",
    PaperStatus.SUBMISSION: "submissions",
    PaperStatus.SCREENING: "under-review",
    PaperStatus.REVIEW_ASSIGNED: "under-review",
    PaperStatus.UNDER_REVIEW: "under-review",
    PaperStatus.DECISION: "under-review",
    PaperStatus.REVISION: "revision",
    PaperStatus.ACCEPTED: "accepted",
    PaperStatus.COPYEDIT: "accepted",
    PaperStatus.PUBLISHED: "accepted",
    PaperStatus.REJECTED: "submissions",
}


@dataclass
class PaperMetadata:
    paper_id: str
    title: str
    authors: list[str]
    abstract: str
    keywords: list[str]
    pi_id: str
    status: str
    created: str
    doi: str | None = None
    volume: int | None = None
    issue: int | None = None

    def to_yaml(self) -> str:
        return yaml.dump({
            "paper_id": self.paper_id,
            "title": self.title,
            "authors": self.authors,
            "abstract": self.abstract,
            "keywords": self.keywords,
            "pi_id": self.pi_id,
            "status": self.status,
            "created": self.created,
            "doi": self.doi,
            "volume": self.volume,
            "issue": self.issue,
        }, default_flow_style=False, sort_keys=False)

    @classmethod
    def from_yaml(cls, text: str) -> "PaperMetadata":
        data = yaml.safe_load(text)
        return cls(**data)


class Paper:
    """Manages a paper's files and metadata through the pipeline."""

    def __init__(self, papers_root: Path, paper_id: str):
        self.papers_root = papers_root
        self.paper_id = paper_id
        self._metadata: PaperMetadata | None = None

    @property
    def current_dir(self) -> Path | None:
        """Find the paper in whichever stage directory it's in."""
        for subdir in ["submissions", "under-review", "revision", "accepted"]:
            path = self.papers_root / subdir / self.paper_id
            if path.exists():
                return path
        return None

    @property
    def metadata_path(self) -> Path | None:
        d = self.current_dir
        return d / "metadata.yaml" if d else None

    @property
    def manuscript_path(self) -> Path | None:
        d = self.current_dir
        return d / "manuscript.md" if d else None

    @property
    def data_dir(self) -> Path | None:
        d = self.current_dir
        if d:
            dd = d / "data"
            dd.mkdir(exist_ok=True)
            return dd
        return None

    def create(self, title: str, pi_id: str, authors: list[str] | None = None) -> Path:
        """Create a new paper in submissions/."""
        paper_dir = self.papers_root / "submissions" / self.paper_id
        paper_dir.mkdir(parents=True, exist_ok=True)
        (paper_dir / "data").mkdir(exist_ok=True)
        (paper_dir / "reviews").mkdir(exist_ok=True)

        metadata = PaperMetadata(
            paper_id=self.paper_id,
            title=title,
            authors=authors or ["HUBRIS", "Aengus Bridgman"],
            abstract="",
            keywords=[],
            pi_id=pi_id,
            status=PaperStatus.IDEA.value,
            created=time.strftime("%Y-%m-%d"),
        )
        (paper_dir / "metadata.yaml").write_text(metadata.to_yaml())
        (paper_dir / "manuscript.md").write_text(f"# {title}\n\n")

        self._metadata = metadata
        return paper_dir

    def load_metadata(self) -> PaperMetadata:
        if self._metadata:
            return self._metadata
        mp = self.metadata_path
        if mp and mp.exists():
            self._metadata = PaperMetadata.from_yaml(mp.read_text())
            return self._metadata
        raise FileNotFoundError(f"No metadata found for paper {self.paper_id}")

    def save_metadata(self, metadata: PaperMetadata):
        mp = self.metadata_path
        if mp:
            mp.write_text(metadata.to_yaml())
            self._metadata = metadata

    def read_manuscript(self) -> str:
        mp = self.manuscript_path
        if mp and mp.exists():
            return mp.read_text()
        return ""

    def write_manuscript(self, content: str):
        mp = self.manuscript_path
        if mp:
            mp.write_text(content)

    def move_to_stage(self, new_status: PaperStatus, volume: int | None = None, issue: int | None = None):
        """Move paper files to the appropriate directory for the new status."""
        current = self.current_dir
        if not current:
            raise FileNotFoundError(f"Paper {self.paper_id} not found")

        target_subdir = PAPERS_DIR_MAPPING[new_status]

        # For accepted papers, organize by volume/issue
        if new_status in (PaperStatus.ACCEPTED, PaperStatus.COPYEDIT, PaperStatus.PUBLISHED) and volume and issue:
            target = self.papers_root / target_subdir / f"vol{volume}-issue{issue}" / self.paper_id
        else:
            target = self.papers_root / target_subdir / self.paper_id

        if current != target:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                shutil.rmtree(target)
            shutil.move(str(current), str(target))

        # Update metadata status
        metadata = self.load_metadata()
        metadata.status = new_status.value
        if volume:
            metadata.volume = volume
        if issue:
            metadata.issue = issue
        self._metadata = None  # Clear cache since dir moved
        # Re-save at new location
        meta_path = target / "metadata.yaml"
        meta_path.write_text(metadata.to_yaml())
        self._metadata = metadata

    def add_review(self, reviewer_id: str, content: str):
        d = self.current_dir
        if not d:
            raise FileNotFoundError(f"Paper {self.paper_id} not found")
        reviews_dir = d / "reviews"
        reviews_dir.mkdir(exist_ok=True)
        (reviews_dir / f"{reviewer_id}.md").write_text(content)

    def get_reviews(self) -> dict[str, str]:
        d = self.current_dir
        if not d:
            return {}
        reviews_dir = d / "reviews"
        if not reviews_dir.exists():
            return {}
        return {
            f.stem: f.read_text()
            for f in sorted(reviews_dir.glob("*.md"))
        }

    def add_decision(self, content: str):
        d = self.current_dir
        if d:
            (d / "decision.md").write_text(content)

    def save_dataset(self, filename: str, content: str, description: str = ""):
        """Save a dataset file with optional README entry."""
        dd = self.data_dir
        if not dd:
            raise FileNotFoundError(f"Paper {self.paper_id} not found")
        (dd / filename).write_text(content)

        # Update data README
        readme = dd / "README.md"
        if readme.exists():
            existing = readme.read_text()
        else:
            existing = f"# Data for {self.paper_id}\n\n"
        existing += f"## {filename}\n{description}\n\n"
        readme.write_text(existing)
