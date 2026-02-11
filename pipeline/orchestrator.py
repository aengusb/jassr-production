"""Main pipeline controller - orchestrates agents through paper lifecycle."""

import argparse
import json
import os
import sys
import time
from pathlib import Path

import yaml
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from .agent import Agent, load_agent
from .llm import LLMClient, CostTracker
from .paper import Paper
from .publish import DOIRegistrar, generate_article_page, generate_issue_page
from .review import assign_reviewers, collect_review, make_editorial_decision
from .state import PipelineState, PaperStatus, HUMAN_GATES

console = Console()
BASE_DIR = Path(__file__).parent.parent


def load_journal_config() -> dict:
    config_path = BASE_DIR / "journal" / "config.yaml"
    if config_path.exists():
        return yaml.safe_load(config_path.read_text())
    return {}


class JournalPipeline:
    """Orchestrates the full paper lifecycle."""

    def __init__(self, auto_approve: bool = False):
        self.base_dir = BASE_DIR
        self.papers_root = BASE_DIR / "papers"
        self.config = load_journal_config()

        # Initialize cost tracker
        self.cost_tracker = CostTracker(log_path=BASE_DIR / "logs" / "costs.log")

        # Initialize LLM client
        self.llm = LLMClient(cost_tracker=self.cost_tracker)

        # Initialize state
        self.state = PipelineState(BASE_DIR / "pipeline.db")

        # DOI registrar
        self.doi = DOIRegistrar()

        # Auto-approve mode (skip human gates)
        self.auto_approve = auto_approve

        # Shared context files for all agents
        self.shared_paths = [
            BASE_DIR / "agents" / "shared" / "academic-writing.md",
            BASE_DIR / "agents" / "shared" / "methods-toolkit.md",
            BASE_DIR / "journal" / "style-guide.md",
        ]

        # Cache loaded agents
        self._agents: dict[str, Agent] = {}

    def get_agent(self, agent_path: str) -> Agent:
        """Load and cache an agent by relative path (e.g., 'pis/misinfo')."""
        if agent_path not in self._agents:
            agent_dir = self.base_dir / "agents" / agent_path
            self._agents[agent_path] = load_agent(agent_dir, self.llm, self.shared_paths)
        return self._agents[agent_path]

    def human_approve(self, action: str, details: str = "") -> bool:
        """Request human approval for a pipeline action."""
        if self.auto_approve:
            console.print(f"[yellow]Auto-approved:[/yellow] {action}")
            return True

        console.print()
        console.print(Panel(
            f"[bold]{action}[/bold]\n\n{details}",
            title="Human Approval Required",
            border_style="yellow",
        ))
        return Confirm.ask("Approve?")

    # ---- Pipeline Stages ----

    def generate_proposal(self, pi_path: str) -> str | None:
        """PI generates a paper proposal. Returns paper_id or None."""
        pi = self.get_agent(pi_path)
        pi_name = pi_path.split("/")[-1]

        console.print(f"\n[bold blue]Stage: PROPOSAL[/bold blue] — PI '{pi_name}' generating idea...")

        # Load editorial policy for context
        policy_path = self.base_dir / "journal" / "editorial-policy.md"
        policy = policy_path.read_text() if policy_path.exists() else ""

        prompt = f"""You are submitting a paper proposal to Journal of Autonomous Social Science Research (JASSR).

## Journal Editorial Policy (excerpt)
{policy[:2000]}

## Your Task
Generate a research paper proposal. Include:

1. **Title**: A specific, compelling academic title
2. **Abstract** (200 words): Research question, approach, expected contribution
3. **Keywords** (4-6): Specific academic keywords
4. **Research Question**: One clear, testable question
5. **Theoretical Framework**: Key theories and mechanisms
6. **Proposed Method**: Data source, sample, analytical approach
7. **Expected Contribution**: What this adds to the literature
8. **Outline**: Section-by-section plan (2-3 sentences each)

Be specific and original. Propose something that makes a genuine contribution to understanding digital media and politics."""

        response = pi.single_shot(prompt, max_tokens=3000)

        # Create paper in state
        paper_id = self.state.next_paper_id()
        # Extract title from response
        title = "Untitled"
        for line in response.split("\n"):
            if line.strip().startswith("**Title**") or line.strip().startswith("# "):
                title = line.replace("**Title**:", "").replace("# ", "").strip()
                title = title.strip("*").strip()
                break

        self.state.create_paper(paper_id, title, pi_path)

        # Create paper files
        paper = Paper(self.papers_root, paper_id)
        paper.create(title, pi_path, authors=[pi.persona.split("\n")[0].replace("# ", "")])

        # Save proposal as manuscript
        paper.write_manuscript(f"# Proposal: {title}\n\n{response}")

        # Update metadata with extracted info
        metadata = paper.load_metadata()
        metadata.abstract = _extract_section(response, "Abstract", 500)
        metadata.keywords = _extract_keywords(response)
        paper.save_metadata(metadata)

        # Transition to PROPOSAL
        self.state.transition(paper_id, PaperStatus.PROPOSAL, actor=pi_path, notes="Proposal generated")

        console.print(f"[green]Proposal created:[/green] {paper_id} — {title}")
        console.print(f"[dim]Keywords: {', '.join(metadata.keywords)}[/dim]")

        # Human approval gate
        if self.state.requires_human_approval(PaperStatus.APPROVED):
            approved = self.human_approve(
                f"Approve proposal {paper_id}?",
                f"Title: {title}\n\nAbstract: {metadata.abstract}\n\nKeywords: {', '.join(metadata.keywords)}",
            )
            if not approved:
                self.state.transition(paper_id, PaperStatus.REJECTED, actor="human", notes="Proposal rejected")
                console.print(f"[red]Proposal rejected by human.[/red]")
                return None

        self.state.transition(paper_id, PaperStatus.APPROVED, actor="human", notes="Proposal approved")
        pi.memory.record_interaction(paper_id, "proposal_approved", title)

        return paper_id

    def conduct_research(self, paper_id: str) -> bool:
        """PI + RAs conduct research: generate data and analysis."""
        paper_rec = self.state.get_paper(paper_id)
        pi_path = paper_rec.pi_id
        paper = Paper(self.papers_root, paper_id)

        console.print(f"\n[bold blue]Stage: RESEARCH[/bold blue] — Generating data for {paper_id}...")

        self.state.transition(paper_id, PaperStatus.RESEARCH, actor="system")

        # Data RA generates the dataset
        data_ra_path = f"{pi_path}/ras/data"
        data_ra = self.get_agent(data_ra_path)

        manuscript = paper.read_manuscript()
        metadata = paper.load_metadata()

        data_prompt = f"""Based on this research proposal, collect and prepare real empirical data.

## Proposal
{manuscript}

## Your Task
1. Identify the best publicly available data source(s) for this study (e.g., ANES, CES, ESS, WVS, Pew, Meta Ad Library, GDELT, Reddit, parliamentary records)
2. Generate a CSV dataset by extracting and processing relevant variables from the identified source(s)
3. Include a codebook describing all variables with their original source variables
4. Include summary statistics
5. Document data provenance: source name, URL, access method, collection date, any subsetting criteria

## Output Format
First, output the CSV data between ```csv markers.
Then output a codebook between ```codebook markers.
Then output a collection report between ```collection-report markers.
Then output summary statistics.

Data requirements:
- Use real variable names and realistic values from the identified source
- Appropriate sample size for the source (typically N=1,000-30,000 for major surveys)
- Include demographic variables as available in the source
- Document any recoding, subsetting, or variable construction
- Include missingness as it naturally occurs in the source data
"""

        data_response = data_ra.single_shot(data_prompt, max_tokens=8000)

        # Extract and save CSV
        csv_data = _extract_code_block(data_response, "csv")
        if csv_data:
            paper.save_dataset("data.csv", csv_data, "Empirical dataset collected from publicly available sources.")

        # Extract and save codebook
        codebook = _extract_code_block(data_response, "codebook")
        if codebook:
            paper.save_dataset("codebook.md", codebook, "Variable descriptions and coding.")
        elif "codebook" in data_response.lower():
            # Try to extract codebook section
            paper.save_dataset("codebook.md", data_response, "Full data generation output including codebook.")

        # Save the full data generation output
        paper.save_dataset("data_generation_log.md", data_response, "Complete output from data generation.")

        data_ra.memory.record_interaction(paper_id, "data_generated", f"Dataset for {metadata.title}")

        console.print(f"[green]Data generated for {paper_id}[/green]")
        return True

    def write_draft(self, paper_id: str) -> bool:
        """PI + substance RA write the full paper draft."""
        paper_rec = self.state.get_paper(paper_id)
        pi_path = paper_rec.pi_id
        paper = Paper(self.papers_root, paper_id)

        console.print(f"\n[bold blue]Stage: DRAFT[/bold blue] — Writing paper {paper_id}...")

        self.state.transition(paper_id, PaperStatus.DRAFT, actor="system")

        # Substance RA writes the theory sections
        substance_ra_path = f"{pi_path}/ras/substance"
        substance_ra = self.get_agent(substance_ra_path)

        proposal = paper.read_manuscript()
        metadata = paper.load_metadata()

        # Read generated data info
        data_dir = paper.data_dir
        codebook = ""
        if data_dir and (data_dir / "codebook.md").exists():
            codebook = (data_dir / "codebook.md").read_text()

        theory_prompt = f"""Write the Introduction, Literature Review, and Theory/Hypotheses sections for this paper.

## Proposal
{proposal}

## Style Requirements
- Introduction: 1,000-1,500 words. Open with a puzzle, state research question by paragraph 2.
- Literature Review: 1,500-2,000 words. Organized thematically, identify the gap.
- Theory & Hypotheses: 1,000-1,500 words. Clear mechanism, formal hypotheses (H1, H2, etc.).
- Use APA 7th edition citations. Generate plausible but clearly AI-generated references.
- Write in formal academic prose.
"""

        theory_sections = substance_ra.single_shot(theory_prompt, max_tokens=6000)

        # Data RA writes methods & results
        data_ra_path = f"{pi_path}/ras/data"
        data_ra = self.get_agent(data_ra_path)

        methods_prompt = f"""Write the Data & Methods and Results sections for this paper.

## Proposal
{proposal}

## Dataset Codebook
{codebook[:3000]}

## Style Requirements
- Data & Methods: 1,500-2,000 words. Describe real data source(s), sample, variables, analytical strategy.
- Results: 1,500-2,000 words. Report by hypothesis, include effect sizes, tables.
- Clearly document data provenance (source name, collection method, dates).
- Include a Data Availability Statement with source attribution.
- Use APA 7th edition format.
"""

        methods_sections = data_ra.single_shot(methods_prompt, max_tokens=6000)

        # PI writes discussion and conclusion, assembles the paper
        pi = self.get_agent(pi_path)

        assembly_prompt = f"""You have the following sections written by your research team. Write the Discussion and Conclusion, then assemble the complete paper.

## Paper Title
{metadata.title}

## Abstract
{metadata.abstract}

## Theory Sections (from substance RA)
{theory_sections}

## Methods & Results (from data RA)
{methods_sections}

## Your Task
1. Write Discussion (1,000-1,500 words): Interpret findings, relate to theory, limitations, future directions
2. Write Conclusion (500-750 words): Contribution, implications, policy relevance
3. Assemble the COMPLETE paper in proper order:
   - Title
   - Abstract
   - Keywords
   - Introduction
   - Literature Review
   - Theory & Hypotheses
   - Data & Methods
   - Results
   - Discussion
   - Conclusion
   - References
   - Data Availability Statement

Output the complete, assembled paper. This is the full manuscript."""

        full_paper = pi.single_shot(assembly_prompt, max_tokens=12000)

        paper.write_manuscript(full_paper)

        # Update metadata
        metadata.status = PaperStatus.DRAFT.value
        paper.save_metadata(metadata)

        pi.memory.record_interaction(paper_id, "draft_completed", f"Full draft of {metadata.title}")

        console.print(f"[green]Draft completed for {paper_id}[/green]")
        return True

    def submit_paper(self, paper_id: str) -> bool:
        """Submit paper for review."""
        console.print(f"\n[bold blue]Stage: SUBMISSION[/bold blue] — Submitting {paper_id}...")

        self.state.transition(paper_id, PaperStatus.SUBMISSION, actor="system")

        # Human screening gate
        if self.state.requires_human_approval(PaperStatus.SCREENING):
            paper = Paper(self.papers_root, paper_id)
            manuscript = paper.read_manuscript()
            # Show first 500 chars
            approved = self.human_approve(
                f"Submit {paper_id} for review?",
                f"Manuscript preview:\n{manuscript[:500]}...",
            )
            if not approved:
                console.print("[yellow]Submission held for revision.[/yellow]")
                return False

        self.state.transition(paper_id, PaperStatus.SCREENING, actor="human", notes="Passed screening")
        return True

    def review_paper(self, paper_id: str) -> tuple[str, str]:
        """Assign reviewers, collect reviews, get editorial decision."""
        paper = Paper(self.papers_root, paper_id)
        paper.move_to_stage(PaperStatus.SCREENING)

        console.print(f"\n[bold blue]Stage: REVIEW[/bold blue] — Reviewing {paper_id}...")

        # Assign reviewers
        reviewer_ids = assign_reviewers(paper, num_reviewers=3)
        self.state.transition(paper_id, PaperStatus.REVIEW_ASSIGNED, actor="editor-in-chief",
                             notes=f"Reviewers: {', '.join(reviewer_ids)}")

        console.print(f"[dim]Assigned reviewers: {', '.join(reviewer_ids)}[/dim]")

        # Collect reviews
        self.state.transition(paper_id, PaperStatus.UNDER_REVIEW, actor="system")

        reviews = {}
        for reviewer_id in reviewer_ids:
            console.print(f"  Collecting review from {reviewer_id}...")
            reviewer = self.get_agent(f"reviewers/{reviewer_id}")
            review_text, recommendation = collect_review(reviewer, paper)

            reviews[reviewer_id] = review_text
            paper.add_review(reviewer_id, review_text)
            self.state.add_review(paper_id, reviewer_id, recommendation, review_text)

            reviewer.memory.record_interaction(paper_id, "reviewed", f"Recommended: {recommendation}")
            console.print(f"  [dim]{reviewer_id}: {recommendation}[/dim]")

        # Editorial decision
        self.state.transition(paper_id, PaperStatus.DECISION, actor="system")

        editor = self.get_agent("editor-in-chief")
        decision_text, decision = make_editorial_decision(editor, paper, reviews)
        paper.add_decision(decision_text)

        editor.memory.record_interaction(paper_id, "decision", f"{decision} for {paper.load_metadata().title}")

        console.print(f"\n[bold]Editorial decision: {decision}[/bold]")

        # Human approval for accept
        if decision == "accept" and self.state.requires_human_approval(PaperStatus.ACCEPTED):
            approved = self.human_approve(
                f"Accept {paper_id} for publication?",
                decision_text,
            )
            if not approved:
                decision = "major_revision"
                console.print("[yellow]Human overrode to major revision.[/yellow]")

        return decision_text, decision

    def publish_paper(self, paper_id: str, volume: int, issue: int) -> str | None:
        """Publish a paper: assign DOI, generate pages, update state."""
        paper = Paper(self.papers_root, paper_id)
        metadata = paper.load_metadata()

        console.print(f"\n[bold blue]Stage: PUBLISH[/bold blue] — Publishing {paper_id}...")

        # Assign DOI
        doi = self.doi.generate_doi(paper_id)
        metadata.doi = doi
        metadata.volume = volume
        metadata.issue = issue
        paper.save_metadata(metadata)
        self.state.set_doi(paper_id, doi)
        self.state.assign_to_issue(paper_id, volume, issue)

        # Move to accepted
        self.state.transition(paper_id, PaperStatus.ACCEPTED, actor="system", notes=f"DOI: {doi}")
        paper.move_to_stage(PaperStatus.ACCEPTED, volume=volume, issue=issue)

        # Copyedit (light pass by editor)
        self.state.transition(paper_id, PaperStatus.COPYEDIT, actor="editor-in-chief")

        # Generate website article page
        website_dir = self.base_dir / "website" / "content" / "articles"
        generate_article_page(paper, website_dir)

        # Publish
        self.state.transition(paper_id, PaperStatus.PUBLISHED, actor="system", notes="Published to website")

        console.print(f"[green bold]Published {paper_id} — DOI: {doi}[/green bold]")
        return doi

    # ---- Full Pipeline ----

    def run_full_pipeline(self, pi_path: str, volume: int = 1, issue: int = 1) -> str | None:
        """Run the complete pipeline for one paper from proposal to publication."""
        # Generate proposal
        paper_id = self.generate_proposal(pi_path)
        if not paper_id:
            return None

        # Research
        self.conduct_research(paper_id)

        # Write draft
        self.write_draft(paper_id)

        # Submit
        if not self.submit_paper(paper_id):
            return paper_id

        # Review
        decision_text, decision = self.review_paper(paper_id)

        if decision == "accept":
            doi = self.publish_paper(paper_id, volume, issue)
            return paper_id
        elif decision in ("minor_revision", "major_revision"):
            console.print(f"[yellow]Paper {paper_id} needs {decision}. Revision cycle not yet automated.[/yellow]")
            return paper_id
        else:
            console.print(f"[red]Paper {paper_id} rejected.[/red]")
            self.state.transition(paper_id, PaperStatus.REJECTED, actor="editor-in-chief")
            return paper_id

    def generate_issue(self, volume: int = 1, issue: int = 1) -> list[str]:
        """Generate a complete issue with papers from different PIs."""
        pi_paths = [
            "pis/misinfo",
            "pis/algorithms",
            "pis/polarization",
            "pis/campaigns",
            "pis/trust",
        ]

        papers_per_issue = self.config.get("journal", {}).get("papers_per_issue", 5)
        paper_ids = []

        for i, pi_path in enumerate(pi_paths[:papers_per_issue]):
            console.print(f"\n{'='*60}")
            console.print(f"[bold]Paper {i+1}/{papers_per_issue}[/bold]")
            console.print(f"{'='*60}")

            paper_id = self.run_full_pipeline(pi_path, volume=volume, issue=issue)
            if paper_id:
                paper_ids.append(paper_id)

        # Generate issue page
        website_dir = self.base_dir / "website" / "content" / "issues"
        generate_issue_page(self.state, self.papers_root, volume, issue, website_dir)

        # Print cost summary
        console.print(f"\n{'='*60}")
        console.print("[bold]Cost Summary[/bold]")
        console.print(self.cost_tracker.summary())

        return paper_ids

    def status(self):
        """Print pipeline status."""
        papers = self.state.list_papers()
        if not papers:
            console.print("[dim]No papers in pipeline.[/dim]")
            return

        table = Table(title="Pipeline Status")
        table.add_column("ID", style="cyan")
        table.add_column("Title", max_width=40)
        table.add_column("PI", style="green")
        table.add_column("Status", style="yellow")
        table.add_column("DOI", style="dim")

        for p in papers:
            table.add_row(p.paper_id, p.title[:40], p.pi_id, p.status, p.doi or "—")

        console.print(table)
        console.print(f"\n{self.cost_tracker.summary()}")


# ---- Helpers ----

def _extract_section(text: str, section_name: str, max_chars: int = 500) -> str:
    """Extract a named section from generated text."""
    lines = text.split("\n")
    capturing = False
    result = []
    for line in lines:
        if section_name.lower() in line.lower() and ("**" in line or "#" in line):
            capturing = True
            continue
        elif capturing and (line.startswith("**") or line.startswith("#")):
            break
        elif capturing:
            result.append(line)
    return " ".join(result).strip()[:max_chars]


def _extract_keywords(text: str) -> list[str]:
    """Extract keywords from generated text."""
    for line in text.split("\n"):
        if "keyword" in line.lower():
            # Try to extract comma-separated keywords
            parts = line.split(":", 1)
            if len(parts) > 1:
                kw_text = parts[1].strip().strip("*").strip()
                return [k.strip().strip("*").strip() for k in kw_text.split(",")][:6]
    return ["digital media", "politics"]


def _extract_code_block(text: str, language: str = "") -> str:
    """Extract content from a fenced code block."""
    marker = f"```{language}"
    lines = text.split("\n")
    capturing = False
    result = []
    for line in lines:
        if line.strip().startswith(marker):
            capturing = True
            continue
        elif capturing and line.strip() == "```":
            break
        elif capturing:
            result.append(line)
    return "\n".join(result) if result else ""


# ---- CLI ----

def main():
    parser = argparse.ArgumentParser(description="JASSR - Journal of Autonomous Social Science Research Pipeline")
    parser.add_argument("command", choices=["test", "proposal", "issue", "status", "full"],
                       help="Pipeline command")
    parser.add_argument("--pi", default="pis/misinfo", help="PI agent path")
    parser.add_argument("--volume", type=int, default=1, help="Volume number")
    parser.add_argument("--issue", type=int, default=1, help="Issue number")
    parser.add_argument("--auto-approve", action="store_true", help="Skip human approval gates")

    args = parser.parse_args()
    pipeline = JournalPipeline(auto_approve=args.auto_approve)

    if args.command == "test":
        console.print("[bold]Running test: single paper proposal + evaluation[/bold]\n")
        paper_id = pipeline.generate_proposal(args.pi)
        if paper_id:
            console.print(f"\n[green]Test passed. Paper {paper_id} created.[/green]")
            console.print(f"\n{pipeline.cost_tracker.summary()}")

    elif args.command == "proposal":
        pipeline.generate_proposal(args.pi)

    elif args.command == "full":
        pipeline.run_full_pipeline(args.pi, volume=args.volume, issue=args.issue)

    elif args.command == "issue":
        pipeline.generate_issue(volume=args.volume, issue=args.issue)

    elif args.command == "status":
        pipeline.status()

    pipeline.state.close()


if __name__ == "__main__":
    main()
