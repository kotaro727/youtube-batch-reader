"""FastAPI web server for youtube-batch-reader."""

from __future__ import annotations

import json
import threading
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.responses import StreamingResponse

from .extractor import VideoInfo, extract_videos
from .formatter import build_markdown
from .transcript import fetch_transcript

import asyncio

# ---------------------------------------------------------------------------
# Job store (in-memory)
# ---------------------------------------------------------------------------

@dataclass
class Job:
    id: str
    status: str = "processing"  # processing | complete | error
    events: list[dict] = field(default_factory=list)
    result: str | None = None
    filename: str | None = None
    created_at: datetime = field(default_factory=datetime.now)


_jobs: dict[str, Job] = {}
_JOB_TTL_SECONDS = 3600  # 1 hour


def _cleanup_old_jobs() -> None:
    now = datetime.now()
    expired = [
        jid for jid, job in _jobs.items()
        if (now - job.created_at).total_seconds() > _JOB_TTL_SECONDS
    ]
    for jid in expired:
        del _jobs[jid]


# ---------------------------------------------------------------------------
# Background processing
# ---------------------------------------------------------------------------

def _process_job(job: Job, url: str) -> None:
    """Run the extract → transcript → format pipeline in a background thread."""
    try:
        job.events.append({"event": "extracting", "message": "動画リストを取得中..."})

        result = extract_videos(url)
        total = len(result.videos)

        if total == 0:
            job.events.append({"event": "error", "message": "動画が見つかりませんでした"})
            job.status = "error"
            return

        job.events.append({
            "event": "extracted",
            "message": f"{total}件の動画が見つかりました",
            "total": total,
        })

        videos_with_transcripts: list[tuple[VideoInfo, str | None, str | None]] = []
        success_count = 0

        for i, video in enumerate(result.videos, start=1):
            tr = fetch_transcript(video.video_id)
            status = "ok" if tr.text else "error"
            if tr.text:
                success_count += 1

            job.events.append({
                "event": "progress",
                "current": i,
                "total": total,
                "title": video.title,
                "status": status,
                "error": tr.error,
            })
            videos_with_transcripts.append((video, tr.text, tr.error))

        markdown = build_markdown(result.title, videos_with_transcripts)
        job.result = markdown

        today = date.today().isoformat()
        safe_title = result.title or "output"
        # Simple filename sanitization
        import re
        safe_title = re.sub(r'[\\/:*?"<>|]', "_", safe_title)
        job.filename = f"{today}_{safe_title}.md"

        failed = total - success_count
        job.events.append({
            "event": "complete",
            "job_id": job.id,
            "total": total,
            "success": success_count,
            "failed": failed,
        })
        job.status = "complete"

    except Exception as e:
        job.events.append({"event": "error", "message": f"予期しないエラーが発生しました: {e}"})
        job.status = "error"


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="YouTube Batch Reader")


class JobRequest(BaseModel):
    url: str


@app.get("/", response_class=HTMLResponse)
async def index():
    html_path = STATIC_DIR / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.post("/api/jobs")
async def create_job(req: JobRequest):
    _cleanup_old_jobs()

    job = Job(id=str(uuid.uuid4()))
    _jobs[job.id] = job

    thread = threading.Thread(target=_process_job, args=(job, req.url), daemon=True)
    thread.start()

    return {"job_id": job.id}


@app.get("/api/jobs/{job_id}")
async def stream_job(job_id: str):
    if job_id not in _jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = _jobs[job_id]

    async def event_stream() -> AsyncGenerator[str, None]:
        sent = 0
        while True:
            # Send any new events
            while sent < len(job.events):
                ev = job.events[sent]
                event_type = ev.get("event", "message")
                data = json.dumps(ev, ensure_ascii=False)
                yield f"event: {event_type}\ndata: {data}\n\n"
                sent += 1

            # If job is done, stop
            if job.status in ("complete", "error"):
                break

            await asyncio.sleep(0.5)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/api/jobs/{job_id}/download")
async def download_job(job_id: str):
    if job_id not in _jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = _jobs[job_id]
    if job.status != "complete" or job.result is None:
        raise HTTPException(status_code=400, detail="Job not complete")

    filename = job.filename or "output.md"

    return StreamingResponse(
        iter([job.result.encode("utf-8")]),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"},
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def start() -> None:
    """Start the web server."""
    print("Starting YouTube Batch Reader server at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
