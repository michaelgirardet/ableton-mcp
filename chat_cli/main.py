"""Typer CLI entrypoint for the Ableton chat POC."""

import asyncio
import logging
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel

from chat_cli.config import Settings
from chat_cli.logging import setup_logging
from chat_cli.mcp.client import AbletonMcpClient
from chat_cli.orchestrator.loop import AgentOrchestrator

app = typer.Typer(
    name="ableton-chat",
    help="Chat with Ableton Live via Ollama and the Ableton MCP server.",
    no_args_is_help=True,
)
console = Console()
logger = logging.getLogger(__name__)


@app.command("ui")
def ui_command(
    host: str | None = typer.Option(None, "--host", help="Bind host (default: CHAT_UI_HOST)"),
    port: int | None = typer.Option(None, "--port", help="Bind port (default: CHAT_UI_PORT)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable debug logging"),
) -> None:
    """Launch the local web chat UI."""
    import uvicorn

    setup_logging(verbose=verbose)
    settings = Settings()
    uvicorn.run(
        "chat_ui.server:app",
        host=host or settings.ui_host,
        port=port or settings.ui_port,
        reload=False,
    )


@app.command("chat")
def chat_command(
    prompt: str = typer.Argument(..., help="User prompt sent to the LLM"),
    mode: str | None = typer.Option(None, "--mode", help="Agent mode: auto, compose, mix, lyrics"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable debug logging"),
) -> None:
    """Run a single prompt through the LLM + MCP agent loop."""
    setup_logging(verbose=verbose)
    settings = Settings()
    if mode:
        settings = settings.model_copy(update={"chat_mode": mode})
    asyncio.run(_run_single_prompt(settings, prompt))


@app.command("lyrics")
def lyrics_command(
    theme: str = typer.Argument(..., help="Song theme or subject"),
    genre: str | None = typer.Option(None, "--genre", "-g", help="Musical genre hint"),
    output: Path | None = typer.Option(None, "--output", "-o", help="Output .txt file path"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable debug logging"),
) -> None:
    """Generate structured song lyrics (text only, no TTS)."""
    from chat_cli.lyrics.generator import generate_lyrics, save_lyrics

    setup_logging(verbose=verbose)
    settings = Settings()
    try:
        text = asyncio.run(generate_lyrics(settings, theme, genre))
    except RuntimeError as exc:
        console.print(f"[bold red]Erreur[/bold red]: {exc}")
        raise typer.Exit(code=1) from exc
    out_path = output or (settings.project_root / "lyrics_output.txt")
    saved = save_lyrics(text, out_path)
    console.print(Panel(text, title="Paroles", border_style="magenta"))
    console.print(f"[dim]Enregistré dans {saved}[/dim]")
    console.print(
        "[dim]Import audio plus tard: create_audio_track + create_audio_clip avec un fichier WAV.[/dim]"
    )


@app.command("repl")
def repl_command(
    mode: str | None = typer.Option(None, "--mode", help="Agent mode: auto, compose, mix, lyrics"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable debug logging"),
) -> None:
    """Interactive REPL for chatting with Ableton."""
    setup_logging(verbose=verbose)
    settings = Settings()
    if mode:
        settings = settings.model_copy(update={"chat_mode": mode})
    asyncio.run(_run_repl(settings))


async def _run_single_prompt(settings: Settings, prompt: str) -> None:
    async with AbletonMcpClient(settings) as mcp_client:
        orchestrator = AgentOrchestrator(settings, mcp_client, console=Console())
        result = await orchestrator.run(prompt)
        _print_result(result.answer, result.tool_calls_executed, result.rounds)


async def _run_repl(settings: Settings) -> None:
    console.print(
        Panel(
            "Ableton Chat CLI — type a prompt, empty line to exit.\n"
            f"Provider: {settings.llm_provider} | Model: {settings.ollama_model}",
            title="ableton-chat",
            border_style="blue",
        )
    )
    async with AbletonMcpClient(settings) as mcp_client:
        orchestrator = AgentOrchestrator(settings, mcp_client, console=Console())
        while True:
            try:
                prompt = console.input("[bold]> [/bold]").strip()
            except (EOFError, KeyboardInterrupt):
                console.print("\nBye.")
                break
            if not prompt:
                console.print("Bye.")
                break
            result = await orchestrator.run(prompt)
            _print_result(result.answer, result.tool_calls_executed, result.rounds)


def _print_result(answer: str, tools: list[str], rounds: int) -> None:
    console.print()
    console.print(Panel(answer, title="Assistant", border_style="green"))
    if tools:
        console.print(f"[dim]Tools used ({rounds} round(s)): {', '.join(tools)}[/dim]")
    console.print()


if __name__ == "__main__":
    app()
