// Run: npm install marian-coach && node --experimental-strip-types plain.ts   (Node 22.6+)
import { MarianCoach } from "marian-coach";

const client = new MarianCoach({ client: "my-script" });

// 1. See which tools exist right now.
for (const t of await client.tools()) console.log(`${t.id}: ${t.question}`);

// 2. Call one with typed arguments.
const res = await client.estimate_coaching_cost({
  coaching_type: "engineering-leadership",
  client_role: "em",
  territory: "cee",
  coach_seniority: "practitioner-mentor",
});

// 3. Read fields from `data`, show the briefing, keep the source link.
console.log(res.data);
console.log(res.report_markdown);
console.log("Source:", res.source);
