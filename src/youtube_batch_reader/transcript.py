"""Fetch and clean YouTube video transcripts."""

from __future__ import annotations

from dataclasses import dataclass

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter


@dataclass
class TranscriptResult:
    """Result of a transcript fetch attempt."""

    text: str | None
    error: str | None  # None means success


def fetch_transcript(video_id: str) -> TranscriptResult:
    """Fetch the transcript for a YouTube video.

    Prefers manually created transcripts over auto-generated ones.
    Returns a TranscriptResult with text on success or error message on failure.
    """
    ytt_api = YouTubeTranscriptApi()

    try:
        transcript_list = ytt_api.list(video_id)
    except Exception:
        return TranscriptResult(text=None, error="字幕が無効になっているか、動画が非公開です")

    # Prefer manually created, then auto-generated
    transcript = None
    manual = [t for t in transcript_list if not t.is_generated]
    generated = [t for t in transcript_list if t.is_generated]

    if manual:
        transcript = manual[0]
    elif generated:
        transcript = generated[0]
    else:
        return TranscriptResult(text=None, error="この動画には字幕がありません")

    try:
        fetched = transcript.fetch()
        formatter = TextFormatter()
        text = formatter.format_transcript(fetched)
        return TranscriptResult(text=text, error=None)
    except Exception:
        return TranscriptResult(text=None, error="字幕データの取得中にエラーが発生しました")
