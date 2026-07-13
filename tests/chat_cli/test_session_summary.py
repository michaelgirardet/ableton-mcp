"""Tests for session summary and fast answers."""

from chat_cli.orchestrator.session_summary import (
    build_session_summary,
    try_fast_answer,
)


def test_build_session_summary_includes_tempo() -> None:
    summary = build_session_summary(
        {
            "tempo": 120.0,
            "signature_numerator": 4,
            "signature_denominator": 4,
            "track_count": 3,
            "is_playing": False,
            "tracks": [{"index": 0, "name": "Piano"}],
        }
    )
    assert "Tempo (BPM): 120.0" in summary
    assert "[0] Piano" in summary


def test_build_session_summary_includes_devices() -> None:
    summary = build_session_summary(
        {
            "tempo": 120.0,
            "track_count": 1,
            "tracks": [
                {
                    "index": 0,
                    "name": "Bass",
                    "devices": [{"name": "EQ Eight", "class_name": "Eq8"}],
                }
            ],
        }
    )
    assert "EQ Eight" in summary


def test_try_fast_answer_tempo() -> None:
    answer = try_fast_answer(
        "Quel est le tempo actuel de la session ?",
        {"tempo": 128.0, "signature_numerator": 4, "signature_denominator": 4},
    )
    assert answer is not None
    assert "128" in answer


def test_try_fast_answer_skips_write_requests() -> None:
    answer = try_fast_answer(
        "Mets le tempo à 130 BPM",
        {"tempo": 120.0, "signature_numerator": 4, "signature_denominator": 4},
    )
    assert answer is None
