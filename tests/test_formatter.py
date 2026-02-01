from youtube_batch_reader.extractor import VideoInfo
from youtube_batch_reader.formatter import build_markdown


def test_build_markdown_single_video():
    video = VideoInfo(video_id="abc123", title="Test Video", url="https://youtu.be/abc123")
    result = build_markdown(None, [(video, "Hello world transcript text.", None)])
    assert "## 1. Test Video (https://youtu.be/abc123)" in result
    assert "Hello world transcript text." in result
    # No playlist header for single video
    assert "プレイリスト:" not in result


def test_build_markdown_playlist():
    videos = [
        (VideoInfo("id1", "First", "https://youtu.be/id1"), "Text one.", None),
        (VideoInfo("id2", "Second", "https://youtu.be/id2"), None, "この動画には字幕がありません"),
    ]
    result = build_markdown("My Playlist", videos)
    assert "# プレイリスト: My Playlist" in result
    assert "## 1. First" in result
    assert "## 2. Second" in result
    assert "この動画には字幕がありません" in result


def test_build_markdown_numbering():
    videos = [
        (VideoInfo(f"id{i}", f"Video {i}", f"https://youtu.be/id{i}"), f"Text {i}", None)
        for i in range(1, 4)
    ]
    result = build_markdown("Test", videos)
    assert "## 1. Video 1" in result
    assert "## 2. Video 2" in result
    assert "## 3. Video 3" in result


def test_build_markdown_separator():
    video = VideoInfo("id1", "Title", "https://youtu.be/id1")
    result = build_markdown(None, [(video, "Some text", None)])
    assert "---" in result


def test_build_markdown_error_fallback():
    video = VideoInfo("id1", "Title", "https://youtu.be/id1")
    result = build_markdown(None, [(video, None, None)])
    assert "字幕を取得できませんでした" in result
