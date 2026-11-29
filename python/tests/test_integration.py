"""Live API. Run: pytest -m integration"""
import pytest

from marian_coach import MarianCoach, MarianCoachError

pytestmark = pytest.mark.integration
c = MarianCoach()


def test_live_typed_method():
    r = c.get_one_on_one_playbook(situation="underperformance")
    assert r["tool"] == "get_one_on_one_playbook"
    assert len(r["report_markdown"]) > 100
    assert "marian.coach" in r["source"]


def test_live_index_matches_spec():
    tools = c.tools()
    spec = c.spec()
    assert spec["openapi"].startswith("3.1")
    for t in tools:
        assert f"/mcp/api/{t['id']}" in spec["paths"]


def test_live_bad_args():
    with pytest.raises(MarianCoachError) as e:
        c.call("get_one_on_one_playbook", {})
    assert e.value.status == 400


def test_live_langchain_agent_tools():
    pytest.importorskip("langchain_core")
    from marian_coach.langchain import get_tools

    tools = {t.name: t for t in get_tools()}
    out = tools["get_first_time_manager_guidance"].invoke({})
    assert "Source:" in out


def test_live_llamaindex_tools():
    pytest.importorskip("llama_index.core")
    from marian_coach.llamaindex import get_tools

    tools = {t.metadata.name: t for t in get_tools()}
    assert "Source:" in str(tools["get_first_time_manager_guidance"].call())
