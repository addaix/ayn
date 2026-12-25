"""Convenience utility functions."""

from __future__ import annotations

from typing import Optional, List

from .registry import AgentRegistry
from .controllers.base import BaseAgentController
from .controllers.base import AgentController
from .core import ControllerConfig, AgentMetadata
from .mcp import MCPTool

#: Bind addresses that mean "every interface": nothing a client can connect to.
_WILDCARD_HOSTS = {"", "0.0.0.0", "::"}


def _local_url(host: str, port: int) -> str:
    """The URL at which a client on this machine reaches a server bound to ``host``

    >>> _local_url("0.0.0.0", 8000)
    'http://localhost:8000'
    >>> _local_url("::1", 8000)
    'http://[::1]:8000'
    """
    host = host.strip("[]")  # an IPv6 address may come in its URL spelling
    if host in _WILDCARD_HOSTS:
        host = "localhost"
    elif ":" in host:  # an IPv6 address
        host = f"[{host}]"
    return f"http://{host}:{port}"


def create_agent_from_registry(
    registry: AgentRegistry, query: str, config: Optional[ControllerConfig] = None
) -> BaseAgentController:
    """Search registry and create agent controller

    Args:
        registry: Agent registry
        query: Search query
        config: Optional controller config

    Returns:
        Agent controller

    Example:
        >>> from ayn import AgentRegistry
        >>> from ayn.core import AgentMetadata, AgentFramework
        >>> import tempfile
        >>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
        >>> meta = AgentMetadata(name="test-agent", description="test", framework=AgentFramework.CUSTOM)
        >>> registry['test-agent'] = meta
        >>> controller = create_agent_from_registry(registry, 'test')
        >>> isinstance(controller, BaseAgentController)
        True
    """
    results = registry.search(query, limit=1)
    if not results:
        raise ValueError(f"No agents found for query: {query}")

    metadata = results[0]
    return BaseAgentController.from_metadata(metadata, config)


def export_agent_full_stack(
    controller: AgentController,
    metadata: AgentMetadata,
    *,
    api_host: str = "0.0.0.0",
    api_port: int = 8000,
    export_fastapi: bool = True,
    export_mcp: bool = True,
    export_chatgpt: bool = True,
    mcp_tools: Optional[List[MCPTool]] = None,
    api_url: Optional[str] = None,
    mcp_url: Optional[str] = None,
) -> dict:
    """Export agent with all integrations

    Nothing is started. Run the app with ``uvicorn``, and the MCP server, which is not
    part of the app, on the next port:
    ``artifacts["mcp_server"].to_fastmcp().run(transport="http", host=api_host, port=api_port + 1)``.

    Args:
        controller: Agent controller
        metadata: Agent metadata
        api_host: Host the API binds to
        api_port: Port the API binds to
        export_fastapi: Whether to export as FastAPI
        export_mcp: Whether to export as MCP server
        export_chatgpt: Whether to generate ChatGPT action
        mcp_tools: Optional MCP tools
        api_url: Base URL at which clients reach the API (default: this machine, at
            ``api_port``). ChatGPT calls it from outside: give it a public https URL
        mcp_url: URL at which Claude reaches the MCP server, with or without its
            ``/mcp`` (default: this machine, at the port after ``api_port``)

    Returns:
        Dict with export artifacts

    Example:
        >>> from ayn.controllers import GenericController
        >>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
        >>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
        >>> controller = GenericController(meta, ControllerConfig())
        >>> artifacts = export_agent_full_stack(
        ...     controller, meta,
        ...     export_fastapi=False, export_mcp=False, export_chatgpt=True
        ... )
        >>> artifacts['chatgpt_action']['schema']['servers']
        [{'url': 'http://localhost:8000'}]
    """
    from .export.fastapi_export import _create_fastapi_app
    from .mcp.server import controller_to_mcp_server
    from .actions import generate_chatgpt_action, generate_claude_mcp_config

    artifacts = {}
    api_url = (api_url or _local_url(api_host, api_port)).rstrip("/")

    if export_fastapi:
        app = _create_fastapi_app(controller, metadata)
        artifacts["fastapi_app"] = app
        artifacts["api_url"] = api_url

    if export_mcp:
        mcp_server = controller_to_mcp_server(controller, metadata, tools=mcp_tools)
        artifacts["mcp_server"] = mcp_server
        mcp_url = mcp_url or _local_url(api_host, int(api_port) + 1)
        artifacts["claude_config"] = generate_claude_mcp_config(mcp_server, mcp_url)

    if export_chatgpt:
        artifacts["chatgpt_action"] = generate_chatgpt_action(
            controller, metadata, api_url
        )

    return artifacts
