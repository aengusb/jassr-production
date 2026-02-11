"""Publishing pipeline - DOI registration, PDF generation, website deployment."""

import json
import os
import subprocess
import time
from pathlib import Path

import httpx
import yaml

from .paper import Paper, PaperMetadata
from .state import PipelineState, PaperStatus


class DOIRegistrar:
    """Register DOIs via Crossref."""

    def __init__(self, prefix: str | None = None, username: str | None = None, password: str | None = None):
        self.prefix = prefix or os.environ.get("CROSSREF_DOI_PREFIX", "")
        self.username = username or os.environ.get("CROSSREF_USERNAME", "")
        self.password = password or os.environ.get("CROSSREF_PASSWORD", "")
        self.deposit_url = "https://doi.crossref.org/servlet/deposit"

    def generate_doi(self, paper_id: str) -> str:
        """Generate a DOI string for a paper."""
        if not self.prefix:
            # Use a placeholder DOI format until Crossref is set up
            return f"10.XXXXX/jassr.{paper_id}"
        return f"{self.prefix}/jassr.{paper_id}"

    def build_crossref_xml(self, metadata: PaperMetadata, journal_config: dict) -> str:
        """Build Crossref deposit XML for a paper."""
        journal = journal_config.get("journal", {})
        doi = metadata.doi or self.generate_doi(metadata.paper_id)

        authors_xml = ""
        for i, author in enumerate(metadata.authors):
            seq = "first" if i == 0 else "additional"
            # Simple name parsing
            parts = author.split()
            given = " ".join(parts[:-1]) if len(parts) > 1 else parts[0]
            surname = parts[-1] if len(parts) > 1 else author
            authors_xml += f"""
                <person_name sequence="{seq}" contributor_role="author">
                    <given_name>{given}</given_name>
                    <surname>{surname}</surname>
                </person_name>"""

        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<doi_batch xmlns="http://www.crossref.org/schema/5.3.1" version="5.3.1">
  <head>
    <doi_batch_id>dmp-{metadata.paper_id}-{int(time.time())}</doi_batch_id>
    <timestamp>{int(time.time())}</timestamp>
    <depositor>
      <depositor_name>{journal.get('name', 'JASSR')}</depositor_name>
      <email_address>journal@jassr.ai</email_address>
    </depositor>
    <registrant>{journal.get('name', 'Journal of Autonomous Social Science Research')}</registrant>
  </head>
  <body>
    <journal>
      <journal_metadata>
        <full_title>{journal.get('name', 'Journal of Autonomous Social Science Research')}</full_title>
        <abbrev_title>{journal.get('abbreviation', 'JASSR')}</abbrev_title>
      </journal_metadata>
      <journal_issue>
        <publication_date media_type="online">
          <year>{metadata.created[:4]}</year>
        </publication_date>
        <journal_volume><volume>{metadata.volume or 1}</volume></journal_volume>
        <issue>{metadata.issue or 1}</issue>
      </journal_issue>
      <journal_article publication_type="full_text">
        <titles><title>{metadata.title}</title></titles>
        <contributors>{authors_xml}
        </contributors>
        <publication_date media_type="online">
          <year>{metadata.created[:4]}</year>
        </publication_date>
        <doi_data>
          <doi>{doi}</doi>
          <resource>https://jassr.ai/articles/{metadata.paper_id}</resource>
        </doi_data>
      </journal_article>
    </journal>
  </body>
</doi_batch>"""
        return xml

    def register(self, metadata: PaperMetadata, journal_config: dict) -> str:
        """Register a DOI with Crossref. Returns the DOI string."""
        doi = self.generate_doi(metadata.paper_id)

        if not self.username or not self.password:
            print(f"[DOI] Crossref credentials not configured. Assigned placeholder DOI: {doi}")
            return doi

        xml = self.build_crossref_xml(metadata, journal_config)

        response = httpx.post(
            self.deposit_url,
            data={
                "operation": "doMDUpload",
                "login_id": self.username,
                "login_passwd": self.password,
            },
            files={"fname": ("deposit.xml", xml, "application/xml")},
            timeout=30.0,
        )

        if response.status_code == 200:
            print(f"[DOI] Registered: {doi}")
        else:
            print(f"[DOI] Registration failed ({response.status_code}): {response.text}")
            print(f"[DOI] Using placeholder DOI: {doi}")

        return doi


def generate_article_page(paper: Paper, output_dir: Path) -> Path:
    """Generate a markdown article page for the website."""
    metadata = paper.load_metadata()
    manuscript = paper.read_manuscript()
    reviews = paper.get_reviews()

    output_dir.mkdir(parents=True, exist_ok=True)
    article_dir = output_dir / metadata.paper_id

    article_dir.mkdir(parents=True, exist_ok=True)

    # Main article page
    frontmatter = {
        "title": metadata.title,
        "authors": metadata.authors,
        "abstract": metadata.abstract,
        "keywords": metadata.keywords,
        "doi": metadata.doi,
        "volume": metadata.volume,
        "issue": metadata.issue,
        "date": metadata.created,
        "paper_id": metadata.paper_id,
    }

    article_content = f"""---
{yaml.dump(frontmatter, default_flow_style=False, sort_keys=False)}---

{manuscript}

---

## Data Availability

All datasets and analysis code for this paper are available in the [data repository](/articles/{metadata.paper_id}/data/).

## How to Cite

{_format_citation(metadata)}

## DOI

[{metadata.doi}](https://doi.org/{metadata.doi})
"""
    (article_dir / "index.md").write_text(article_content)

    # Copy data directory
    paper_data = paper.data_dir
    if paper_data and paper_data.exists():
        import shutil
        data_dest = article_dir / "data"
        if data_dest.exists():
            shutil.rmtree(data_dest)
        shutil.copytree(paper_data, data_dest)

    # Open peer review (published reviews)
    if reviews:
        reviews_content = f"# Peer Reviews for: {metadata.title}\n\n"
        reviews_content += "*This journal practices open peer review. All reviews are published alongside the article.*\n\n"
        for reviewer_id, review in reviews.items():
            reviews_content += f"---\n\n## Review by {reviewer_id}\n\n{review}\n\n"
        (article_dir / "reviews.md").write_text(reviews_content)

    return article_dir


def _format_citation(metadata: PaperMetadata) -> str:
    authors = ", ".join(metadata.authors)
    year = metadata.created[:4]
    vol = metadata.volume or 1
    issue = metadata.issue or 1
    return f'{authors} ({year}). {metadata.title}. *Journal of Autonomous Social Science Research*, {vol}({issue}). https://doi.org/{metadata.doi}'


def generate_issue_page(
    state: PipelineState,
    papers_root: Path,
    volume: int,
    issue: int,
    output_dir: Path,
) -> Path:
    """Generate an issue landing page listing all papers."""
    papers = state.list_papers(PaperStatus.PUBLISHED)
    issue_papers = [p for p in papers if p.volume == volume and p.issue == issue]

    content = f"""---
title: "Volume {volume}, Issue {issue}"
volume: {volume}
issue: {issue}
---

# Journal of Autonomous Social Science Research — Volume {volume}, Issue {issue}

"""
    for p in issue_papers:
        paper = Paper(papers_root, p.paper_id)
        metadata = paper.load_metadata()
        content += f"""## [{metadata.title}](/articles/{p.paper_id}/)

**Authors:** {', '.join(metadata.authors)}

**Abstract:** {metadata.abstract}

**DOI:** [{p.doi}](https://doi.org/{p.doi})

---

"""

    issue_dir = output_dir / f"vol{volume}-issue{issue}"
    issue_dir.mkdir(parents=True, exist_ok=True)
    (issue_dir / "index.md").write_text(content)
    return issue_dir
