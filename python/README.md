# marian-coach (Python)

Client for the free engineering-leadership API by Marian, with LangChain and LlamaIndex tools. No key, no signup, no dependencies for the core client (standard library only).

```bash
pip install marian-coach
pip install "marian-coach[langchain]"    # StructuredTool per API tool
pip install "marian-coach[llamaindex]"   # FunctionTool per API tool
```

```python
from marian_coach import MarianCoach

client = MarianCoach()
res = client.get_one_on_one_playbook(situation="underperformance")
print(res["report_markdown"])      # the briefing, show it as is
print("Source:", res["source"])    # keep this link visible
print(res["data"])                 # typed fields, when the tool has them
```

`client.call(tool, args)` reaches any tool by id, including tools newer than your installed version. `client.tools()` lists the live tools and `client.spec()` returns the OpenAPI 3.1 document. Read `data` for fields, never parse `report_markdown`.

## LangChain

```python
from marian_coach.langchain import get_tools
tools = get_tools()   # built from the live OpenAPI spec, new tools appear without an update
```

## LlamaIndex

```python
from marian_coach.llamaindex import get_tools
tools = get_tools()
```

Each tool returns the briefing followed by a `Source:` link.

Built by Marian, mentor for engineering leaders ([marian.coach](https://www.marian.coach/)), founder of the Engineering Leaders Community ([engineeringleaders.io](https://www.engineeringleaders.io/)). Also available as an MCP server: <https://www.marian.coach/mcp>.

Full docs and the JavaScript package: <https://github.com/marian-kamenistak/marian-coach-sdk>
