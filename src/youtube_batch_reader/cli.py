"""CLI entry point for youtube-batch-reader."""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

from .extractor import VideoInfo, extract_videos
from .formatter import build_markdown, write_markdown
from .transcript import fetch_transcript


def _sanitize_filename(name: str) -> str:
    """Remove filesystem-unsafe characters from a filename."""
    return re.sub(r'[\\/:*?"<>|]', "_", name)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="youtube-batch-reader",
        description="Export YouTube playlist/video transcripts to Markdown.",
    )
    parser.add_argument(
        "url",
        help="YouTube playlist URL or single video URL",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output Markdown file path (default: YYYY-MM-DD_<title>.md)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    # Step 1: Extract video list
    print(f"Extracting video list from: {args.url}", file=sys.stderr)
    result = extract_videos(args.url)

    video_count = len(result.videos)
    if video_count == 0:
        print("Error: No videos found.", file=sys.stderr)
        sys.exit(1)

    label = result.title or "single video"
    print(f"Found {video_count} video(s) in '{label}'", file=sys.stderr)

    # Step 2: Fetch transcripts
    videos_with_transcripts: list[tuple[VideoInfo, str | None]] = []
    skipped = 0

    for i, video in enumerate(result.videos, start=1):
        print(
            f"  [{i}/{video_count}] Fetching transcript: {video.title}",
            file=sys.stderr,
        )
        transcript = fetch_transcript(video.video_id)
        if transcript is None:
            print(
                f"  WARNING: No transcript available for '{video.title}'",
                file=sys.stderr,
            )
            skipped += 1
        videos_with_transcripts.append((video, transcript))

    # Step 3: Build and write Markdown
    markdown = build_markdown(result.title, videos_with_transcripts)

    output_path = args.output
    if output_path is None:
        today = date.today().isoformat()
        safe_title = _sanitize_filename(result.title or "output")
        output_path = Path(f"{today}_{safe_title}.md")

    write_markdown(markdown, output_path)

    # Summary
    print(f"\nDone! Written to: {output_path}", file=sys.stderr)
    if skipped > 0:
        print(
            f"  ({skipped} video(s) had no transcript available)",
            file=sys.stderr,
        )
