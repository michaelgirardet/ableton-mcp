"""FastAPI server for the Ableton chat web UI."""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from chat_cli.config import Settings
from chat_cli.knowledge.retriever import format_track_devices_for_ui, list_suggestions
from chat_cli.logging import setup_logging
from chat_cli.mcp.client import AbletonMcpClient
from chat_cli.orchestrator.events import AgentEvent
from chat_cli.orchestrator.loop import AgentOrchestrator
from chat_cli.orchestrator.session_summary import parse_session_snapshot
from chat_cli.providers.base import ChatMessage
from chat_cli.providers.ollama_errors import format_ollama_runtime_error

logger = logging.getLogger(__name__)
STATIC_DIR = Path(__file__).resolve().parent / "static"


class ChatHistoryMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    history: list[ChatHistoryMessage] = Field(default_factory=list)


class AppState:
    settings: Settings
    mcp_client: AbletonMcpClient | None = None


state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(verbose=False)
    state.settings = Settings()
    state.mcp_client = AbletonMcpClient(state.settings)
    try:
        await state.mcp_client.connect()
        logger.info("Chat UI connected to Ableton MCP server")
    except Exception as exc:
        logger.warning("Could not connect to Ableton MCP on startup: %s", exc)
    yield
    if state.mcp_client:
        await state.mcp_client.close()
        state.mcp_client = None


app = FastAPI(title="Ableton Chat", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _require_mcp() -> AbletonMcpClient:
    if state.mcp_client is None:
        raise HTTPException(
            status_code=503,
            detail="MCP server not connected. Is Ableton open with AbletonMCP loaded?",
        )
    return state.mcp_client


def _history_to_messages(history: list[ChatHistoryMessage]) -> list[ChatMessage]:
    messages: list[ChatMessage] = []
    for item in history:
        if item.role in {"user", "assistant"} and item.content.strip():
            messages.append(ChatMessage(role=item.role, content=item.content))
    return messages


def _format_sse(event_type: str, data: dict[str, Any]) -> str:
    payload = json.dumps({"type": event_type, "data": data}, ensure_ascii=False)
    return f"data: {payload}\n\n"


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/status")
async def api_status() -> dict[str, Any]:
    settings = state.settings or Settings()
    connected = state.mcp_client is not None
    return {
        "mcp_connected": connected,
        "provider": settings.llm_provider,
        "model": settings.ollama_model,
        "ollama_base_url": settings.ollama_base_url,
    }


@app.get("/api/session")
async def api_session() -> dict[str, Any]:
    mcp_client = _require_mcp()
    snapshot = await mcp_client.get_session_snapshot()
    if snapshot.startswith("Error"):
        raise HTTPException(status_code=502, detail=snapshot)
    try:
        data = json.loads(snapshot)
    except json.JSONDecodeError:
        return {"raw": snapshot}

    data["tracks_detail"] = format_track_devices_for_ui(data)
    try:
        scenes_raw = await mcp_client.call_tool("get_scenes", {})
        if not scenes_raw.startswith("Error"):
            data["scenes"] = json.loads(scenes_raw)
    except Exception as exc:
        logger.warning("Could not load scenes: %s", exc)
    return data


@app.get("/api/suggestions")
async def api_suggestions() -> dict[str, Any]:
    mcp_client = state.mcp_client
    snapshot = None
    settings = state.settings or Settings()
    if mcp_client is not None:
        try:
            raw = await mcp_client.get_session_snapshot()
            if not raw.startswith("Error"):
                snapshot = parse_session_snapshot(raw)
        except Exception as exc:
            logger.warning("Could not load session for suggestions: %s", exc)
    return {
        "suggestions": list_suggestions(snapshot, mode=settings.chat_mode),
        "mode": settings.chat_mode,
    }


@app.post("/api/chat")
async def api_chat(request: ChatRequest) -> dict[str, Any]:
    mcp_client = _require_mcp()
    events: list[dict[str, Any]] = []

    async def on_event(event: AgentEvent) -> None:
        events.append({"type": event.type, "data": event.data})

    orchestrator = AgentOrchestrator(
        state.settings,
        mcp_client,
        on_event=on_event,
    )
    result = await orchestrator.run(
        request.message.strip(),
        history=_history_to_messages(request.history),
    )
    return {
        "answer": result.answer,
        "tools": result.tool_calls_executed,
        "rounds": result.rounds,
        "tool_events": result.tool_events,
        "events": events,
    }


@app.post("/api/chat/stream")
async def api_chat_stream(request: ChatRequest) -> StreamingResponse:
    mcp_client = _require_mcp()
    queue: asyncio.Queue[AgentEvent | None] = asyncio.Queue()

    async def on_event(event: AgentEvent) -> None:
        await queue.put(event)

    orchestrator = AgentOrchestrator(
        state.settings,
        mcp_client,
        on_event=on_event,
    )

    async def run_agent() -> None:
        try:
            result = await orchestrator.run(
                request.message.strip(),
                history=_history_to_messages(request.history),
            )
            await queue.put(
                AgentEvent(
                    type="done",
                    data={
                        "answer": result.answer,
                        "tools": result.tool_calls_executed,
                        "rounds": result.rounds,
                        "tool_events": result.tool_events,
                    },
                )
            )
        except Exception as exc:
            logger.exception("Chat stream failed")
            await queue.put(
                AgentEvent(
                    type="error",
                    data={"message": format_ollama_runtime_error(str(exc))},
                )
            )
        finally:
            await queue.put(None)

    async def event_generator():
        agent_task = asyncio.create_task(run_agent())
        try:
            yield _format_sse("started", {"message": request.message.strip()})
            while True:
                event = await queue.get()
                if event is None:
                    break
                yield _format_sse(event.type, event.data)
        finally:
            await agent_task

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def main() -> None:
    import uvicorn

    settings = Settings()
    uvicorn.run(
        "chat_ui.server:app",
        host=settings.ui_host,
        port=settings.ui_port,
        reload=False,
    )
