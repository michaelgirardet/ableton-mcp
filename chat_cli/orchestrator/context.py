"""Load Ableton session context for the LLM."""

import logging

from chat_cli.mcp.client import AbletonMcpClient

logger = logging.getLogger(__name__)


async def load_session_context(mcp_client: AbletonMcpClient) -> str | None:
    """Return a session snapshot string, or None if unavailable."""
    try:
        snapshot = await mcp_client.get_session_snapshot()
        if snapshot.startswith("Error"):
            logger.warning("Session snapshot failed: %s", snapshot)
            return None
        return snapshot
    except Exception as exc:
        logger.warning("Could not load session snapshot: %s", exc)
        return None
