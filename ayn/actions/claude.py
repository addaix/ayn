"""MCP configuration generation for Claude (Claude Desktop, Claude Code)."""

from __future__ import annotations

import os
import sys
from typing import Optional, Union
from urllib.parse import urlsplit

from ..mcp.server import MCPServer

#: Where the server made by ``MCPServer.to_fastmcp()`` listens, per HTTP transport.
_URL_PATHS = {"http": "/mcp", "sse": "/sse"}


def generate_claude_mcp_config(
    mcp_server: MCPServer,
    server_url: Optional[str] = None,
    transport: str = "http",
    *,
    script: Optional[Union[str, os.PathLike]] = None,
) -> dict:
    """Generate the ``mcpServers`` entry that connects Claude to an MCP server

    Nothing is started here. With ``"http"`` or ``"sse"``, run the server yourself, at
    ``server_url``: ``mcp_server.to_fastmcp().run(transport="http", host=..., port=...)``.
    With ``"stdio"`` Claude starts ``script``, a Python file of yours that ends with
    ``mcp_server.to_fastmcp().run()``.

    Claude Code (``.mcp.json``) takes both forms. Claude Desktop's configuration file
    takes the stdio form only; a remote server is added there as a connector.

    Args:
        mcp_server: MCP server instance
        server_url: URL where the MCP server runs (http, sse), with or without the
            path it listens at (``/mcp``, ``/sse``)
        transport: Transport type (http, sse, stdio)
        script: Path of the script that runs the server (stdio)

    Returns:
        Claude MCP config

    Example:
        >>> from ayn.mcp import MCPServer
        >>> server = MCPServer("test")
        >>> config = generate_claude_mcp_config(server, "http://localhost:8000")
        >>> config['mcpServers']['test']['url']
        'http://localhost:8000/mcp'
        >>> config = generate_claude_mcp_config(server, transport="stdio", script="serve.py")
        >>> sorted(config['mcpServers']['test'])
        ['args', 'command', 'type']
    """
    if transport in _URL_PATHS:
        if not server_url:
            raise ValueError(f"The {transport} transport needs a server_url")
        url, path = server_url.rstrip("/"), _URL_PATHS[transport]
        if not urlsplit(url).path.endswith(path):  # the host may be called "mcp" too
            url += path
        entry = {"type": transport, "url": url}
    elif transport == "stdio":
        if not script:
            raise ValueError(
                "The stdio transport needs a script: a Python file that ends with "
                "mcp_server.to_fastmcp().run()"
            )
        # Claude starts it from a folder and with a PATH of its own: absolute paths.
        entry = {
            "type": "stdio",
            "command": sys.executable,
            "args": [os.path.abspath(script)],
        }
    else:
        raise ValueError(f"Unsupported transport: {transport}")
    return {"mcpServers": {mcp_server.name: entry}}
