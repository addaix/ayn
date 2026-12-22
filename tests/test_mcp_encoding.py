"""How a tool's result becomes MCP text, with and without pydantic (addaix/ayn#13).

No py2mcp needed: these run wherever ayn is installed.
"""

import datetime
import enum
import json
import math
import pathlib
import threading

import pytest

from ayn.mcp import server as srv


class Color(enum.Enum):
    RED = "red"


VALUE = {
    "nan": math.nan,
    "inf": [math.inf, -math.inf],
    "bytes": b"\x00hi",
    "td": datetime.timedelta(days=1, seconds=3661.5),
    "tuple": (1, 2),
    "gen": (i for i in range(3)),
    "nested": {("a", 1): 1, Color.RED: 2, 3: 3, True: 4},
    "when": datetime.date(2026, 1, 2),
}


@pytest.fixture
def stdlib(monkeypatch):
    """The encoder used without pydantic."""
    monkeypatch.setattr(srv, "_dumps", srv._stdlib_dumps)


def test_without_pydantic_what_json_refuses_still_comes_back_as_json(stdlib):
    out = json.loads(srv._result_text(dict(VALUE, gen=(i for i in range(3)))))
    assert out["nan"] is None and out["inf"] == [None, None]
    assert out["bytes"] == "AGhp"  # base64
    assert out["td"] == "P1DT1H1M1.5S"
    assert out["tuple"] == [1, 2] and out["gen"] == [0, 1, 2]
    assert out["nested"] == {"('a', 1)": 1, "red": 2, "3": 3, "true": 4}
    assert out["when"] == "2026-01-02"


def test_without_pydantic_the_stdlib_encoder_keeps_the_same_shape():
    import dataclasses

    from ayn.mcp.server import _stdlib_dumps

    @dataclasses.dataclass
    class Holder:
        color: Color
        other: object

    assert json.loads(_stdlib_dumps({"h": Holder(Color.RED, 1j), "s": {1}})) == {
        "h": {"color": "red", "other": "1j"},
        "s": [1],
    }


@pytest.mark.parametrize(
    "td",
    [
        datetime.timedelta(seconds=59.123456),
        datetime.timedelta(microseconds=1),
        datetime.timedelta(seconds=123456.789012),
        datetime.timedelta(days=3),
        datetime.timedelta(days=400, hours=5),
        datetime.timedelta(days=365),
        datetime.timedelta(0),
        datetime.timedelta(seconds=-1.5),
        datetime.timedelta(days=-1),
        datetime.timedelta(days=-400, seconds=7),
    ],
)
def test_a_duration_is_written_as_pydantic_writes_it(td):
    pydantic_core = pytest.importorskip("pydantic_core")
    assert srv._iso_duration(td) == pydantic_core.to_json(td).decode().strip('"')


@pytest.mark.parametrize("depth", [5000, 100_000])
def test_deep_nesting_becomes_text_not_an_error(depth, stdlib):
    deep = []
    for _ in range(depth):
        deep = [deep]
    text = srv._result_text(deep)
    try:  # where str() itself reaches the bottom (3.12+ at 5,000), the text is its form
        str(deep)
    except RecursionError:
        assert text == srv._TOO_DEEP
    else:
        assert text.startswith("[[")


def test_a_mock_like_object_is_its_str_on_both_paths():
    from unittest import mock

    m = mock.Mock()
    assert json.loads(srv._stdlib_dumps({"x": m})) == {"x": str(m)}
    pytest.importorskip("pydantic_core")
    assert json.loads(srv._pydantic_dumps({"x": m})) == {"x": str(m)}


def test_a_proxy_to_a_model_is_written_as_the_model_on_both_paths():
    import weakref

    pydantic = pytest.importorskip("pydantic")

    class M(pydantic.BaseModel):
        a: int

    model = M(a=1)
    value = {"x": weakref.proxy(model)}
    assert json.loads(srv._stdlib_dumps(value)) == {"x": {"a": 1}}
    assert json.loads(srv._pydantic_dumps(value)) == {"x": {"a": 1}}


def _models():
    """name -> (value, its JSON): what the class says of itself must not matter."""
    import weakref

    pydantic = pytest.importorskip("pydantic")
    from pydantic.dataclasses import dataclass

    @dataclass
    class D:
        a: int

    @dataclass
    class Fields:
        a: int = pydantic.Field(1, serialization_alias="z")
        b: str = pydantic.Field("hidden", exclude=True)
        c: int = 2

        @pydantic.field_serializer("c")
        def _c(self, c):
            return f"<{c}>"

    class Raises(pydantic.BaseModel):
        a: int

        def model_dump(self, **kwargs):
            raise RuntimeError("no")

    class Overrides(Raises):
        def model_dump(self, **kwargs):
            return {"other": 1}

    class Holds(pydantic.BaseModel):
        x: object
        model_config = {"arbitrary_types_allowed": True}

    class Plain:
        def __str__(self):
            return "plain"

    class Aliased(pydantic.BaseModel):
        a: int = pydantic.Field(1, serialization_alias="z")

    d, overrides = D(1), Overrides(a=1)
    alive.extend([d, overrides])
    return {
        "a proxy to a pydantic dataclass": (weakref.proxy(d), {"a": 1}),
        "model_dump raises": (Raises(a=1), {"a": 1}),
        "model_dump overridden": (overrides, {"a": 1}),
        "a proxy to a model with model_dump overridden": (
            weakref.proxy(overrides),
            {"a": 1},
        ),
        "a field JSON has no type for": (Holds(x=Plain()), {"x": "plain"}),
        "an alias": (Aliased(), {"z": 1}),
        "a pydantic dataclass with an excluded field": (
            Fields(),
            {"z": 1, "c": "<2>"},
        ),
    }


alive = []  # what the proxies above point to


@pytest.mark.parametrize(
    "name",
    [
        "a proxy to a pydantic dataclass",
        "model_dump raises",
        "model_dump overridden",
        "a proxy to a model with model_dump overridden",
        "a field JSON has no type for",
        "an alias",
        "a pydantic dataclass with an excluded field",
    ],
)
def test_a_pydantic_value_is_written_by_its_serializer_on_both_paths(name):
    value, expected = _models()[name]
    assert json.loads(srv._stdlib_dumps({"x": value})) == {"x": expected}
    if srv._dumps is srv._pydantic_dumps:  # recent enough
        assert json.loads(srv._pydantic_dumps({"x": value})) == {"x": expected}


def test_another_class_with_a_model_dump_is_its_str_on_both_paths():
    class Duck:
        def model_dump(self, mode=None):
            return {"never": "written"}

        def __str__(self):
            return "duck"

    class AnswersAnything(Duck):
        def __getattr__(self, name):
            return Duck()

    value = {"x": Duck(), "y": AnswersAnything()}
    assert json.loads(srv._stdlib_dumps(value)) == {"x": "duck", "y": "duck"}
    pytest.importorskip("pydantic_core")
    assert json.loads(srv._pydantic_dumps({"x": Duck()})) == {"x": "duck"}


def test_a_root_model_is_its_root_on_both_paths():
    pydantic = pytest.importorskip("pydantic")
    value = {"xs": pydantic.RootModel[list[int]]([1, 2]), "n": pydantic.RootModel[int](3)}
    assert json.loads(srv._stdlib_dumps(value)) == {"xs": [1, 2], "n": 3}
    assert json.loads(srv._pydantic_dumps(value)) == {"xs": [1, 2], "n": 3}


@pytest.mark.parametrize("letter, base", [("Ƒ", "F"), ("ƒ", "f"), ("ǝ", "e"), ("Ǝ", "E")])
def test_latin_letters_with_no_decomposition_become_their_base(letter, base):
    assert srv._tool_name_part("a" + letter) == srv._tool_name_part("a" + base)


@pytest.mark.parametrize("depth", [100_000])
def test_deep_nesting_with_pydantic_becomes_text_not_an_error(depth):
    pytest.importorskip("pydantic_core")
    deep = {}
    for _ in range(depth):
        deep = {"a": deep}
    text = srv._result_text(deep)
    assert text.startswith("{") or text == srv._TOO_DEEP


def test_an_object_whose_attributes_raise_is_its_str(stdlib):
    class Odd:
        def __getattr__(self, name):
            raise RuntimeError("no")

        def __str__(self):
            return "odd"

    assert srv._result_text({"x": Odd()}) == '{"x": "odd"}'


def test_without_the_fast_path_a_pydantic_model_is_json_not_its_repr():
    pydantic = pytest.importorskip("pydantic")

    class M(pydantic.BaseModel):
        a: int
        b: datetime.date

    assert json.loads(
        srv._stdlib_dumps({"m": M(a=1, b=datetime.date(2026, 1, 2))})
    ) == {"m": {"a": 1, "b": "2026-01-02"}}


def test_both_encoders_agree_on_the_common_cases():
    pytest.importorskip("pydantic_core")
    value = {k: v for k, v in VALUE.items() if k not in ("gen", "nested")}
    assert json.loads(srv._pydantic_dumps(value)) == json.loads(
        srv._stdlib_dumps(value)
    )


def test_without_pydantic_a_circular_value_becomes_its_str(stdlib):
    loop = []
    loop.append(loop)
    assert srv._result_text(loop) == "[[...]]"


@pytest.mark.parametrize("encoder", ["stdlib", "pydantic"])
def test_a_top_level_value_whose_json_is_a_string_is_that_string(encoder, monkeypatch):
    if encoder == "pydantic":
        pytest.importorskip("pydantic_core")
    else:
        monkeypatch.setattr(srv, "_dumps", srv._stdlib_dumps)
    assert srv._result_text(pathlib.PurePosixPath("/x")) == "/x"
    assert srv._result_text(Color.RED) == "red"
    assert srv._result_text(datetime.date(2026, 1, 2)) == "2026-01-02"
    assert srv._result_text(
        {"p": pathlib.PurePosixPath("/x")}
    ) == '{"p": "/x"}'.replace(" ", "" if encoder == "pydantic" else " ")
    assert srv._result_text(3) == "3"


def test_a_pydantic_too_old_for_the_options_falls_back_to_the_stdlib(monkeypatch):
    def refuses(value):
        raise TypeError("unexpected keyword argument 'inf_nan_mode'")

    monkeypatch.setattr(srv, "_pydantic_dumps", refuses)
    assert srv._mk_dumps() is srv._stdlib_dumps


def test_names_in_another_script_get_tool_names_of_their_own():
    a, b = srv._tool_name_part("Агент"), srv._tool_name_part("Бот")
    assert a != b and a.startswith("agent_") and b.startswith("agent_")
    assert srv._tool_name_part("Агент v2").startswith("v2_")
    assert srv._tool_name_part("résumé bot") == "resume_bot"  # accents only: no hash
    assert srv._tool_name_part("Søren") == "Soren"  # spelt out: no hash
    assert (
        srv._tool_name_part("STRAẞE") == "STRASSE"
        and srv._tool_name_part("Ħaġar") == "Hagar"
    )
    assert len(srv._tool_name_part("Агент" * 100, max_len=20)) <= 20


def test_an_async_handler_runs_on_the_loop_thread():
    pytest.importorskip("py2mcp")
    import asyncio

    from fastmcp import Client

    from ayn.mcp import MCPServer, MCPTool

    seen = {}

    async def where():
        seen["thread"] = threading.get_ident()
        return "ok"

    server = MCPServer("demo")
    server.add_tool(MCPTool("where", "Where", {"type": "object"}, handler=where))

    async def go():
        seen["loop"] = threading.get_ident()
        async with Client(server.to_fastmcp()) as client:
            return await client.call_tool("where", {})

    asyncio.run(go())
    assert seen["thread"] == seen["loop"]


def test_a_dataclass_whose_unknown_attributes_raise_is_still_a_dict():
    import dataclasses

    @dataclasses.dataclass
    class D:
        data: dict

        def __getattr__(self, name):
            return self.__dict__["data"][name]  # a KeyError, not an AttributeError

    assert json.loads(srv._stdlib_dumps(D({"k": 1}))) == {"data": {"k": 1}}
    if srv._dumps is srv._pydantic_dumps:  # recent enough
        assert json.loads(srv._pydantic_dumps(D({"k": 1}))) == {"data": {"k": 1}}
