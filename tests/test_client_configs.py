"""What a client is given (addresses, commands) is something it can use."""

import asyncio
import json
import textwrap

import pytest

from ayn import (
    AgentFramework,
    AgentMetadata,
    ControllerConfig,
    GenericController,
    export_agent_full_stack,
    generate_chatgpt_action,
    generate_claude_mcp_config,
)
from ayn.mcp import MCPServer


def _export(**kwargs):
    meta = AgentMetadata(
        name="demo", description="A demo", framework=AgentFramework.CUSTOM
    )
    controller = GenericController(meta, ControllerConfig())
    return export_agent_full_stack(controller, meta, export_fastapi=False, **kwargs)


def _action_url(artifacts):
    return artifacts["chatgpt_action"]["schema"]["servers"][0]["url"]


def _claude_url(artifacts):
    return artifacts["claude_config"]["mcpServers"]["demo"]["url"]


@pytest.mark.parametrize(
    "kwargs, api, mcp",
    [
        ({}, "http://localhost:8000", "http://localhost:8001/mcp"),
        ({"api_port": 9000}, "http://localhost:9000", "http://localhost:9001/mcp"),
        ({"api_host": "::"}, "http://localhost:8000", "http://localhost:8001/mcp"),
        ({"api_host": "::1"}, "http://[::1]:8000", "http://[::1]:8001/mcp"),
        ({"api_host": "[::1]"}, "http://[::1]:8000", "http://[::1]:8001/mcp"),
        ({"api_host": "[::]"}, "http://localhost:8000", "http://localhost:8001/mcp"),
        ({"api_port": "8000"}, "http://localhost:8000", "http://localhost:8001/mcp"),
        ({"api_host": "10.0.0.5"}, "http://10.0.0.5:8000", "http://10.0.0.5:8001/mcp"),
        (
            {"api_url": "https://a.example.com/", "mcp_url": "https://m.example.com/"},
            "https://a.example.com",
            "https://m.example.com/mcp",
        ),
        (
            {"mcp_url": "https://m.example.com/mcp"},
            "http://localhost:8000",
            "https://m.example.com/mcp",
        ),
    ],
)
def test_clients_get_an_address_they_can_connect_to(kwargs, api, mcp):
    artifacts = _export(**kwargs)
    assert _action_url(artifacts) == api
    assert _claude_url(artifacts) == mcp


def test_the_api_url_artifact_is_the_one_clients_get():
    pytest.importorskip("fastapi")
    meta = AgentMetadata(name="demo", description="d", framework=AgentFramework.CUSTOM)
    controller = GenericController(meta, ControllerConfig())
    artifacts = export_agent_full_stack(controller, meta, api_url="https://a.example")
    assert artifacts["api_url"] == _action_url(artifacts) == "https://a.example"


@pytest.mark.parametrize("url", ["http://mcp", "http://mcp/", "http://mcp/mcp"])
def test_a_host_named_like_the_path_still_gets_the_path(url):
    entry = generate_claude_mcp_config(MCPServer("demo"), url)["mcpServers"]["demo"]
    assert entry["url"] == "http://mcp/mcp"


def test_the_action_s_address_ends_without_a_slash():
    meta = AgentMetadata(name="demo", description="d", framework=AgentFramework.CUSTOM)
    controller = GenericController(meta, ControllerConfig())
    action = generate_chatgpt_action(controller, meta, "https://a.example.com/")
    assert action["schema"]["servers"][0]["url"] == "https://a.example.com"


@pytest.mark.parametrize("transport", ["http", "sse"])
def test_the_claude_url_is_a_route_of_the_server_that_runs(transport):
    pytest.importorskip("py2mcp")
    server = MCPServer("demo")
    entry = generate_claude_mcp_config(server, "http://localhost:8000", transport)
    entry = entry["mcpServers"]["demo"]
    assert entry["type"] == transport
    app = server.to_fastmcp().http_app(transport=transport)
    routes = {getattr(route, "path", None) for route in app.routes}
    assert entry["url"].removeprefix("http://localhost:8000") in routes


def test_the_stdio_config_starts_the_script_it_is_given(tmp_path):
    pytest.importorskip("py2mcp")
    from fastmcp import Client

    script = tmp_path / "my_server.py"
    script.write_text(
        textwrap.dedent(
            """
            from ayn.mcp import MCPServer, MCPTool

            server = MCPServer("demo")
            server.add_tool(MCPTool("hi", "Greet", {"type": "object"}, handler=lambda: "hi"))
            server.to_fastmcp().run(show_banner=False)
            """
        )
    )
    config = generate_claude_mcp_config(
        MCPServer("demo"), transport="stdio", script=script
    )
    json.dumps(config)  # a file's content: plain JSON values only

    async def tool_names():
        async with Client(config, timeout=60) as client:
            return [tool.name for tool in await client.list_tools()]

    assert asyncio.run(tool_names()) == ["hi"]


@pytest.mark.parametrize("script", ["server.py", "./sub/server.py"])
def test_the_stdio_script_is_written_as_an_absolute_path(script, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # a client starts it from a folder of its own
    config = generate_claude_mcp_config(
        MCPServer("demo"), transport="stdio", script=script
    )
    (arg,) = config["mcpServers"]["demo"]["args"]
    assert arg == str(tmp_path.resolve() / script)


@pytest.mark.parametrize(
    "transport, missing", [("stdio", "script"), ("http", "server_url")]
)
def test_a_config_that_could_not_connect_is_refused(transport, missing):
    with pytest.raises(ValueError, match=missing):
        generate_claude_mcp_config(MCPServer("demo"), transport=transport)


def test_an_unknown_transport_is_refused():
    with pytest.raises(ValueError, match="carrier-pigeon"):
        generate_claude_mcp_config(MCPServer("demo"), "http://x", "carrier-pigeon")
