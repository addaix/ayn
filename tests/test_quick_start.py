"""The Quick Start of each document runs as written, on a machine that never saw ayn."""

import re
import warnings
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    "document", ["README.md", "docs/README.md", "docs/GETTING_STARTED.md"]
)
def test_the_quick_start_runs(document, tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    monkeypatch.setenv("HOME", str(tmp_path))  # the registry's file goes under ~/.ayn
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    text = (ROOT / document).read_text(encoding="utf-8")
    section = text[text.index("Quick Start\n") :]
    code = re.search(r"```python\n(.*?)```", section, re.S).group(1)
    names = {}
    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)
        exec(compile(code, document, "exec"), names)
    assert names["result"]["status"] == "success"
    assert {"fastapi_app", "mcp_server", "chatgpt_action"} <= set(names["artifacts"])
