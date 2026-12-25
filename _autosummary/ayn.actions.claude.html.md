# ayn.actions.claude

MCP configuration generation for Claude (Claude Desktop, Claude Code).

### Functions

| [`generate_claude_mcp_config`](#ayn.actions.claude.generate_claude_mcp_config)(mcp_server[, ...])   | Generate the `mcpServers` entry that connects Claude to an MCP server   |
|--------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------|

### ayn.actions.claude.generate_claude_mcp_config(mcp_server, server_url=None, transport='http', `*`, script=None)

Generate the `mcpServers` entry that connects Claude to an MCP server

Nothing is started here. With `"http"` or `"sse"`, run the server yourself, at
`server_url`: `mcp_server.to_fastmcp().run(transport="http", host=..., port=...)`.
With `"stdio"` Claude starts `script`, a Python file of yours that ends with
`mcp_server.to_fastmcp().run()`.

Claude Code (`.mcp.json`) takes both forms. Claude Desktop’s configuration file
takes the stdio form only; a remote server is added there as a connector.

* **Parameters:**
  * **mcp_server** ([`MCPServer`](ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)) – MCP server instance
  * **server_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – URL where the MCP server runs (http, sse), with or without the
    path it listens at (`/mcp`, `/sse`)
  * **transport** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Transport type (http, sse, stdio)
  * **script** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`PathLike`](https://docs.python.org/3/library/os.html#os.PathLike), [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Path of the script that runs the server (stdio)
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  Claude MCP config

### Example

```pycon
>>> from ayn.mcp import MCPServer
>>> server = MCPServer("test")
>>> config = generate_claude_mcp_config(server, "http://localhost:8000")
>>> config['mcpServers']['test']['url']
'http://localhost:8000/mcp'
>>> config = generate_claude_mcp_config(server, transport="stdio", script="serve.py")
>>> sorted(config['mcpServers']['test'])
['args', 'command', 'type']
```
