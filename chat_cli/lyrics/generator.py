"""Generate structured song lyrics via the configured LLM provider."""

from __future__ import annotations

from pathlib import Path

from chat_cli.config import Settings
from chat_cli.providers.base import ChatMessage, LLMProvider
from chat_cli.providers.factory import get_provider

LYRICS_SYSTEM_PROMPT = """You are a songwriter assistant. Write original song lyrics in French unless asked otherwise.

Output format (use these exact section headers):
# Titre
<title>

# Couplet 1
<lines>

# Refrain
<lines>

# Couplet 2
<lines>

# Pont (optional)
<lines>

Rules:
- Keep lines singable with clear rhyme or rhythm.
- Match the user's theme, mood, and genre.
- Do not include production instructions — lyrics only.
"""


async def generate_lyrics(
    settings: Settings,
    theme: str,
    genre: str | None = None,
    provider: LLMProvider | None = None,
) -> str:
    """Generate structured lyrics for the given theme."""
    llm = provider or get_provider(settings)
    user_content = f"Thème: {theme.strip()}"
    if genre:
        user_content += f"\nGenre: {genre.strip()}"

    response = await llm.chat(
        [
            ChatMessage(role="system", content=LYRICS_SYSTEM_PROMPT),
            ChatMessage(role="user", content=user_content),
        ],
        tools=None,
    )
    return response.message.content.strip() or "(Aucune parole générée)"


def save_lyrics(text: str, output_path: Path) -> Path:
    """Write lyrics to a text file and return the path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text.strip() + "\n", encoding="utf-8")
    return output_path
