# marian-coach (JavaScript / TypeScript)

Typed client for the free engineering-leadership API by Marian. No key, no signup, zero dependencies, Node 18+ or any runtime with `fetch`.

```bash
npm install marian-coach
```

```ts
import { MarianCoach } from "marian-coach";

const client = new MarianCoach();
const res = await client.get_one_on_one_playbook({ situation: "underperformance" });

console.log(res.report_markdown); // the briefing, show it as is
console.log("Source:", res.source); // keep this link visible
console.log(res.data); // typed fields, when the tool has them
```

`client.call(tool, args)` reaches any tool by id, including tools newer than your installed version. `client.tools()` lists the live tools and `client.spec()` returns the OpenAPI 3.1 document. Read `data` for fields, never parse `report_markdown`.

Pass `{ client: "my-app" }` to name your integration in usage stats.

Built by Marian, mentor for engineering leaders ([marian.coach](https://www.marian.coach/)), founder of the Engineering Leaders Community ([engineeringleaders.io](https://www.engineeringleaders.io/)). Also available as an MCP server: <https://www.marian.coach/mcp>.

Full docs, the Python package and LangChain / LlamaIndex tools: <https://github.com/marian-kamenistak/marian-coach-sdk>
