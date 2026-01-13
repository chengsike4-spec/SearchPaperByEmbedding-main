#!/usr/bin/env python3
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import arxiv

# ================== Config ==================

# Define "recent" window in days
RECENT_DAYS = 1095

# Max results pulled from arXiv (before local filtering)
MAX_RESULTS = 500

# Output files
OUTPUT_MD_PATH = Path("rag_timeseries_arxiv.md")
OUTPUT_JSON_PATH = Path("rag_timeseries_arxiv.json")
SAVE_JSON = True

# arXiv categories to narrow the search
CATEGORIES = [
    "cs.LG",
    "stat.ML",
    "cs.AI",
    "cs.CL",
    "eess.SP",
    "eess.SY",
]

# Search terms (used in arXiv query and local filtering)
RAG_TERMS = [
    "retrieval-augmented generation",
    "retrieval augmented generation",
    "retrieval augmented",
]
TIME_SERIES_TERMS = [
    "time series",
    "time-series",
    "timeseries",
    "temporal sequence",
    "temporal data",
]
FORECAST_TERMS = [
    "forecast",
    "forecasting",
    "prediction",
    "predictive",
]

# Build the arXiv query
RAG_QUERY = " OR ".join(
    [f'ti:"{t}" OR abs:"{t}"' for t in RAG_TERMS] + ['ti:RAG OR abs:RAG']
)
TS_QUERY = " OR ".join(
    [f'ti:"{t}" OR abs:"{t}"' for t in TIME_SERIES_TERMS + FORECAST_TERMS]
)
CATEGORY_QUERY = " OR ".join([f"cat:{c}" for c in CATEGORIES])

ARXIV_QUERY = f"({RAG_QUERY}) AND ({TS_QUERY}) AND ({CATEGORY_QUERY})"


# ================== Helpers ==================

def normalize_datetime(value):
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    return None


def contains_any(text: str, keywords) -> bool:
    text_lower = text.lower()
    return any(kw in text_lower for kw in keywords)


def is_rag_related(text: str) -> bool:
    if contains_any(text, [t.lower() for t in RAG_TERMS]):
        return True
    return re.search(r"\brag\b", text, flags=re.IGNORECASE) is not None


def is_timeseries_forecasting(text: str) -> bool:
    text_lower = text.lower()
    has_time_series = contains_any(text_lower, TIME_SERIES_TERMS)
    has_forecast = contains_any(text_lower, FORECAST_TERMS)
    return has_time_series and has_forecast


def fetch_recent_rag_timeseries_papers():
    cutoff = datetime.now(timezone.utc) - timedelta(days=RECENT_DAYS)
    search = arxiv.Search(
        query=ARXIV_QUERY,
        max_results=MAX_RESULTS,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )

    client = arxiv.Client()

    results = []
    total_raw = 0

    for result in client.results(search):
        total_raw += 1

        title = result.title.strip()
        summary = result.summary.strip()
        combined_text = f"{title} {summary}"

        if not is_rag_related(combined_text):
            continue
        if not is_timeseries_forecasting(combined_text):
            continue

        published_dt = normalize_datetime(result.published)
        if published_dt and published_dt < cutoff:
            continue

        paper = {
            "arxiv_id": result.entry_id.split("/")[-1],
            "title": title,
            "summary": summary,
            "authors": [a.name for a in result.authors],
            "published": (
                published_dt.isoformat() if published_dt else str(result.published)
            ),
            "updated": (
                normalize_datetime(result.updated).isoformat()
                if normalize_datetime(result.updated)
                else str(result.updated)
            ),
            "primary_category": result.primary_category,
            "categories": list(result.categories),
            "pdf_url": result.pdf_url,
            "entry_url": result.entry_id,
            "comment": result.comment,
            "journal_ref": result.journal_ref,
            "doi": result.doi,
        }

        results.append(paper)
        print(f"[keep] {paper['arxiv_id']}  {paper['title'][:80]}")

    print(f"\nRaw hits: {total_raw}")
    print(f"After filtering: {len(results)}")

    return results, cutoff


def render_markdown(papers, cutoff):
    lines = []
    lines.append("# arXiv: Recent RAG for Time Series Forecasting")
    lines.append("")
    lines.append(f"- Query: `{ARXIV_QUERY}`")
    lines.append(f"- Recent window: last {RECENT_DAYS} days")
    lines.append(f"- Cutoff (UTC): {cutoff.date().isoformat()}")
    lines.append(f"- Total results: {len(papers)}")
    lines.append("")

    for idx, paper in enumerate(papers, 1):
        lines.append(f"## {idx}. {paper['title']}")
        lines.append(f"- arXiv ID: `{paper['arxiv_id']}`")
        lines.append(f"- Published: {paper['published']}")
        lines.append(f"- Categories: {', '.join(paper['categories'])}")
        lines.append(f"- Authors: {', '.join(paper['authors'])}")
        lines.append(f"- PDF: {paper['pdf_url']}")
        lines.append(f"- Entry: {paper['entry_url']}")
        if paper.get("doi"):
            lines.append(f"- DOI: {paper['doi']}")
        if paper.get("journal_ref"):
            lines.append(f"- Journal ref: {paper['journal_ref']}")
        if paper.get("comment"):
            lines.append(f"- Comment: {paper['comment']}")
        lines.append("")
        lines.append("Abstract:")
        lines.append(paper["summary"])
        lines.append("")

    return "\n".join(lines)


def save_markdown(content, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"\nSaved markdown to: {path.resolve()}")


def save_json(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved JSON to: {path.resolve()}")


if __name__ == "__main__":
    print("ArXiv query:")
    print(ARXIV_QUERY)
    print("\nFetching recent RAG + time series forecasting papers from arXiv...\n")

    papers, cutoff_dt = fetch_recent_rag_timeseries_papers()

    md_content = render_markdown(papers, cutoff_dt)
    save_markdown(md_content, OUTPUT_MD_PATH)

    if SAVE_JSON:
        save_json(papers, OUTPUT_JSON_PATH)
