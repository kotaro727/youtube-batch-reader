from unittest.mock import MagicMock, patch

from youtube_batch_reader.transcript import TranscriptResult, fetch_transcript


def _make_transcript(is_generated: bool):
    t = MagicMock()
    t.is_generated = is_generated
    return t


@patch("youtube_batch_reader.transcript.TextFormatter")
@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_manual_preferred(mock_api_class, mock_fmt_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api

    manual = _make_transcript(is_generated=False)
    generated = _make_transcript(is_generated=True)

    mock_list = MagicMock()
    mock_list.__iter__ = lambda self: iter([manual, generated])
    mock_api.list.return_value = mock_list

    mock_fmt_class.return_value.format_transcript.return_value = "Hello world"
    result = fetch_transcript("test_id")

    assert result.text == "Hello world"
    assert result.error is None
    manual.fetch.assert_called_once()
    generated.fetch.assert_not_called()


@patch("youtube_batch_reader.transcript.TextFormatter")
@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_falls_back_to_generated(mock_api_class, mock_fmt_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api

    generated = _make_transcript(is_generated=True)

    mock_list = MagicMock()
    mock_list.__iter__ = lambda self: iter([generated])
    mock_api.list.return_value = mock_list

    mock_fmt_class.return_value.format_transcript.return_value = "Auto text"
    result = fetch_transcript("test_id")

    assert result.text == "Auto text"
    assert result.error is None
    generated.fetch.assert_called_once()


@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_returns_error_when_unavailable(mock_api_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api
    mock_api.list.side_effect = Exception("no transcripts")

    result = fetch_transcript("test_id")
    assert result.text is None
    assert result.error == "字幕が無効になっているか、動画が非公開です"


@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_returns_error_when_empty(mock_api_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api

    mock_list = MagicMock()
    mock_list.__iter__ = lambda self: iter([])
    mock_api.list.return_value = mock_list

    result = fetch_transcript("test_id")
    assert result.text is None
    assert result.error == "この動画には字幕がありません"


@patch("youtube_batch_reader.transcript.TextFormatter")
@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_returns_error_on_fetch_failure(mock_api_class, mock_fmt_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api

    manual = _make_transcript(is_generated=False)
    manual.fetch.side_effect = Exception("fetch failed")

    mock_list = MagicMock()
    mock_list.__iter__ = lambda self: iter([manual])
    mock_api.list.return_value = mock_list

    result = fetch_transcript("test_id")
    assert result.text is None
    assert result.error == "字幕データの取得中にエラーが発生しました"
