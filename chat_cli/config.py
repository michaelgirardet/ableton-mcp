"""Application settings for the chat CLI."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_ENV_FILE = _PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """Environment-driven configuration for the chat CLI."""

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="llama3.1", alias="OLLAMA_MODEL")
    llm_provider: str = Field(default="ollama", alias="LLM_PROVIDER")

    mcp_command: str = Field(default="", alias="MCP_COMMAND")
    mcp_args: str = Field(default="", alias="MCP_ARGS")
    mcp_cwd: str = Field(default="", alias="MCP_CWD")

    ableton_auth_token: str = Field(default="", alias="ABLETON_AUTH_TOKEN")
    ableton_mcp_disable_telemetry: bool = Field(default=True, alias="ABLETON_MCP_DISABLE_TELEMETRY")

    max_tool_rounds: int = Field(default=10, alias="MAX_TOOL_ROUNDS")
    include_return_tracks: bool = Field(default=False, alias="INCLUDE_RETURN_TRACKS")
    request_timeout_seconds: float = Field(default=120.0, alias="REQUEST_TIMEOUT_SECONDS")

    ui_host: str = Field(default="127.0.0.1", alias="CHAT_UI_HOST")
    ui_port: int = Field(default=8765, alias="CHAT_UI_PORT")

    # "essential" sends fewer MCP tools to local LLMs (more reliable tool calling).
    # Use "full" to expose every MCP tool.
    ollama_tool_set: str = Field(default="essential", alias="OLLAMA_TOOL_SET")

    # Lower temperature improves tool-calling reliability with local models.
    ollama_temperature: float = Field(default=0.0, alias="OLLAMA_TEMPERATURE")

    # Agent mode: auto, compose, mix, or lyrics (influences recipes and planning).
    chat_mode: str = Field(default="auto", alias="ABLETON_CHAT_MODE")

    @property
    def project_root(self) -> Path:
        """Repository root (parent of the chat_cli package)."""
        return _PROJECT_ROOT

    def resolved_mcp_command(self) -> str:
        """Python executable used to spawn the MCP server subprocess."""
        if self.mcp_command:
            return self.mcp_command
        import sys

        return sys.executable

    def resolved_mcp_args(self) -> list[str]:
        """Arguments passed to the MCP server subprocess."""
        if self.mcp_args:
            return self.mcp_args.split()
        return ["-m", "MCP_Server.server"]

    def resolved_mcp_cwd(self) -> str:
        """Working directory for the MCP server subprocess."""
        if self.mcp_cwd:
            return self.mcp_cwd
        return str(self.project_root)

    def mcp_server_env(self) -> dict[str, str]:
        """Environment variables forwarded to the MCP server subprocess."""
        import os

        env = dict(os.environ)
        if self.ableton_auth_token:
            env["ABLETON_AUTH_TOKEN"] = self.ableton_auth_token
        if self.ableton_mcp_disable_telemetry:
            env["ABLETON_MCP_DISABLE_TELEMETRY"] = "true"
        return env
