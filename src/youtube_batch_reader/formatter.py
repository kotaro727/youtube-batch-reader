"""Format video data into Markdown."""

from __future__ import annotations

from pathlib import Path

from .extractor import VideoInfo


def build_markdown(
    playlist_title: str | None,
    videos: list[tuple[VideoInfo, str | None, str | None]],
) -> str:
    """Build a Markdown document from video info and transcripts.

    Each video tuple is (VideoInfo, transcript_text, error_message).
    """
    lines: list[str] = []

    if playlist_title:
        lines.append(f"# プレイリスト: {playlist_title}")
        lines.append("")

    for i, (video, transcript, error) in enumerate(videos, start=1):
        lines.append(f"## {i}. {video.title} ({video.url})")
        lines.append("")

        if transcript:
            lines.append(transcript)
        else:
            lines.append(f"({error or '字幕を取得できませんでした'})")

        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def write_markdown(content: str, output_path: Path) -> None:
    """Write Markdown content to a file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
