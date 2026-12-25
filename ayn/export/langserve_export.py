"""LangServe export functionality."""

from __future__ import annotations

from typing import Any, Optional

from ..controllers.base import AgentController
from ..core.models import AgentMetadata


def export_as_langserve(
    controller: AgentController, metadata: Optional[AgentMetadata] = None
) -> Any:
    """Export agent as LangServe compatible service

    Args:
        controller: Agent controller
        metadata: Optional agent metadata

    Returns:
        A FastAPI app with LangServe's routes (invoke, batch, stream...) under ``/agent``

    Example:
        >>> # Requires langserve - doctest: +SKIP
        >>> controller = GenericController(...)  # doctest: +SKIP
        >>> app = export_as_langserve(controller)  # doctest: +SKIP
    """
    try:
        from langserve import add_routes
        from fastapi import FastAPI
        from fastapi.concurrency import iterate_in_threadpool
        from langchain_core.runnables import Runnable
    except ImportError:
        raise ImportError("LangServe is required: pip install ayn[langserve]")

    app = FastAPI()

    # add_routes takes a LangChain Runnable, and nothing else
    class RunnableController(Runnable[Any, Any]):
        def __init__(self, controller):
            self.controller = controller

        def invoke(self, input, config=None, **kwargs):
            return self.controller.invoke(input)

        async def ainvoke(self, input, config=None, **kwargs):
            return await self.controller.ainvoke(input)

        def stream(self, input, config=None, **kwargs):
            yield from self.controller.stream(input)

        async def astream(self, input, config=None, **kwargs):
            # the controller's stream blocks: its chunks are made in a thread
            async for chunk in iterate_in_threadpool(self.controller.stream(input)):
                yield chunk

    runnable = RunnableController(controller)
    add_routes(app, runnable, path="/agent")

    return app
