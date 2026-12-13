"""MCP server implementation."""

from __future__ import annotations

import inspect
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

    def _run_tool(self, tool: MCPTool, arguments: dict) -> str:
        """The text a tool call answers: its handler's result, else the controller's."""
        if tool.handler:
            return str(tool.handler(**arguments))
        if self.controller:
            return str(self.controller.invoke(arguments))
        raise ValueError(
            f"Tool has no handler and the server no controller: {tool.name}"
        )

    def handle_call_tool(self, tool_name: str, arguments: dict) -> dict:
        """Handle tools/call request"""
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
        over stdio (``server.to_fastmcp().run()``) or HTTP (``py2mcp.serve_http``). Needs
        the ``mcp`` extra (``pip install ayn[mcp]``). Only tools are served: a
        :class:`MCPResource` or :class:`MCPPrompt` carries no content to hand out.

        Each tool's ``input_schema`` becomes the signature FastMCP reads, so properties
        keep their JSON types; one the schema does not require is optional, and ``null``
        there means "not given". ``kwargs`` go to ``py2mcp.mk_mcp_server`` (``name``
        defaults to the server's own).

        >>> server = MCPServer("demo")
        >>> server.add_tool(MCPTool("hi", "Greet", {"type": "object", "properties": {"who": {"type": "string"}}, "required": ["who"]}, handler=lambda who: f"hi {who}"))
        >>> mcp = server.to_fastmcp()  # doctest: +SKIP
        """
        try:
            from py2mcp import mk_mcp_server
        except ImportError as e:
            raise ImportError("serving MCP needs py2mcp: pip install 'ayn[mcp]'") from e
        funcs = [_tool_function(self, tool) for tool in self.tools]
        kwargs.setdefault("name", self.name)
        return mk_mcp_server(funcs, **kwargs)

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


#: JSON schema types and the Python types FastMCP turns back into the same schema.
_PY_TYPES: dict[str, type] = {
    "string": str,
    "integer": int,
    "number": float,
    "boolean": bool,
    "array": list,
    "object": dict,
}


def _tool_function(server: MCPServer, tool: MCPTool) -> Callable:
    """A function whose signature is ``tool.input_schema``, running the tool when called.

    FastMCP builds a tool's schema from a function's signature, so the signature is made
    from the schema: one keyword-only parameter per property, typed by its JSON type
    (``Any`` for none or a union), and ``None`` by default for one the schema does not
    require; a ``None`` is dropped before the tool runs.
    """
    schema = tool.input_schema or {}
    required = set(schema.get("required") or ())
    params = []
    for name, spec in (schema.get("properties") or {}).items():
        kind = _PY_TYPES.get(spec.get("type")) if isinstance(spec, dict) else None
        annotation = kind if kind is not None else Any
        if name in required:
            params.append(
                inspect.Parameter(
                    name, inspect.Parameter.KEYWORD_ONLY, annotation=annotation
                )
            )
        else:
            params.append(
                inspect.Parameter(
                    name,
                    inspect.Parameter.KEYWORD_ONLY,
                    default=None,
                    annotation=Optional[annotation],
                )
            )

    def call(**arguments):
        return server._run_tool(
            tool, {k: v for k, v in arguments.items() if v is not None or k in required}
        )

    call.__name__ = tool.name
    call.__doc__ = tool.description
    call.__signature__ = inspect.Signature(params, return_annotation=str)
    call.__annotations__ = {p.name: p.annotation for p in params} | {"return": str}
    return call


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
        name=f"{metadata.name}_invoke",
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
