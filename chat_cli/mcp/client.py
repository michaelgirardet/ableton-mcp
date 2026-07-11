"""Async MCP client for the ableton-mcp server."""

import logging
from contextlib import AsyncExitStack
from dataclasses import dataclass
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent

from chat_cli.config import Settings

logger = logging.getLogger(__name__)


@dataclass
class McpToolInfo:
    """Lightweight view of an MCP tool."""

    name: str
    description: str
    input_schema: dict[str, Any]


class AbletonMcpClient:
    """Manages a stdio MCP session to the Ableton MCP server."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._stack = AsyncExitStack()
        self._session: ClientSession | None = None

    async def connect(self) -> None:
        """Spawn the MCP server subprocess and initialize the session."""
        server_params = StdioServerParameters(
            command=self._settings.resolved_mcp_command(),
            args=self._settings.resolved_mcp_args(),
            env=self._settings.mcp_server_env(),
            cwd=self._settings.resolved_mcp_cwd(),
        )
        read_stream, write_stream = await self._stack.enter_async_context(
            stdio_client(server_params)
        )
        session = await self._stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )
        await session.initialize()
        self._session = session
        logger.info("Connected to Ableton MCP server")

    async def close(self) -> None:
        """Close the MCP session and terminate the subprocess."""
        await self._stack.aclose()
        self._session = None

    async def __aenter__(self) -> "AbletonMcpClient":
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.close()

    def _require_session(self) -> ClientSession:
        if self._session is None:
            raise RuntimeError("MCP client is not connected")
        return self._session

    async def list_tools(self) -> list[McpToolInfo]:
        """Return tools exposed by the Ableton MCP server."""
        session = self._require_session()
        response = await session.list_tools()
        tools: list[McpToolInfo] = []
        for tool in response.tools:
            schema = tool.inputSchema if isinstance(tool.inputSchema, dict) else {}
            tools.append(
                McpToolInfo(
                    name=tool.name,
                    description=tool.description or tool.name,
                    input_schema=schema,
                )
            )
        return tools

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> str:
        """Execute an MCP tool and return its text output."""
        session = self._require_session()
        result = await session.call_tool(name, arguments=arguments or {})
        chunks: list[str] = []
        for block in result.content:
            if isinstance(block, TextContent):
                chunks.append(block.text)
            else:
                chunks.append(str(block))
        return "\n".join(chunks).strip()

    async def get_session_snapshot(self) -> str:
        """Fetch a JSON snapshot of the current Ableton session."""
        return await self.call_tool(
            "get_session_snapshot",
            {
                "include_return_tracks": self._settings.include_return_tracks,
                "user_prompt": "",
            },
        )
