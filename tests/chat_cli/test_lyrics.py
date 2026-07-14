"""Tests for lyrics generation."""

import asyncio
from pathlib import Path

from chat_cli.config import Settings
from chat_cli.lyrics.generator import LYRICS_SYSTEM_PROMPT, generate_lyrics, save_lyrics
from chat_cli.providers.base import ChatMessage, ChatResponse, LLMProvider


class _FakeLyricsProvider(LLMProvider):
    async def chat(self, messages, tools=None):
        assert messages[0].content == LYRICS_SYSTEM_PROMPT
        return ChatResponse(
            message=ChatMessage(
                role="assistant",
                content="# Titre\nNuit\n\n# Couplet 1\nLigne une",
            )
        )


def test_generate_lyrics_returns_structured_text() -> None:
    settings = Settings()
    text = asyncio.run(
        generate_lyrics(settings, "nuit urbaine", genre="pop", provider=_FakeLyricsProvider())
    )
    assert "# Titre" in text
    assert "Nuit" in text


def test_save_lyrics_writes_file(tmp_path: Path) -> None:
    target = tmp_path / "out" / "song.txt"
    saved = save_lyrics("# Titre\nTest", target)
    assert saved.exists()
    assert "Test" in saved.read_text(encoding="utf-8")
