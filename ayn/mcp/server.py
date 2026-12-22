"""MCP server implementation."""

from __future__ import annotations

import asyncio
import base64
import concurrent.futures
import contextvars
import dataclasses
import datetime
import enum
import hashlib
import inspect
import json
import math
import re
import unicodedata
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
        >>> json.loads(server._run_tool(MCPTool("add", "Add", {}, handler=add), {"a": 1, "b": 2}))
        {'sum': 3}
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


#: what a tool's result reads as when it is nested too deep for JSON and for ``str()``
_TOO_DEEP = "<result nested too deep to show>"


def _result_text(result: Any) -> str:
    """A tool's result as the text an MCP client reads: a string as it is, anything else as
    JSON, a value JSON has no type for as its ``str()`` (where it sits; see
    :func:`_dumps`), and the whole result's ``str()`` only when even that fails (a circular
    container), and :data:`_TOO_DEEP` when it is nested too deep even for ``str()``.

    >>> _result_text("hi"), _result_text(None), _result_text(2.5)
    ('hi', 'null', '2.5')
    >>> import datetime, enum
    >>> class Color(enum.Enum):
    ...     RED = "red"
    >>> json.loads(_result_text({"when": datetime.date(2026, 1, 2), "ids": {3}, "c": Color.RED}))
    {'when': '2026-01-02', 'ids': [3], 'c': 'red'}
    >>> loop = []; loop.append(loop); _result_text(loop)
    '[[...]]'
    """
    if isinstance(result, str):
        return result
    try:
        text = _dumps(result)
    except (TypeError, ValueError, RecursionError):  # circular, or nested too deep
        try:
            return str(result)
        except RecursionError:  # too deep even for repr
            return _TOO_DEEP
    # a value whose JSON form is a string (a path, a date, an enum, an object) is that
    # string, as a tool returning it means, not a quoted JSON literal
    return json.loads(text) if text.startswith('"') else text


def _pydantic_dumps(value: Any) -> str:
    """JSON through ``pydantic_core`` (as FastMCP serialises): pydantic models, dataclasses,
    enums, dates, ``Decimal``, ``UUID`` and the like in their JSON form, ``NaN`` and
    infinities as ``null``, bytes as base64, and any other value as its ``str()``."""
    import pydantic_core

    return pydantic_core.to_json(
        value, fallback=str, inf_nan_mode="null", bytes_mode="base64"
    ).decode()


def _iso_duration(td: datetime.timedelta) -> str:
    """A ``timedelta`` as ISO 8601, as pydantic writes it (365-day years, exact
    microseconds, zero parts left out).

    >>> _iso_duration(datetime.timedelta(days=1, seconds=3661.5)), _iso_duration(datetime.timedelta(0))
    ('P1DT1H1M1.5S', 'PT0S')
    >>> _iso_duration(datetime.timedelta(days=400, hours=5)), _iso_duration(datetime.timedelta(microseconds=-1))
    ('P1Y35DT5H', '-PT0.000001S')
    """
    sign = "-" if td < datetime.timedelta(0) else ""
    td = abs(td)
    years, days = divmod(td.days, 365)
    hours, rest = divmod(td.seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    date = (f"{years}Y" if years else "") + (f"{days}D" if days else "")
    secs = f"{seconds}" + (
        f".{td.microseconds:06d}".rstrip("0") if td.microseconds else ""
    )
    time = (
        (f"{hours}H" if hours else "")
        + (f"{minutes}M" if minutes else "")
        + (f"{secs}S" if seconds or td.microseconds else "")
    )
    if not date and not time:
        return "PT0S"
    return f"{sign}P{date}" + (f"T{time}" if time else "")


def _json_ready(value: Any, seen: frozenset = frozenset()) -> Any:
    """*value* with what :mod:`json` refuses made like pydantic's JSON form: a non-finite
    float as ``None``, a key as a string, bytes as base64, a ``timedelta`` as ISO 8601, a
    tuple, set or generator as a list. Other values are left for ``default``.
    """
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (bytes, bytearray)):
        return base64.b64encode(bytes(value)).decode()
    if isinstance(value, datetime.timedelta):
        return _iso_duration(value)
    if isinstance(value, (dict, list, tuple, set, frozenset)) or inspect.isgenerator(
        value
    ):
        if id(value) in seen:
            raise ValueError("circular reference")
        seen = seen | {id(value)}
        if isinstance(value, dict):
            return {_json_key(k): _json_ready(v, seen) for k, v in value.items()}
        return [_json_ready(v, seen) for v in value]
    return value


def _json_key(key: Any) -> str:
    if isinstance(key, str):
        return key
    if isinstance(key, enum.Enum):
        key = key.value
    if isinstance(key, bool) or key is None:
        return json.dumps(key)  # true, false, null: as json writes them
    return str(key)


def _stdlib_dumps(value: Any) -> str:
    """JSON through :mod:`json`, for when pydantic is not installed: a dataclass as a dict,
    an enum as its value, a date or time as ISO 8601, a set as a list, any other value as
    its ``str()``; a non-finite float as ``null``, any key as a string, bytes as base64, a
    ``timedelta`` as ISO 8601, a pydantic model or dataclass by its own serializer. Known differences from
    the pydantic path: an aware datetime keeps its offset as Python writes it (``+00:00``,
    where pydantic writes ``Z``); a ``None`` key is ``"null"`` (pydantic: ``"None"``); and two
    keys that become one string (``1`` and ``"1"``) keep only the last value, where pydantic
    writes both (a JSON reader keeps only the last one anyway).

    >>> import dataclasses
    >>> @dataclasses.dataclass
    ... class P:
    ...     x: object
    >>> _stdlib_dumps({"p": P(x=1.5j), "s": {1}})
    '{"p": {"x": "1.5j"}, "s": [1]}'
    """

    def default(obj: Any) -> Any:
        if isinstance(obj, enum.Enum):
            return _json_ready(obj.value)
        by_pydantic = False
        try:  # a pydantic model, on a pydantic-core too old for the fast path
            # known by its serializer, as pydantic knows it (through a weakref.proxy too):
            # another class's model_dump, or an object that answers any attribute (a Mock),
            # is its str() as on the pydantic path
            serializer = getattr(obj, "__pydantic_serializer__", None)
            maker = type(serializer).__module__.partition(".")[0]
            by_pydantic = maker in ("pydantic", "pydantic_core")
            if by_pydantic and not isinstance(obj, type):
                # by that serializer, not by model_dump, which a class may override (and a
                # pydantic dataclass lacks)
                return _json_ready(
                    serializer.to_python(obj, mode="json", by_alias=True, fallback=str)
                )
        except Exception:  # noqa: BLE001 (an object whose attributes raise, or answer anything)
            if by_pydantic:
                return str(obj)
        # after pydantic, whose dataclasses are dataclasses too: a field may be excluded
        if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
            # one level only: json recurses, so a field that cannot be copied is fine
            return _json_ready(
                {f.name: getattr(obj, f.name) for f in dataclasses.fields(obj)}
            )
        if isinstance(obj, (datetime.date, datetime.time)):  # datetime is a date
            return obj.isoformat()
        return str(obj)

    return json.dumps(
        _json_ready(value), ensure_ascii=False, allow_nan=False, default=default
    )


def _mk_dumps():
    """The pydantic encoder when ``pydantic_core`` is installed and recent enough to take
    its options (``inf_nan_mode`` came with about 2.16, pydantic 2.6), else the stdlib one."""
    try:
        _pydantic_dumps(0)
    except (ImportError, TypeError):
        return _stdlib_dumps
    return _pydantic_dumps


#: turns a tool's (non-string) result into JSON text
_dumps = _mk_dumps()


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
        # the caller's context (its ContextVars) goes with the call into the thread
        run = contextvars.copy_context().run
        return pool.submit(run, asyncio.run, wait()).result()


#: what an MCP tool name may hold (SEP-986): letters, digits, ``_``, ``-`` and ``.``
_NOT_IN_TOOL_NAMES = re.compile(r"[^A-Za-z0-9_.-]+")
#: the longest MCP tool name (SEP-986)
_MAX_TOOL_NAME = 128


#: Latin letters with no decomposition into a base letter and an accent
_LATIN_LETTERS = str.maketrans(
    {
        "ø": "o",
        "Ø": "O",
        "æ": "ae",
        "Æ": "AE",
        "œ": "oe",
        "Œ": "OE",
        "ß": "ss",
        "ł": "l",
        "Ł": "L",
        "đ": "d",
        "Đ": "D",
        "ð": "d",
        "Ð": "D",
        "þ": "th",
        "Þ": "Th",
        "ı": "i",
        "ẞ": "SS",
        "ħ": "h",
        "Ƒ": "F",
        "ǝ": "e",
        "Ǝ": "E",
        "Ħ": "H",
        "ŋ": "n",
        "Ŋ": "N",
        "ŧ": "t",
        "Ŧ": "T",
        "ə": "e",
        "Ə": "E",
        "ĸ": "k",
        "ƒ": "f",
    }
)


def _tool_name_part(name: str, *, max_len: int = _MAX_TOOL_NAME) -> str:
    """``name`` made fit for (part of) an MCP tool name, at most ``max_len`` characters:
    accents dropped, other characters at either end dropped, each run of them inside
    becoming ``_``. A name
    that is already valid is kept as it is (cut to ``max_len``).

    >>> _tool_name_part("My Agent (v2)"), _tool_name_part("résumé bot"), _tool_name_part("  ")
    ('My_Agent_v2', 'resume_bot', 'agent')
    >>> _tool_name_part("_private_"), _tool_name_part("abcdef", max_len=3)
    ('_private_', 'abc')

    A name in another script keeps what is left of it and gains a short hash of the whole:

    >>> _tool_name_part("Агент v2") != _tool_name_part("Бот v2")
    True

    Latin letters without an accent to drop are spelt out, with no hash:

    >>> _tool_name_part("Søren"), _tool_name_part("Ølstue bot"), _tool_name_part("Straße")
    ('Soren', 'Olstue_bot', 'Strasse')
    """
    original = name
    name = name.translate(_LATIN_LETTERS)  # letters NFKD leaves whole: ø -> o, æ -> ae
    decomposed = unicodedata.normalize("NFKD", name)  # é -> e + accent, ﬁ -> fi
    name = "".join(c for c in decomposed if not unicodedata.combining(c))
    inner = _NOT_IN_TOOL_NAMES.sub("_", _NOT_IN_TOOL_NAMES.sub(" ", name).strip())
    if any(c.isalnum() and not c.isascii() for c in name):
        # letters of another script were dropped: two such names would meet in one tool
        # name ("Агент" and "Бот" both "agent"), so a short hash of the name tells them apart
        tag = hashlib.sha256(original.encode()).hexdigest()[:8]
        inner = f"{(inner or 'agent')[: max_len - len(tag) - 1]}_{tag}"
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
            # an `async def` handler is awaited on the loop; a sync one runs off it (as
            # FastMCP does for its own tools), so one slow call does not hold up the others,
            # and what it returns that is awaitable is then awaited on the loop
            if inspect.iscoroutinefunction(tool.handler):
                result = tool.handler(**arguments)
            else:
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
