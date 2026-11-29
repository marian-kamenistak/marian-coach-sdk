import test from "node:test";
import assert from "node:assert/strict";
import { MarianCoach, MarianCoachError, TOOL_IDS } from "../dist/esm/index.js";

function fakeFetch(status, body, seen = {}) {
  return async (url, init) => {
    Object.assign(seen, { url, init });
    return { ok: status < 400, status, text: async () => JSON.stringify(body) };
  };
}

test("call posts JSON to /mcp/api/<tool> with x-client", async () => {
  const seen = {};
  const c = new MarianCoach({ fetch: fakeFetch(200, { tool: "t", data: null, report_markdown: "r", source: "s" }, seen) });
  const r = await c.call("get_one_on_one_playbook", { situation: "first-session" });
  assert.equal(seen.url, "https://www.marian.coach/mcp/api/get_one_on_one_playbook");
  assert.equal(seen.init.method, "POST");
  assert.equal(seen.init.headers["x-client"], "sdk-js");
  assert.deepEqual(JSON.parse(seen.init.body), { situation: "first-session" });
  assert.equal(r.source, "s");
});

test("generated methods exist for every spec tool", async () => {
  const seen = {};
  const c = new MarianCoach({ client: "langchain", fetch: fakeFetch(200, { tool: "x", data: {}, report_markdown: "", source: "" }, seen) });
  assert.ok(TOOL_IDS.length >= 9);
  for (const id of TOOL_IDS) assert.equal(typeof c[id], "function", id);
  await c.get_first_time_manager_guidance();
  assert.ok(seen.url.endsWith("/get_first_time_manager_guidance"));
  assert.equal(seen.init.headers["x-client"], "langchain");
});

test("400 becomes MarianCoachError with the API message", async () => {
  const c = new MarianCoach({ fetch: fakeFetch(400, { error: "invalid_arguments", message: "bad situation" }) });
  await assert.rejects(c.call("get_one_on_one_playbook", {}), (e) => e instanceof MarianCoachError && e.status === 400 && e.message === "bad situation");
});

test("tools() unwraps the index", async () => {
  const c = new MarianCoach({ fetch: fakeFetch(200, { tools: [{ id: "a" }] }) });
  assert.deepEqual(await c.tools(), [{ id: "a" }]);
});
