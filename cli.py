"""Command-line interface for the Social Media RAG project.

Provides utility commands for running demos, ingestion, trend detection,
RAG queries, and launching the Streamlit app.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Optional

import typer
from rich import print
from rich.table import Table

from data_ingestion import SocialMediaIngestion
from data_models import PlatformType, SocialMediaPost
from trend_detection import TrendDetectionEngine

try:
    # RAGSystem imports optional pieces (OpenAI, ChromaDB). Delay import.
    from rag_system import RAGSystem
except Exception:  # pragma: no cover - optional dependency path
    RAGSystem = None  # type: ignore


app = typer.Typer(add_completion=False, help="Social Media RAG utilities")


def _project_root() -> Path:
    return Path(__file__).resolve().parent


def _logs_dir() -> Path:
    p = _project_root() / "logs"
    p.mkdir(parents=True, exist_ok=True)
    return p


@app.command()
def demo() -> None:
    """Run the text-based demo script."""
    from demo import main as demo_main

    demo_main()


@app.command("app")
def run_app(port: int = typer.Option(8501, help="Streamlit port")) -> None:
    """Run the Streamlit app."""
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "streamlit_app.py",
        "--server.port",
        str(port),
    ]
    raise SystemExit(subprocess.call(cmd))


@app.command()
def ingest(
    platform: Optional[str] = typer.Option(
        None, help="Filter to a platform: twitter|reddit"
    ),
    max_posts: int = typer.Option(100, help="Max posts per platform"),
    save: bool = typer.Option(True, help="Save results to logs/ingested_posts.json"),
) -> None:
    """Ingest posts from configured platforms and print a summary."""
    ingestion = SocialMediaIngestion()
    posts: list[SocialMediaPost] = []

    if platform is None or platform.lower() == "twitter":
        posts.extend(ingestion.ingest_twitter_data(max_results=max_posts))
    if platform is None or platform.lower() == "reddit":
        posts.extend(ingestion.ingest_reddit_data(max_posts=max_posts))

    print(f"[bold green]Ingested[/] {len(posts)} posts")

    if save:
        out_path = _logs_dir() / "ingested_posts.json"
        with out_path.open("w", encoding="utf-8") as f:
            json.dump([p.to_dict() for p in posts], f, ensure_ascii=False, indent=2)
        print(f"Saved to {out_path}")

    # Simple table
    table = Table(title="Sample Posts (first 10)")
    table.add_column("Platform")
    table.add_column("Author")
    table.add_column("Likes", justify="right")
    table.add_column("Shares", justify="right")
    table.add_column("Comments", justify="right")
    for p in posts[:10]:
        table.add_row(
            (p.platform.value if p.platform else "-"),
            p.author_username or "-",
            str(p.likes),
            str(p.shares),
            str(p.comments),
        )
    print(table)


@app.command()
def trends(
    input_json: Path = typer.Option(
        _logs_dir() / "ingested_posts.json", help="Path to posts JSON"
    ),
    min_mentions: Optional[int] = typer.Option(None, help="Minimum mentions for trend"),
    time_window_hours: Optional[int] = typer.Option(
        None, help="Time window for analysis"
    ),
) -> None:
    """Detect trends from a JSON file produced by `ingest`."""
    if not input_json.exists():
        print(f"[red]Input not found:[/] {input_json}")
        raise typer.Exit(code=2)

    with input_json.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    def _from_dict(d: dict) -> SocialMediaPost:
        # Minimal reconstruction for analysis use
        p = SocialMediaPost(
            id=d.get("id", ""),
            content=d.get("content", ""),
            author_username=d.get("author_username", ""),
            likes=int(d.get("likes", 0)),
            shares=int(d.get("shares", 0)),
            comments=int(d.get("comments", 0)),
            views=int(d.get("views", 0)),
            hashtags=d.get("hashtags", []) or [],
            mentions=d.get("mentions", []) or [],
        )
        plat = d.get("platform")
        if plat:
            try:
                p.platform = PlatformType(plat)
            except Exception:
                pass
        return p

    posts = [_from_dict(d) for d in raw]
    engine = TrendDetectionEngine()
    detected = engine.detect_trending_topics(
        posts, min_mentions=min_mentions, time_window_hours=time_window_hours
    )
    print(f"[bold green]Detected[/] {len(detected)} trends")
    for t in detected[:10]:
        print(
            f"- {t.topic} [{t.mention_count} mentions] | viral={t.is_viral} | cat={t.category}"
        )


@app.command("query")
def rag_query(query_text: str = typer.Argument(..., help="Your question")) -> None:
    """Run a RAG query against stored data (requires ChromaDB)."""
    if RAGSystem is None:
        print(
            "[yellow]RAGSystem unavailable. Ensure optional dependencies are installed.[/]"
        )
        raise typer.Exit(code=2)

    try:
        rag = RAGSystem()
        result = rag.query_system(query_text)
        print("\n[bold]Answer:[/] ")
        print(result.generated_response)
        print(f"\nConfidence: {result.confidence_score:.2f}")
    except Exception as e:  # pragma: no cover
        print(f"[red]Query failed:[/] {e}")
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":  # pragma: no cover
    main()
