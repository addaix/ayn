"""``MCPServer.to_fastmcp`` serves real MCP: a client completes the handshake and calls a tool (addaix/ayn#9)."""

import asyncio

import pytest

from ayn.mcp import MCPServer, MCPTool

pytest.importorskip("py2mcp")
from fastmcp import Client  # noqa: E402


def _server() -> MCPServer:
    server = MCPServer("demo", version="1.2.3")
    server.add_tool(
        MCPTool(
            name="greet",
            description="Greet someone",
            input_schema={
                "type": "object",
                "properties": {
                    "who": {"type": "string"},
                    "times": {"type": "integer"},
                },
                "required": ["who"],
            },
            handler=lambda who, times=1: " ".join([f"hi {who}"] * times),
        )
    )
    return server


async def _session(mcp, then):
    async with Client(mcp) as client:  # connecting is the initialize handshake
        return await then(client)


def test_a_client_connects_lists_the_tool_with_its_schema_and_calls_it():
    mcp = _server().to_fastmcp()

    async def then(client):
        (tool,) = await client.list_tools()
        said = await client.call_tool("greet", {"who": "ann"})
        also = await client.call_tool("greet", {"who": "bo", "times": 2})
        return tool, said, also

    tool, said, also = asyncio.run(_session(mcp, then))
    assert mcp.name == "demo" and tool.name == "greet"
    assert tool.description == "Greet someone"
    assert tool.inputSchema["required"] == ["who"]
    assert tool.inputSchema["properties"]["who"]["type"] == "string"
    times = tool.inputSchema["properties"]["times"]
    assert {t["type"] for t in times["anyOf"]} == {
        "integer",
        "null",
    }  # optional, as declared
    assert said.content[0].text == "hi ann"
    assert (
        also.content[0].text == "hi bo hi bo"
    )  # an optional argument that was given arrives


def test_an_optional_argument_that_is_not_given_is_not_passed():
    seen = []
    server = MCPServer("demo")
    server.add_tool(
        MCPTool(
            "t",
            "t",
            {
                "type": "object",
                "properties": {"a": {"type": "string"}, "b": {"type": "string"}},
                "required": ["a"],
            },
            handler=lambda **kw: seen.append(kw) or "ok",
        )
    )

    async def then(client):
        await client.call_tool("t", {"a": "x"})

    asyncio.run(_session(server.to_fastmcp(), then))
    assert seen == [{"a": "x"}]


def test_a_tool_without_a_handler_runs_the_controller():
    class Controller:
        def invoke(self, data):
            return {"echo": data}

    server = MCPServer("demo", controller=Controller())
    server.add_tool(
        MCPTool(
            "go",
            "go",
            {
                "type": "object",
                "properties": {"x": {"type": "integer"}},
                "required": ["x"],
            },
        )
    )

    async def then(client):
        return await client.call_tool("go", {"x": 3})

    out = asyncio.run(_session(server.to_fastmcp(), then))
    assert "'x': 3" in out.content[0].text
