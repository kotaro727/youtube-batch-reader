"""Fetch and clean YouTube video transcripts."""

from __future__ import annotations

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter


def fetch_transcript(video_id: str) -> str | None:
    """Fetch the transcript for a YouTube video.

    Prefers manually created transcripts over auto-generated ones.
    Returns plain text with timestamps removed, or None if unavailable.
    """
    ytt_api = YouTubeTranscriptApi()

    try:
        transcript_list = ytt_api.list(video_id)
    except Exception:
        return None

    # Prefer manually created, then auto-generated
    transcript = None
    try:
        transcript = transcript_list.find_manually_created_transcript()
    except Exception:
        try:
            transcript = transcript_list.find_generated_transcript()
        except Exception:
            return None

    try:
        fetched = transcript.fetch()
        formatter = TextFormatter()
        return formatter.format_transcript(fetched)
    except Exception:
        return None
