"""``MCPServer.to_fastmcp`` serves real MCP: a client completes the handshake and calls a tool (addaix/ayn#9)."""

import asyncio
import json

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
    assert json.loads(out.content[0].text) == {"echo": {"x": 3}}  # JSON, not a repr (#11)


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


async def _add(a: int, b: int) -> dict:
    await asyncio.sleep(0)
    return {"sum": a + b, "note": None}


def _async_server() -> MCPServer:
    server = MCPServer("demo")
    schema = {
        "type": "object",
        "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
    }
    server.add_tool(MCPTool("add", "Add", schema, handler=_add))
    server.add_tool(
        MCPTool("nothing", "Nothing", {"type": "object"}, handler=lambda: None)
    )
    return server


def test_an_async_handler_is_awaited_and_a_dict_comes_back_as_json():
    """Before addaix/ayn#11 the client read "<coroutine object ...>", and a dict's repr."""
    mcp = _async_server().to_fastmcp()

    async def then(client):
        added = await client.call_tool("add", {"a": 2, "b": 3})
        nothing = await client.call_tool("nothing", {})
        return added, nothing

    added, nothing = asyncio.run(_session(mcp, then))
    assert json.loads(added.content[0].text) == {"sum": 5, "note": None}
    assert nothing.content[0].text == "null"


def test_the_json_rpc_handler_awaits_an_async_handler_in_or_out_of_an_event_loop():
    handle = _async_server().to_json_rpc_handler()
    request = {
        "id": 1,
        "method": "tools/call",
        "params": {"name": "add", "arguments": {"a": 1, "b": 1}},
    }
    answer = handle(request)["result"]["content"][0]["text"]
    assert json.loads(answer) == {"sum": 2, "note": None}

    async def from_async_code():
        return handle(request)

    inside = asyncio.run(from_async_code())["result"]["content"][0]["text"]
    assert json.loads(inside) == {"sum": 2, "note": None}


def test_the_default_tool_of_an_agent_whose_name_has_a_space_is_a_valid_tool_name():
    from ayn.controllers import GenericController
    from ayn.core import AgentFramework, AgentMetadata, ControllerConfig
    from ayn.mcp import controller_to_mcp_server

    meta = AgentMetadata(
        name="Research Agent (v2)", description="d", framework=AgentFramework.CUSTOM
    )
    server = controller_to_mcp_server(GenericController(meta, ControllerConfig()), meta)
    assert server.tools[0].name == "Research_Agent_v2_invoke"


def test_a_dict_holding_values_json_has_no_type_for_comes_back_as_json():
    """Review 1 of addaix/ayn#12: a date or a model inside a dict fell back to the repr."""
    import dataclasses
    import datetime
    import decimal

    import pydantic

    class Model(pydantic.BaseModel):
        when: datetime.datetime

    @dataclasses.dataclass
    class Price:
        amount: decimal.Decimal

    result = {
        "model": Model(when=datetime.datetime(2026, 1, 2, 3, 4)),
        "price": Price(decimal.Decimal("9.90")),
        "day": datetime.date(2026, 1, 2),
    }
    server = MCPServer("demo")
    server.add_tool(MCPTool("get", "Get", {"type": "object"}, handler=lambda: result))
    text = server.handle_call_tool("get", {})["content"][0]["text"]
    assert json.loads(text) == {
        "model": {"when": "2026-01-02T03:04:00"},
        "price": {"amount": "9.90"},
        "day": "2026-01-02",
    }


def test_a_valid_agent_name_is_kept_and_a_long_one_cut_to_fit():
    from ayn.controllers import GenericController
    from ayn.core import AgentFramework, AgentMetadata, ControllerConfig
    from ayn.mcp import controller_to_mcp_server

    def default_tool_name(name):
        meta = AgentMetadata(name=name, description="d", framework=AgentFramework.CUSTOM)
        controller = GenericController(meta, ControllerConfig())
        return controller_to_mcp_server(controller, meta).tools[0].name

    assert default_tool_name("_my.agent-1_") == "_my.agent-1__invoke"
    long_name = default_tool_name("a" * 300)
    assert len(long_name) == 128 and long_name.endswith("_invoke")


def _text_of(result) -> str:
    server = MCPServer("demo")
    server.add_tool(MCPTool("get", "Get", {"type": "object"}, handler=lambda: result))
    return server.handle_call_tool("get", {})["content"][0]["text"]


def test_a_value_without_a_json_form_becomes_its_str_where_it_sits():
    """Review 2 of addaix/ayn#12: one such value turned the whole result into a repr."""
    import math
    from unittest.mock import Mock

    from ayn.core import AgentFramework, AgentMetadata

    meta = AgentMetadata(name="a", description="d", framework=AgentFramework.CUSTOM)
    out = json.loads(_text_of({"meta": meta, "score": math.nan, "m": Mock(), "ok": 1}))
    assert out["meta"]["framework"] == "custom" and out["meta"]["name"] == "a"
    assert out["score"] is None and out["ok"] == 1
    assert out["m"].startswith("<Mock")  # an object answering every attribute: no loop


def test_without_pydantic_the_stdlib_encoder_keeps_the_same_shape():
    import dataclasses
    import enum

    from ayn.mcp.server import _stdlib_dumps

    class Color(enum.Enum):
        RED = "red"

    @dataclasses.dataclass
    class Holder:
        color: Color
        other: object

    assert json.loads(_stdlib_dumps({"h": Holder(Color.RED, 1j), "s": {1}})) == {
        "h": {"color": "red", "other": "1j"},
        "s": [1],
    }


def test_an_async_handler_called_from_a_running_loop_sees_the_callers_context():
    import contextvars

    who = contextvars.ContextVar("who", default="unset")

    async def whoami():
        return who.get()

    server = MCPServer("demo")
    server.add_tool(MCPTool("whoami", "Who", {"type": "object"}, handler=whoami))

    async def from_async_code():
        who.set("caller")
        return server.handle_call_tool("whoami", {})["content"][0]["text"]

    assert asyncio.run(from_async_code()) == "caller"
