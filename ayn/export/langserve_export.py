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

    # add_routes takes a LangChain Runnable, and nothing else. The _..._with_config
    # methods are LangChain's for subclasses: they report the run, which the playground
    # and the stream_log and stream_events routes show.
    class RunnableController(Runnable[Any, Any]):
        def __init__(self, controller):
            self.controller = controller

        def invoke(self, input, config=None, **kwargs):
            def call(value):
                return self.controller.invoke(value)

            return self._call_with_config(call, input, config)

        async def ainvoke(self, input, config=None, **kwargs):
            async def call(value):
                return await self.controller.ainvoke(value)

            return await self._acall_with_config(call, input, config)

        def stream(self, input, config=None, **kwargs):
            def chunks(values):
                for value in values:
                    yield from self.controller.stream(value)

            yield from self._transform_stream_with_config(iter([input]), chunks, config)

        async def astream(self, input, config=None, **kwargs):
            async def once():
                yield input

            async def chunks(values):
                async for value in values:
                    # the controller's stream blocks: its chunks are made in a thread
                    stream = iterate_in_threadpool(self.controller.stream(value))
                    async for chunk in stream:
                        yield chunk

            traced = self._atransform_stream_with_config(once(), chunks, config)
            async for chunk in traced:
                yield chunk

    runnable = RunnableController(controller)
    add_routes(app, runnable, path="/agent")

    return app
