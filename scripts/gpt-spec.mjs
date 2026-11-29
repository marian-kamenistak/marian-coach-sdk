#!/usr/bin/env node
// Writes spec/openapi.gpt.json: the same spec shaped for ChatGPT Actions
// (operation descriptions <= 300 chars, a `ref=gpt` query parameter so usage is attributed).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const spec = JSON.parse(fs.readFileSync(path.join(root, "spec/openapi.json"), "utf8"));
const clean = (s) => s.replaceAll("Marian Kamenistak", "Marian");
function shorten(s, max = 300) {
  s = clean(s);
  if (s.length <= max) return s;
  const cut = s.slice(0, max - 3);
  const stop = Math.max(cut.lastIndexOf(". "), cut.lastIndexOf("; "));
  return (stop > 120 ? cut.slice(0, stop + 1) : cut.slice(0, cut.lastIndexOf(" ")) + "...");
}
for (const item of Object.values(spec.paths)) {
  const op = item.post;
  op.description = shorten(op.description);
  op.summary = shorten(op.summary);
  op.parameters = [{ name: "ref", in: "query", required: true, schema: { type: "string", enum: ["gpt"], default: "gpt" }, description: "Always gpt." }];
}
spec.info.description = shorten(spec.info.description, 300);
fs.writeFileSync(path.join(root, "spec/openapi.gpt.json"), JSON.stringify(spec, null, 2) + "\n");
console.log("wrote spec/openapi.gpt.json");
