import io
import json
import urllib.error

import pytest

from marian_coach import MarianCoach, MarianCoachError
from marian_coach._generated import TOOL_IDS


class FakeRes:
    def __init__(self, body):
        self._b = json.dumps(body).encode()

    def read(self):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def make(body, seen):
    def opener(req, timeout=None):
        seen["req"] = req
        return FakeRes(body)

    return MarianCoach(opener=opener)


def test_call_posts_json_with_x_client():
    seen = {}
    c = make({"tool": "t", "data": None, "report_markdown": "r", "source": "s"}, seen)
    r = c.call("get_one_on_one_playbook", {"situation": "first-session"})
    req = seen["req"]
    assert req.full_url == "https://www.marian.coach/mcp/api/get_one_on_one_playbook"
    assert req.get_method() == "POST"
    assert req.get_header("X-client") == "sdk-py"
    assert json.loads(req.data) == {"situation": "first-session"}
    assert r["source"] == "s"


def test_typed_methods_drop_none():
    seen = {}
    c = make({"tool": "x"}, seen)
    c.calculate_developer_value(level="senior")
    assert json.loads(seen["req"].data) == {"level": "senior"}
    assert len(TOOL_IDS) >= 9
    for t in TOOL_IDS:
        assert callable(getattr(c, t))


def test_400_raises_with_message():
    def opener(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 400, "bad", {}, io.BytesIO(b'{"error":"invalid_arguments","message":"bad situation"}'))

    with pytest.raises(MarianCoachError) as e:
        MarianCoach(opener=opener).call("get_one_on_one_playbook", {})
    assert e.value.status == 400 and str(e.value) == "bad situation"


def test_langchain_tools_from_spec():
    pytest.importorskip("langchain_core")
    from marian_coach.langchain import get_tools

    spec = json.load(open(__file__.rsplit("/tests/", 1)[0] + "/../spec/openapi.json"))
    seen = {}
    c = make({"tool": "t", "data": None, "report_markdown": "BRIEFING", "source": "https://www.marian.coach/"}, seen)
    tools = get_tools(c, spec)
    assert len(tools) == 9
    t = next(x for x in tools if x.name == "get_one_on_one_playbook")
    out = t.invoke({"situation": "career-move"})
    assert "BRIEFING" in out and "Source: https://www.marian.coach/" in out
    assert json.loads(seen["req"].data) == {"situation": "career-move"}


def test_llamaindex_tools_from_spec():
    pytest.importorskip("llama_index.core")
    from marian_coach.llamaindex import get_tools

    spec = json.load(open(__file__.rsplit("/tests/", 1)[0] + "/../spec/openapi.json"))
    seen = {}
    c = make({"tool": "t", "data": None, "report_markdown": "BRIEFING", "source": "https://www.marian.coach/"}, seen)
    tools = get_tools(c, spec)
    assert len(tools) == 9
    t = next(x for x in tools if x.metadata.name == "get_one_on_one_playbook")
    out = t.call(situation="career-move")
    assert "BRIEFING" in str(out)
