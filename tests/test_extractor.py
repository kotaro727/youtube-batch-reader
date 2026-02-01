from unittest.mock import MagicMock, patch

from youtube_batch_reader.extractor import extract_videos


@patch("youtube_batch_reader.extractor.yt_dlp.YoutubeDL")
def test_extract_playlist(mock_ydl_class):
    mock_ydl = MagicMock()
    mock_ydl_class.return_value.__enter__ = MagicMock(return_value=mock_ydl)
    mock_ydl_class.return_value.__exit__ = MagicMock(return_value=False)
    mock_ydl.extract_info.return_value = {
        "title": "Test Playlist",
        "entries": [
            {"id": "vid1", "title": "Video One"},
            {"id": "vid2", "title": "Video Two"},
            None,  # Broken entry should be skipped
        ],
    }
    result = extract_videos("https://youtube.com/playlist?list=PLtest")
    assert result.title == "Test Playlist"
    assert len(result.videos) == 2
    assert result.videos[0].video_id == "vid1"
    assert result.videos[0].title == "Video One"
    assert result.videos[1].video_id == "vid2"


@patch("youtube_batch_reader.extractor.yt_dlp.YoutubeDL")
def test_extract_single_video(mock_ydl_class):
    mock_ydl = MagicMock()
    mock_ydl_class.return_value.__enter__ = MagicMock(return_value=mock_ydl)
    mock_ydl_class.return_value.__exit__ = MagicMock(return_value=False)
    mock_ydl.extract_info.return_value = {
        "id": "single1",
        "title": "Single Video",
    }
    result = extract_videos("https://youtube.com/watch?v=single1")
    assert result.title is None
    assert len(result.videos) == 1
    assert result.videos[0].video_id == "single1"
    assert result.videos[0].url == "https://youtu.be/single1"


@patch("youtube_batch_reader.extractor.yt_dlp.YoutubeDL")
def test_extract_playlist_empty_entries(mock_ydl_class):
    mock_ydl = MagicMock()
    mock_ydl_class.return_value.__enter__ = MagicMock(return_value=mock_ydl)
    mock_ydl_class.return_value.__exit__ = MagicMock(return_value=False)
    mock_ydl.extract_info.return_value = {
        "title": "Empty Playlist",
        "entries": [None, None],
    }
    result = extract_videos("https://youtube.com/playlist?list=PLempty")
    assert result.title == "Empty Playlist"
    assert len(result.videos) == 0
