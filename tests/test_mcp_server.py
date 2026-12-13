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


def test_a_client_connects_lists_the_tool_with_its_schema_untouched_and_calls_it():
    server = _server()
    mcp = server.to_fastmcp()

    async def then(client):
        (tool,) = await client.list_tools()
        said = await client.call_tool("greet", {"who": "ann"})
        also = await client.call_tool("greet", {"who": "bo", "times": 2})
        return tool, said, also

    tool, said, also = asyncio.run(_session(mcp, then))
    assert (
        mcp.name == "demo"
        and tool.name == "greet"
        and tool.description == "Greet someone"
    )
    assert tool.inputSchema == server.tools[0].input_schema
    assert said.content[0].text == "hi ann"
    assert also.content[0].text == "hi bo hi bo"


def test_schemas_a_function_signature_cannot_carry_pass_through():
    schema = {
        "type": "object",
        "properties": {
            "first-name": {"type": "string", "description": "who"},
            "class": {"type": ["string", "null"], "enum": ["a", "b", None]},
            "self": {"$ref": "#/$defs/x"},
        },
        "required": ["first-name"],
        "$defs": {"x": {"type": "integer"}},
    }
    seen = []
    server = MCPServer("demo")
    server.add_tool(
        MCPTool("t", "t", schema, handler=lambda **kw: seen.append(kw) or "ok")
    )

    async def then(client):
        (tool,) = await client.list_tools()
        await client.call_tool("t", {"first-name": "x", "class": None, "self": 3})
        return tool

    tool = asyncio.run(_session(server.to_fastmcp(), then))
    # FastMCP inlines a $ref; everything else is untouched
    assert tool.inputSchema["properties"]["self"] == {"type": "integer"}
    inlined = {
        **schema,
        "properties": {**schema["properties"], "self": {"type": "integer"}},
    }
    assert {k: v for k, v in tool.inputSchema.items() if k != "$defs"} == {
        k: v for k, v in inlined.items() if k != "$defs"
    }
    assert seen == [
        {"first-name": "x", "class": None, "self": 3}
    ]  # as sent, null included


def test_two_tools_with_one_name_are_refused_not_silently_merged():
    server = _server()
    server.add_tool(MCPTool("greet", "again", {"type": "object"}))
    with pytest.raises(ValueError, match="greet"):
        server.to_fastmcp()


def test_a_handler_that_raises_is_a_tool_error_not_a_dead_server():
    server = MCPServer("demo")

    def boom():
        raise RuntimeError("no")

    server.add_tool(MCPTool("boom", "boom", {"type": "object"}, handler=boom))

    async def then(client):
        with pytest.raises(Exception, match="no"):
            await client.call_tool("boom", {})
        return await client.list_tools()  # the session is still up

    assert asyncio.run(_session(server.to_fastmcp(), then))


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


def test_a_slow_sync_handler_does_not_hold_up_the_other_calls():
    import time

    server = MCPServer("demo")
    server.add_tool(
        MCPTool(
            "slow",
            "slow",
            {"type": "object"},
            handler=lambda: time.sleep(0.4) or "done",
        )
    )

    async def then(client):
        began = time.monotonic()
        await asyncio.gather(client.call_tool("slow", {}), client.call_tool("slow", {}))
        return time.monotonic() - began

    assert (
        asyncio.run(_session(server.to_fastmcp(), then)) < 0.75
    )  # two 0.4 s calls overlapped


def test_what_cannot_be_served_is_refused_with_a_reason():
    server = MCPServer("demo")
    server.add_tool(MCPTool("t", "t", {"type": "string"}))
    with pytest.raises(ValueError, match="object schema"):
        server.to_fastmcp()
    with pytest.raises(TypeError, match="input_trans"):
        _server().to_fastmcp(input_trans=lambda d: d)
