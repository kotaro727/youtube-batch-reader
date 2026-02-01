from unittest.mock import MagicMock, patch

from youtube_batch_reader.transcript import fetch_transcript


@patch("youtube_batch_reader.transcript.TextFormatter")
@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_manual_preferred(mock_api_class, mock_fmt_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api

    mock_transcript = MagicMock()
    mock_fetched = MagicMock()
    mock_transcript.fetch.return_value = mock_fetched

    mock_list = MagicMock()
    mock_list.find_manually_created_transcript.return_value = mock_transcript
    mock_api.list.return_value = mock_list

    mock_fmt_class.return_value.format_transcript.return_value = "Hello world"
    result = fetch_transcript("test_id")

    assert result == "Hello world"
    mock_list.find_manually_created_transcript.assert_called_once()


@patch("youtube_batch_reader.transcript.TextFormatter")
@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_falls_back_to_generated(mock_api_class, mock_fmt_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api

    mock_list = MagicMock()
    mock_list.find_manually_created_transcript.side_effect = Exception("not found")

    mock_transcript = MagicMock()
    mock_fetched = MagicMock()
    mock_transcript.fetch.return_value = mock_fetched
    mock_list.find_generated_transcript.return_value = mock_transcript
    mock_api.list.return_value = mock_list

    mock_fmt_class.return_value.format_transcript.return_value = "Auto text"
    result = fetch_transcript("test_id")

    assert result == "Auto text"


@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_returns_none_when_unavailable(mock_api_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api
    mock_api.list.side_effect = Exception("no transcripts")

    result = fetch_transcript("test_id")
    assert result is None


@patch("youtube_batch_reader.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_returns_none_when_both_fail(mock_api_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api

    mock_list = MagicMock()
    mock_list.find_manually_created_transcript.side_effect = Exception("no manual")
    mock_list.find_generated_transcript.side_effect = Exception("no generated")
    mock_api.list.return_value = mock_list

    result = fetch_transcript("test_id")
    assert result is None
