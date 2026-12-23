"""The exported FastAPI app answers JSON requests."""

import json

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient

from ayn.controllers import GenericController
from ayn.core import AgentFramework, AgentMetadata, ControllerConfig
from ayn.export.fastapi_export import _create_fastapi_app


class Echo(GenericController):
    """Says back what it was given."""

    def invoke(self, input_data, **kwargs):
        return {"input": input_data, **kwargs}

    async def ainvoke(self, input_data, **kwargs):
        return self.invoke(input_data, **kwargs)

    def stream(self, input_data, **kwargs):
        yield from str(input_data).split()


@pytest.fixture
def client():
    metadata = AgentMetadata(
        name="echo", description="echo", framework=AgentFramework.CUSTOM
    )
    return TestClient(_create_fastapi_app(Echo(metadata, ControllerConfig()), metadata))


def test_invoke_takes_a_json_body(client):
    answer = client.post("/invoke", json={"input_data": "hi", "kwargs": {"tone": "dry"}})
    assert answer.status_code == 200, answer.text
    assert answer.json() == {"result": {"input": "hi", "tone": "dry"}}
    assert client.post("/invoke", json={"input_data": [1, 2]}).json() == {
        "result": {"input": [1, 2]}
    }


def test_stream_takes_a_json_body(client):
    answer = client.post("/stream", json={"input_data": "one two"})
    assert answer.status_code == 200, answer.text
    chunks = [json.loads(line)["chunk"] for line in answer.text.splitlines()]
    assert chunks == ["one", "two"]


def test_the_request_is_a_body_in_the_schema(client):
    paths = client.get("/openapi.json").json()["paths"]
    for path in ("/invoke", "/stream"):
        assert "requestBody" in paths[path]["post"]
        assert not paths[path]["post"].get("parameters")
    assert client.post("/invoke", json={"kwargs": {}}).status_code == 422
