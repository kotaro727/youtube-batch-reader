"""Extract video metadata from YouTube playlists and single videos using yt-dlp."""

from __future__ import annotations

import sys
from dataclasses import dataclass

import yt_dlp


@dataclass
class VideoInfo:
    video_id: str
    title: str
    url: str


@dataclass
class PlaylistResult:
    title: str | None
    videos: list[VideoInfo]


def extract_videos(url: str) -> PlaylistResult:
    """Extract video metadata from a YouTube URL (playlist or single video)."""
    ydl_opts = {
        "extract_flat": "in_playlist",
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if info is None:
        print("Error: Could not extract information from the URL.", file=sys.stderr)
        sys.exit(1)

    # Single video
    if "entries" not in info:
        video = VideoInfo(
            video_id=info["id"],
            title=info.get("title", "Untitled"),
            url=f"https://youtu.be/{info['id']}",
        )
        return PlaylistResult(title=None, videos=[video])

    # Playlist
    videos: list[VideoInfo] = []
    for entry in info.get("entries", []):
        if entry is None:
            continue
        videos.append(
            VideoInfo(
                video_id=entry["id"],
                title=entry.get("title", "Untitled"),
                url=f"https://youtu.be/{entry['id']}",
            )
        )

    return PlaylistResult(
        title=info.get("title", "Untitled Playlist"),
        videos=videos,
    )
