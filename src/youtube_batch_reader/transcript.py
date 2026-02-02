"""Fetch and clean YouTube video transcripts."""

from __future__ import annotations

import sys
from dataclasses import dataclass

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter


@dataclass
class TranscriptResult:
    """Result of a transcript fetch attempt."""

    text: str | None
    error: str | None  # None means success


_IP_BLOCKED_CLASSES = ("IpBlocked", "RequestBlocked")


def _classify_error(e: Exception, phase: str, video_id: str) -> str:
    """Return a user-facing Japanese error message based on exception type."""
    cls = type(e).__name__
    print(f"  DEBUG [{phase}] {video_id}: {cls}: {e}", file=sys.stderr)

    if cls in _IP_BLOCKED_CLASSES:
        return "YouTubeにIPがブロックされています。時間をおいて再試行してください"
    if cls == "TranscriptsDisabled":
        return "この動画では字幕が無効になっています"
    if cls == "NoTranscriptFound":
        return "利用可能な字幕が見つかりませんでした"
    if cls == "VideoUnavailable":
        return "動画が非公開または削除されています"
    if cls == "TooManyRequests":
        return "リクエスト過多です。時間をおいて再試行してください"

    if phase == "list":
        return f"字幕一覧の取得に失敗しました ({cls})"
    return f"字幕データの取得に失敗しました ({cls})"


def fetch_transcript(video_id: str) -> TranscriptResult:
    """Fetch the transcript for a YouTube video.

    Prefers manually created transcripts over auto-generated ones.
    Returns a TranscriptResult with text on success or error message on failure.
    """
    ytt_api = YouTubeTranscriptApi()

    try:
        transcript_list = ytt_api.list(video_id)
    except Exception as e:
        return TranscriptResult(text=None, error=_classify_error(e, "list", video_id))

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
    except Exception as e:
        return TranscriptResult(text=None, error=_classify_error(e, "fetch", video_id))
