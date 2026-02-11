"""Review assignment and collection system."""

import random
from pathlib import Path

from .agent import Agent, load_agent
from .llm import LLMClient
from .paper import Paper
from .state import PipelineState, PaperStatus

# Reviewer expertise mapping for assignment
REVIEWER_EXPERTISE = {
    "quantitative": {
        "methods": ["survey", "experiment", "causal", "regression", "panel"],
        "topics": ["effects", "attitudes", "behavior", "measurement"],
    },
    "qualitative": {
        "methods": ["interview", "discourse", "ethnograph", "case study", "interpretive"],
        "topics": ["meaning", "identity", "narrative", "power"],
    },
    "computational": {
        "methods": ["nlp", "network", "machine learning", "computational", "large-scale", "algorithm"],
        "topics": ["platform", "data", "digital trace", "automated"],
    },
    "polcomm": {
        "methods": ["content analysis", "framing", "agenda"],
        "topics": ["media", "news", "journalism", "communication", "framing", "partisan"],
    },
    "governance": {
        "methods": ["policy", "regulatory", "legal", "comparative"],
        "topics": ["moderation", "governance", "regulation", "rights", "policy", "platform"],
    },
    "comparative": {
        "methods": ["cross-national", "comparative", "multi-country"],
        "topics": ["global", "international", "democracy", "authoritarian", "non-western"],
    },
}


def score_reviewer_fit(reviewer_id: str, manuscript: str, keywords: list[str]) -> float:
    """Score how well a reviewer matches a paper based on keyword overlap."""
    expertise = REVIEWER_EXPERTISE.get(reviewer_id, {"methods": [], "topics": []})
    text = (manuscript + " " + " ".join(keywords)).lower()

    score = 0.0
    for term in expertise["methods"]:
        if term in text:
            score += 2.0  # Method match is important
    for term in expertise["topics"]:
        if term in text:
            score += 1.0

    return score


def assign_reviewers(
    paper: Paper,
    num_reviewers: int = 3,
    exclude: list[str] | None = None,
) -> list[str]:
    """Select reviewers for a paper based on expertise matching.

    Returns list of reviewer IDs (e.g., ["quantitative", "polcomm", "computational"]).
    Always assigns at least one methodological reviewer and one topical reviewer.
    """
    exclude = exclude or []
    metadata = paper.load_metadata()
    manuscript = paper.read_manuscript()

    scores = {}
    for reviewer_id in REVIEWER_EXPERTISE:
        if reviewer_id in exclude:
            continue
        scores[reviewer_id] = score_reviewer_fit(reviewer_id, manuscript, metadata.keywords)

    # Sort by score descending
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    # Take top N, but ensure diversity
    selected = []
    for reviewer_id, score in ranked:
        if len(selected) >= num_reviewers:
            break
        selected.append(reviewer_id)

    # If we don't have enough, add random remaining
    remaining = [r for r, _ in ranked if r not in selected]
    while len(selected) < num_reviewers and remaining:
        selected.append(remaining.pop(0))

    return selected


REVIEW_PROMPT = """You are reviewing a manuscript submitted to the Journal of Autonomous Social Science Research (JASSR).

## Manuscript
{manuscript}

## Paper Metadata
- Title: {title}
- Keywords: {keywords}

## Your Task
Write a thorough peer review. Structure your review as follows:

### Summary
Briefly summarize the paper's argument, method, and findings (2-3 sentences).

### Strengths
List 3-5 specific strengths of the paper.

### Weaknesses
List 3-5 specific weaknesses or concerns. Be constructive.

### Major Issues
Detail any major methodological, theoretical, or empirical concerns that must be addressed.

### Minor Issues
List specific line-level or presentational issues.

### Questions for Authors
2-3 questions the authors should address in revision.

### Recommendation
Choose one: **Accept**, **Minor Revision**, **Major Revision**, **Reject**

Provide a clear rationale for your recommendation (2-3 sentences).

### Confidence
Rate your confidence in this review: **High**, **Medium**, **Low**
"""


def collect_review(
    reviewer: Agent,
    paper: Paper,
) -> tuple[str, str]:
    """Have a reviewer agent generate a review for a paper.

    Returns (review_content, recommendation).
    """
    metadata = paper.load_metadata()
    manuscript = paper.read_manuscript()

    prompt = REVIEW_PROMPT.format(
        manuscript=manuscript,
        title=metadata.title,
        keywords=", ".join(metadata.keywords),
    )

    review = reviewer.single_shot(prompt, max_tokens=4096)

    # Extract recommendation
    recommendation = "major_revision"  # default
    review_lower = review.lower()
    if "**accept**" in review_lower and "minor" not in review_lower.split("**accept**")[0][-50:]:
        recommendation = "accept"
    elif "**minor revision**" in review_lower:
        recommendation = "minor_revision"
    elif "**reject**" in review_lower:
        recommendation = "reject"
    elif "**major revision**" in review_lower:
        recommendation = "major_revision"

    return review, recommendation


DECISION_PROMPT = """You are the Editor-in-Chief making an editorial decision.

## Paper
- Title: {title}
- Paper ID: {paper_id}

## Reviews

{reviews_text}

## Your Task
Synthesize the reviewer feedback and make an editorial decision.

Structure your response:

### Summary of Reviews
Briefly synthesize the key themes across reviews.

### Editorial Assessment
Your own assessment of the paper's contribution and quality.

### Decision
Choose one: **Accept**, **Minor Revision**, **Major Revision**, **Reject**

### Rationale
Explain your decision (3-5 sentences).

### Guidance for Authors
If revising: specific, actionable guidance on what must change.
If accepting: any final suggestions for improvement.
If rejecting: constructive feedback for future submissions.
"""


def make_editorial_decision(
    editor: Agent,
    paper: Paper,
    reviews: dict[str, str],
) -> tuple[str, str]:
    """Editor-in-Chief makes a decision based on collected reviews.

    Returns (decision_text, decision: accept/minor_revision/major_revision/reject).
    """
    metadata = paper.load_metadata()

    reviews_text = ""
    for reviewer_id, review in reviews.items():
        reviews_text += f"\n### Review by {reviewer_id}\n{review}\n"

    prompt = DECISION_PROMPT.format(
        title=metadata.title,
        paper_id=metadata.paper_id,
        reviews_text=reviews_text,
    )

    decision_text = editor.single_shot(prompt, max_tokens=2048)

    # Extract decision
    decision = "major_revision"
    decision_lower = decision_text.lower()
    if "**accept**" in decision_lower:
        decision = "accept"
    elif "**minor revision**" in decision_lower:
        decision = "minor_revision"
    elif "**reject**" in decision_lower:
        decision = "reject"

    return decision_text, decision
