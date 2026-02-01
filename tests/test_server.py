import time
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from youtube_batch_reader.extractor import PlaylistResult, VideoInfo
from youtube_batch_reader.server import app
from youtube_batch_reader.transcript import TranscriptResult

client = TestClient(app)


def test_index_returns_html():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "YouTube Batch Reader" in resp.text


@patch("youtube_batch_reader.server.fetch_transcript")
@patch("youtube_batch_reader.server.extract_videos")
def test_create_job_and_stream(mock_extract, mock_fetch):
    mock_extract.return_value = PlaylistResult(
        title="Test",
        videos=[VideoInfo("v1", "Video 1", "https://youtu.be/v1")],
    )
    mock_fetch.return_value = TranscriptResult(text="Hello", error=None)

    # Create job
    resp = client.post("/api/jobs", json={"url": "https://youtube.com/watch?v=v1"})
    assert resp.status_code == 200
    job_id = resp.json()["job_id"]
    assert job_id

    # Wait for background thread to finish
    time.sleep(1)

    # Stream events
    resp = client.get(f"/api/jobs/{job_id}")
    assert resp.status_code == 200
    body = resp.text
    assert "extracting" in body
    assert "complete" in body


@patch("youtube_batch_reader.server.fetch_transcript")
@patch("youtube_batch_reader.server.extract_videos")
def test_download_after_complete(mock_extract, mock_fetch):
    mock_extract.return_value = PlaylistResult(
        title="DL Test",
        videos=[VideoInfo("v1", "Video 1", "https://youtu.be/v1")],
    )
    mock_fetch.return_value = TranscriptResult(text="Transcript text", error=None)

    resp = client.post("/api/jobs", json={"url": "https://youtube.com/watch?v=v1"})
    job_id = resp.json()["job_id"]

    time.sleep(1)

    resp = client.get(f"/api/jobs/{job_id}/download")
    assert resp.status_code == 200
    assert "Transcript text" in resp.text
    assert "attachment" in resp.headers.get("content-disposition", "")


def test_download_not_found():
    resp = client.get("/api/jobs/nonexistent/download")
    assert resp.status_code == 404


@patch("youtube_batch_reader.server.extract_videos")
def test_job_error_when_no_videos(mock_extract):
    mock_extract.return_value = PlaylistResult(title="Empty", videos=[])

    resp = client.post("/api/jobs", json={"url": "https://youtube.com/watch?v=bad"})
    job_id = resp.json()["job_id"]

    time.sleep(1)

    resp = client.get(f"/api/jobs/{job_id}")
    assert "error" in resp.text
