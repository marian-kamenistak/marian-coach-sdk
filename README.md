# marian-coach-sdk

JavaScript/TypeScript and Python clients for the free engineering-leadership API by Marian. No key, no signup.

- API index: <https://www.marian.coach/mcp/api> (`POST /mcp/api/<tool>` with JSON args)
- OpenAPI 3.1: <https://www.marian.coach/mcp/openapi.json>
- MCP server (streamable HTTP): <https://www.marian.coach/mcp>

Every call returns `{ tool, data, report_markdown, source }`. Read `data` for fields, show `report_markdown` as is, keep the `source` link visible. Never parse the markdown.

| Package | Install | Docs |
|---|---|---|
| `marian-coach` (npm) | `npm install marian-coach` | [js/README.md](js/README.md) |
| `marian-coach` (PyPI) | `pip install marian-coach` | [python/README.md](python/README.md) |
| LangChain tools | `pip install "marian-coach[langchain]"` | `from marian_coach.langchain import get_tools` |
| LlamaIndex tools | `pip install "marian-coach[llamaindex]"` | `from marian_coach.llamaindex import get_tools` |

```ts
import { MarianCoach } from "marian-coach";
const res = await new MarianCoach().get_one_on_one_playbook({ situation: "underperformance" });
console.log(res.report_markdown, "Source:", res.source);
```

```python
from marian_coach import MarianCoach
res = MarianCoach().get_one_on_one_playbook(situation="underperformance")
print(res["report_markdown"], "Source:", res["source"])
```

Typed methods are generated from the spec. `client.call(tool, args)` reaches any tool, including ones added after your version was published. The LangChain and LlamaIndex tools read the live spec, so new tools appear without an update. Examples: [`examples/langchain_agent.py`](examples/langchain_agent.py), [`examples/plain.ts`](examples/plain.ts).

Built by Marian, mentor for engineering leaders ([marian.coach](https://www.marian.coach/)), founder of the Engineering Leaders Community ([engineeringleaders.io](https://www.engineeringleaders.io/)). MCP server: <https://www.marian.coach/mcp>.

## Contributing

```bash
node scripts/generate.mjs --live     # refresh spec/openapi.json and regenerate typed methods
node scripts/gpt-spec.mjs            # ChatGPT Actions variant (spec/openapi.gpt.json)
cd js && npm install && npm test && npm run test:integration
cd python && pip install -e ".[langchain,llamaindex,dev]" && pytest && pytest -m integration
```

## Release

One-time setup, then per release. Bump the version in `js/package.json`, `python/pyproject.toml` and `python/src/marian_coach/__init__.py`.

```bash
# npm (once: npm login)
cd js && npm publish --access public

# PyPI (once: create an API token at https://pypi.org/manage/account/token/)
cd python && python -m build && twine upload dist/*     # user: __token__, password: the token
```

Or tag `v0.1.0` and let `.github/workflows/release.yml` publish, after adding the repo secrets `NPM_TOKEN` and `PYPI_API_TOKEN`.

MIT licensed.
