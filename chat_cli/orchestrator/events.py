"""Events emitted during an agent run (CLI, web UI, etc.)."""

from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Union

AgentEventHandler = Callable[["AgentEvent"], Union[Awaitable[None], None]]


@dataclass
class AgentEvent:
    """Single progress event from the agent loop."""

    type: str
    data: dict[str, Any] = field(default_factory=dict)
