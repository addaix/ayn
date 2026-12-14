"""MCP server implementation."""

from __future__ import annotations

import asyncio
import base64
import concurrent.futures
import dataclasses
import datetime
import decimal
import inspect
import json
import os
import re
import uuid
from typing import Any, Callable, List, Optional

from ..controllers.base import AgentController
from ..core.models import AgentMetadata
from .models import MCPTool, MCPResource, MCPPrompt


class MCPServer:
    """MCP Server implementation

    Exposes agent capabilities via Model Context Protocol.

    Example:
        >>> server = MCPServer(name="test-server")
        >>> tool = MCPTool(
        ...     name="greet",
        ...     description="Greet user",
        ...     input_schema={"type": "object", "properties": {}}
        ... )
        >>> server.add_tool(tool)
        >>> len(server.tools)
        1
    """

    def __init__(
        self,
        name: str,
        version: str = "1.0.0",
        controller: Optional[AgentController] = None,
    ):
        self.name = name
        self.version = version
        self.controller = controller
        self.tools: List[MCPTool] = []
        self.resources: List[MCPResource] = []
        self.prompts: List[MCPPrompt] = []

    def add_tool(self, tool: MCPTool):
        """Add a tool to the server

        Example:
            >>> server = MCPServer("test")
            >>> tool = MCPTool("test", "test tool", {})
            >>> server.add_tool(tool)
            >>> server.tools[0].name
            'test'
        """
        self.tools.append(tool)

    def add_resource(self, resource: MCPResource):
        """Add a resource to the server"""
        self.resources.append(resource)

    def add_prompt(self, prompt: MCPPrompt):
        """Add a prompt to the server"""
        self.prompts.append(prompt)

    def handle_list_tools(self) -> dict:
        """Handle tools/list request"""
        return {"tools": [tool.to_dict() for tool in self.tools]}

    def handle_list_resources(self) -> dict:
        """Handle resources/list request"""
        return {"resources": [res.to_dict() for res in self.resources]}

    def handle_list_prompts(self) -> dict:
        """Handle prompts/list request"""
        return {"prompts": [prompt.to_dict() for prompt in self.prompts]}

    def _call(self, tool: MCPTool, arguments: dict) -> Any:
        """What a tool call returns: its handler's result, else the controller's (maybe awaitable)."""
        if tool.handler:
            return tool.handler(**arguments)
        if self.controller:
            return self.controller.invoke(arguments)
        raise ValueError(
            f"Tool has no handler and the server no controller: {tool.name}"
        )

    def _run_tool(self, tool: MCPTool, arguments: dict) -> str:
        """The text a tool call answers, an ``async def`` handler's result awaited.

        >>> async def add(a, b):
        ...     return {"sum": a + b}
        >>> server = MCPServer("demo")
        >>> server._run_tool(MCPTool("add", "Add", {}, handler=add), {"a": 1, "b": 2})
        '{"sum": 3}'
        """
        return _result_text(_awaited(self._call(tool, arguments)))

    def handle_call_tool(self, tool_name: str, arguments: dict) -> dict:
        """Handle tools/call request.

        Synchronous: an ``async def`` handler runs to completion on a fresh event loop (in a
        worker thread when this is called from inside a running loop), so it cannot share
        that loop's resources. To serve async handlers on one loop, use :meth:`to_fastmcp`.
        """
        for tool in self.tools:
            if tool.name == tool_name:
                return {
                    "content": [
                        {"type": "text", "text": self._run_tool(tool, arguments)}
                    ]
                }

        raise ValueError(f"Tool not found: {tool_name}")

    def to_fastmcp(self, **kwargs: Any):
        """A real MCP server (FastMCP, built through ``py2mcp``) serving this server's tools.

        Unlike :meth:`to_json_rpc_handler` (a dict-to-dict function that answers four
        methods and speaks no transport), the result completes the MCP handshake and runs
        over stdio (``server.to_fastmcp().run()``) or HTTP (``.run(transport="http", host=..., port=...)``). Needs
        the ``mcp`` extra (``pip install 'ayn[mcp]'``). Only tools are served: a
        :class:`MCPResource` or :class:`MCPPrompt` carries no content to hand out. Each
        tool advertises its ``input_schema`` unchanged and is not validated against it
        (the handler gets what the client sent). The tools are those added when this is called.
        ``kwargs`` go to ``py2mcp.mk_mcp_server`` (``name`` defaults to the server's own;
        ``version`` is not carried over; ``input_trans`` and ``annotations`` act on functions,
        so they are refused).

        >>> server = MCPServer("demo")
        >>> server.add_tool(MCPTool("hi", "Greet", {"type": "object"}, handler=lambda: "hi"))
        >>> mcp = server.to_fastmcp()  # doctest: +SKIP
        """
        try:
            from py2mcp import mk_mcp_server
        except ImportError as e:
            raise ImportError("serving MCP needs py2mcp: pip install 'ayn[mcp]'") from e
        if unsupported := {"input_trans", "annotations"} & set(kwargs):
            raise TypeError(
                f"to_fastmcp does not take {sorted(unsupported)}: they act on functions, and these tools are schema-first"
            )
        names = [tool.name for tool in self.tools]
        if len(set(names)) != len(names):
            dupes = sorted({n for n in names if names.count(n) > 1})
            raise ValueError(f"two tools share a name: {dupes}")
        kwargs.setdefault("name", self.name)
        mcp = mk_mcp_server([], **kwargs)
        for tool in self.tools:
            mcp.add_tool(_schema_tool(self, tool))
        return mcp

    def to_json_rpc_handler(self) -> Callable:
        """Create a dict-to-dict JSON-RPC handler for four MCP methods

        It answers ``tools/list``, ``resources/list``, ``prompts/list`` and ``tools/call``
        and nothing else (not ``initialize``), and has no transport: an MCP client cannot
        connect to it. For a server a client can connect to, use :meth:`to_fastmcp`.

        Returns:
            Handler function that processes JSON-RPC requests
        """

        def handler(request: dict) -> dict:
            method = request.get("method")
            params = request.get("params", {})
            request_id = request.get("id")

            try:
                if method == "tools/list":
                    result = self.handle_list_tools()
                elif method == "resources/list":
                    result = self.handle_list_resources()
                elif method == "prompts/list":
                    result = self.handle_list_prompts()
                elif method == "tools/call":
                    result = self.handle_call_tool(
                        params.get("name"), params.get("arguments", {})
                    )
                else:
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32601,
                            "message": f"Method not found: {method}",
                        },
                    }

                return {"jsonrpc": "2.0", "id": request_id, "result": result}

            except Exception as e:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32603, "message": str(e)},
                }

        return handler


def _result_text(result: Any) -> str:
    """A tool's result as the text an MCP client reads: a string as it is, anything else as
    JSON (see :func:`_jsonable` for values JSON has no type for), and ``str()`` only when even
    that fails (an arbitrary object, a circular container).

    >>> _result_text("hi"), _result_text({"a": [1, None]}), _result_text(None), _result_text(2.5)
    ('hi', '{"a": [1, null]}', 'null', '2.5')
    >>> import datetime
    >>> _result_text({"when": datetime.date(2026, 1, 2), "ids": {3}})
    '{"when": "2026-01-02", "ids": [3]}'
    >>> _result_text(object()).startswith("<object object")
    True
    """
    if isinstance(result, str):
        return result
    try:
        return json.dumps(result, ensure_ascii=False, allow_nan=False, default=_jsonable)
    except (TypeError, ValueError):  # no JSON form, or a circular container
        return str(result)


def _jsonable(obj: Any) -> Any:
    """A JSON-ready stand-in for ``obj``, which :func:`json.dumps` cannot encode itself.

    A pydantic model as its ``model_dump(mode="json")``, a dataclass instance as a dict, a
    date or time as ISO 8601, a set as a list, bytes as UTF-8 text (else base64), and a
    ``Decimal``, ``UUID`` or path as its ``str()``. Anything else raises ``TypeError``.

    >>> import dataclasses, decimal, uuid
    >>> @dataclasses.dataclass
    ... class P:
    ...     x: decimal.Decimal
    >>> json.dumps(P(decimal.Decimal("1.10")), default=_jsonable)
    '{"x": "1.10"}'
    >>> _jsonable(b"\\xff"), _jsonable(uuid.UUID(int=1))
    ('/w==', '00000000-0000-0000-0000-000000000001')
    """
    if hasattr(obj, "model_dump") and not isinstance(obj, type):  # pydantic v2
        return obj.model_dump(mode="json")
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return dataclasses.asdict(obj)
    if isinstance(obj, (datetime.date, datetime.time)):  # datetime is a date
        return obj.isoformat()
    if isinstance(obj, (set, frozenset)):
        return list(obj)
    if isinstance(obj, (bytes, bytearray)):
        try:
            return bytes(obj).decode("utf-8")
        except UnicodeDecodeError:
            return base64.b64encode(obj).decode("ascii")
    if isinstance(obj, (decimal.Decimal, uuid.UUID, os.PathLike)):
        return str(obj)
    raise TypeError(f"{type(obj).__name__} has no JSON form")


def _awaited(result: Any) -> Any:
    """``result``, awaited when it is awaitable, from synchronous code.

    With no event loop running in this thread, on a new one; inside one (a sync call made
    from async code), on a new loop in a worker thread, since this thread's loop cannot be
    blocked on.
    """
    if not inspect.isawaitable(result):
        return result

    async def wait():
        return await result

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(wait())
    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        return pool.submit(asyncio.run, wait()).result()


#: what an MCP tool name may hold (SEP-986): letters, digits, ``_``, ``-`` and ``.``
_NOT_IN_TOOL_NAMES = re.compile(r"[^A-Za-z0-9_.-]+")
#: the longest MCP tool name (SEP-986)
_MAX_TOOL_NAME = 128


def _tool_name_part(name: str, *, max_len: int = _MAX_TOOL_NAME) -> str:
    """``name`` made fit for (part of) an MCP tool name, at most ``max_len`` characters:
    other characters at either end dropped, each run of them inside becoming ``_``. A name
    that is already valid is kept as it is (cut to ``max_len``).

    >>> _tool_name_part("My Agent (v2)"), _tool_name_part("résumé bot"), _tool_name_part("  ")
    ('My_Agent_v2', 'r_sum_bot', 'agent')
    >>> _tool_name_part("_private_"), _tool_name_part("abcdef", max_len=3)
    ('_private_', 'abc')
    """
    inner = _NOT_IN_TOOL_NAMES.sub("_", _NOT_IN_TOOL_NAMES.sub(" ", name).strip())
    return inner[:max_len] or "agent"


def _schema_tool(server: MCPServer, tool: MCPTool):
    """A FastMCP tool that advertises ``tool.input_schema`` exactly and runs ``tool``.

    FastMCP builds a schema from a function's signature, which cannot carry what JSON schema
    can (a name like ``first-name``, a union ``type`` list, ``enum``, ``$ref``, descriptions),
    so the schema is handed over as it is. FastMCP then does no argument validation: the
    handler gets what the client sent.
    """
    import anyio.to_thread
    from fastmcp.tools import Tool, ToolResult

    schema = tool.input_schema or {"type": "object", "properties": {}}
    if schema.get("type") != "object":
        raise ValueError(
            f"the input schema of {tool.name!r} must be an object schema (MCP requires it)"
        )

    class SchemaTool(Tool):
        async def run(self, arguments: dict[str, Any]) -> ToolResult:
            # a sync handler runs off the event loop (as FastMCP does for its own tools), so
            # one slow call does not hold up the others; what it returns that is awaitable
            # (an `async def` handler's coroutine) is awaited here, on the loop
            result = await anyio.to_thread.run_sync(server._call, tool, arguments)
            if inspect.isawaitable(result):
                result = await result
            return ToolResult(content=_result_text(result))

    return SchemaTool(
        name=tool.name,
        description=tool.description,
        parameters=schema,
    )


def controller_to_mcp_server(
    controller: AgentController,
    metadata: AgentMetadata,
    *,
    tools: Optional[List[MCPTool]] = None,
    resources: Optional[List[MCPResource]] = None,
    prompts: Optional[List[MCPPrompt]] = None,
) -> MCPServer:
    """Convert an agent controller to MCP server

    Args:
        controller: Agent controller
        metadata: Agent metadata
        tools: Optional tools to expose
        resources: Optional resources to expose
        prompts: Optional prompts to expose

    Returns:
        MCP server instance

    Example:
        >>> from ayn.controllers import GenericController
        >>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
        >>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
        >>> controller = GenericController(meta, ControllerConfig())
        >>> server = controller_to_mcp_server(controller, meta)
        >>> server.name
        'test'
    """
    server = MCPServer(
        name=metadata.name, version=metadata.version, controller=controller
    )

    # Add default invoke tool
    default_tool = MCPTool(
        name=_tool_name_part(metadata.name, max_len=_MAX_TOOL_NAME - len("_invoke"))
        + "_invoke",
        description=metadata.description,
        input_schema={
            "type": "object",
            "properties": {
                "input_data": {"type": "object", "description": "Input data"}
            },
            "required": ["input_data"],
        },
        handler=lambda input_data: controller.invoke(input_data),
    )
    server.add_tool(default_tool)

    # Add custom tools
    if tools:
        for tool in tools:
            server.add_tool(tool)

    # Add resources
    if resources:
        for resource in resources:
            server.add_resource(resource)

    # Add prompts
    if prompts:
        for prompt in prompts:
            server.add_prompt(prompt)

    return server
