# ayn.mcp.server

MCP server implementation.

### Functions

| [`controller_to_mcp_server`](#ayn.mcp.server.controller_to_mcp_server)(controller, metadata, \*)   | Convert an agent controller to MCP server   |
|-------------------------------------------------------------------------------------------------------|---------------------------------------------|

### Classes

| [`MCPServer`](#ayn.mcp.server.MCPServer)(name[, version, controller])   | MCP Server implementation   |
|-------------------------------------------------------------------------------------------|-----------------------------|

### *class* ayn.mcp.server.MCPServer(name, version='1.0.0', controller=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP Server implementation

Exposes agent capabilities via Model Context Protocol.

### Example

```pycon
>>> server = MCPServer(name="test-server")
>>> tool = MCPTool(
...     name="greet",
...     description="Greet user",
...     input_schema={"type": "object", "properties": {}}
... )
>>> server.add_tool(tool)
>>> len(server.tools)
1
```

#### add_prompt(prompt)

Add a prompt to the server

#### add_resource(resource)

Add a resource to the server

#### add_tool(tool)

Add a tool to the server

### Example

```pycon
>>> server = MCPServer("test")
>>> tool = MCPTool("test", "test tool", {})
>>> server.add_tool(tool)
>>> server.tools[0].name
'test'
```

#### handle_call_tool(tool_name, arguments)

Handle tools/call request.

Synchronous: an `async def` handler runs to completion on a fresh event loop (in a
worker thread when this is called from inside a running loop), so it cannot share
that loop’s resources. To serve async handlers on one loop, use [`to_fastmcp()`](#ayn.mcp.server.MCPServer.to_fastmcp).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_prompts()

Handle prompts/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_resources()

Handle resources/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_tools()

Handle tools/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### to_fastmcp(\*\*kwargs)

A real MCP server (FastMCP, built through `py2mcp`) serving this server’s tools.

Unlike [`to_json_rpc_handler()`](#ayn.mcp.server.MCPServer.to_json_rpc_handler) (a dict-to-dict function that answers four
methods and speaks no transport), the result completes the MCP handshake and runs
over stdio (`server.to_fastmcp().run()`) or HTTP (`.run(transport="http", host=..., port=...)`). Needs
the `mcp` extra (`pip install 'ayn[mcp]'`). Only tools are served: a
`MCPResource` or `MCPPrompt` carries no content to hand out. Each
tool advertises its `input_schema` unchanged and is not validated against it
(the handler gets what the client sent). The tools are those added when this is called.
`kwargs` go to `py2mcp.mk_mcp_server` (`name` defaults to the server’s own;
`version` is not carried over; `input_trans` and `annotations` act on functions,
so they are refused).

```pycon
>>> server = MCPServer("demo")
>>> server.add_tool(MCPTool("hi", "Greet", {"type": "object"}, handler=lambda: "hi"))
>>> mcp = server.to_fastmcp()
```

#### to_json_rpc_handler()

Create a dict-to-dict JSON-RPC handler for four MCP methods

It answers `tools/list`, `resources/list`, `prompts/list` and `tools/call`
and nothing else (not `initialize`), and has no transport: an MCP client cannot
connect to it. For a server a client can connect to, use [`to_fastmcp()`](#ayn.mcp.server.MCPServer.to_fastmcp).

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/typing.html#typing.Callable)
* **Returns:**
  Handler function that processes JSON-RPC requests

### ayn.mcp.server.controller_to_mcp_server(controller, metadata, `*`, tools=None, resources=None, prompts=None)

Convert an agent controller to MCP server

* **Parameters:**
  * **controller** ([`AgentController`](ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **tools** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPTool`](ayn.mcp.models.html.md#ayn.mcp.models.MCPTool)]]) – Optional tools to expose
  * **resources** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPResource`](ayn.mcp.models.html.md#ayn.mcp.models.MCPResource)]]) – Optional resources to expose
  * **prompts** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPPrompt`](ayn.mcp.models.html.md#ayn.mcp.models.MCPPrompt)]]) – Optional prompts to expose
* **Return type:**
  [`MCPServer`](#ayn.mcp.server.MCPServer)
* **Returns:**
  MCP server instance

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> server = controller_to_mcp_server(controller, meta)
>>> server.name
'test'
```
