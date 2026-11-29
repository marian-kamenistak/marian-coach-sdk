// Hits the live API. Run: npm run test:integration
import test from "node:test";
import assert from "node:assert/strict";
import { MarianCoach, MarianCoachError } from "../dist/esm/index.js";

const c = new MarianCoach({ client: "sdk-js" });

test("live: typed method returns data, report and source", async () => {
  const r = await c.get_one_on_one_playbook({ situation: "underperformance" });
  assert.equal(r.tool, "get_one_on_one_playbook");
  assert.ok(r.report_markdown.length > 100);
  assert.match(r.source, /marian\.coach/);
});

test("live: index lists tools, each callable id is in the spec", async () => {
  const tools = await c.tools();
  assert.ok(tools.length >= 9);
  const spec = await c.spec();
  assert.equal(spec.openapi.startsWith("3.1"), true);
  for (const t of tools) assert.ok(spec.paths[`/mcp/api/${t.id}`], t.id);
});

test("live: call() works for any tool id", async () => {
  const r = await c.call("get_engineering_leadership_benchmarks", { topic: "team-health-thresholds" });
  assert.ok(r.data !== undefined);
});

test("live: bad args give MarianCoachError 400", async () => {
  await assert.rejects(c.call("get_one_on_one_playbook", {}), (e) => e instanceof MarianCoachError && e.status === 400);
});
