"""The LangServe export answers over HTTP, and the version is the installed one."""

import json
from importlib.metadata import version

import pytest

import ayn
from ayn import AgentMetadata, ControllerConfig, GenericController, export_as_langserve


class _Echo(GenericController):
    def invoke(self, input_data, **kwargs):
        return {"echo": input_data}

    async def ainvoke(self, input_data, **kwargs):
        return {"echo": input_data}

    def stream(self, input_data, **kwargs):
        yield from input_data.split()


@pytest.fixture(scope="module")
def client():
    pytest.importorskip("langserve")
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    meta = AgentMetadata(name="echo", description="d", framework="custom")
    # one event loop for the module: the SSE library keeps an event bound to its first one
    with TestClient(export_as_langserve(_Echo(meta, ControllerConfig()))) as client:
        yield client


def test_invoke(client):
    answer = client.post("/agent/invoke", json={"input": {"q": "hi"}})
    assert (answer.status_code, answer.json()["output"]) == (200, {"echo": {"q": "hi"}})


def test_batch(client):
    answer = client.post("/agent/batch", json={"inputs": ["a", "b"]})
    assert answer.json()["output"] == [{"echo": "a"}, {"echo": "b"}]


def test_stream_sends_the_controller_s_chunks(client):
    answer = client.post("/agent/stream", json={"input": "one two"})
    data = [line for line in answer.text.splitlines() if line.startswith("data: ")]
    assert data[-2:] == ['data: "one"', 'data: "two"']


def test_stream_log_reports_the_run_as_the_playground_reads_it(client):
    answer = client.post("/agent/stream_log", json={"input": "one two"})
    data = [line for line in answer.text.splitlines() if line.startswith("data: ")]
    ops = [op for line in data for op in json.loads(line[6:]).get("ops", [])]
    assert (ops[0]["op"], ops[0]["path"]) == ("replace", "")  # the initial state
    chunks = [op["value"] for op in ops if op["path"] == "/streamed_output/-"]
    assert chunks == ["one", "two"]


def test_stream_events_reports_the_run(client):
    answer = client.post("/agent/stream_events", json={"input": "one two"})
    data = [line for line in answer.text.splitlines() if line.startswith("data: ")]
    events = [json.loads(line[6:])["event"] for line in data]
    assert events[0] == "on_chain_start" and events[-1] == "on_chain_end"


def test_the_version_is_the_installed_one():
    assert ayn.__version__ == version("ayn")
