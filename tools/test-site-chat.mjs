// Local check for POST /api/site-chat (retrieval + SSE) with a stubbed AI upstream.
// Run: node tools/test-site-chat.mjs "question"
import { readFile } from "node:fs/promises";

const worker = (await import("../ai-worker/worker.js")).default;
const kbText = await readFile(new URL("../chatbot-kb.json", import.meta.url), "utf8");

let captured = null;
const realFetch = globalThis.fetch;
globalThis.fetch = async (url, init) => {
  const u = String(url);
  if (u.endsWith("chatbot-kb.json")) {
    return new Response(kbText, { headers: { "Content-Type": "application/json" } });
  }
  if (u.endsWith("/chat/completions")) {
    captured = JSON.parse(init.body);
    const enc = new TextEncoder();
    const body = new ReadableStream({
      start(c) {
        for (const piece of ["Namaste! ", "Yeh jawab test hai."]) {
          c.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: piece } }] })}\n\n`));
        }
        c.enqueue(enc.encode("data: [DONE]\n\n"));
        c.close();
      },
    });
    return new Response(body, { headers: { "Content-Type": "text/event-stream" } });
  }
  return realFetch(url, init);
};

const env = { AI_API_KEY: "test-key", AI_BASE_URL: "https://example.test/v1", AI_MODEL: "test-model", KB_URL: "https://kb.test/chatbot-kb.json" };
const questions = process.argv.slice(2).length ? process.argv.slice(2) : ["AI ke tutorials chahiye", "Is there any tool for PDF?"];

for (const q of questions) {
  captured = null;
  const req = new Request("https://worker.test/api/site-chat", {
    method: "POST",
    headers: { "Content-Type": "application/json", "CF-Connecting-IP": "1.2.3.4" },
    body: JSON.stringify({ messages: [{ role: "user", content: q }], page: "https://vktechlearn.online/" }),
  });
  const res = await worker.fetch(req, env);
  const text = await res.text();
  const frames = text.split("\n\n").filter(Boolean).map((line) => line.replace(/^data:\s*/, ""));
  const parsed = frames.map((f) => { try { return JSON.parse(f); } catch { return {}; } });
  const sources = parsed.find((f) => f.sources)?.sources || [];
  const deltas = parsed.filter((f) => f.delta).map((f) => f.delta).join("");
  const sys = captured?.messages?.[0]?.content || "";
  console.log(`\nQ: ${q}`);
  console.log(`  status=${res.status} streamed="${deltas}" done=${parsed.some((f) => f.done)}`);
  console.log(`  sources: ${sources.map((s) => s.u).join(" | ")}`);
  console.log(`  context sent: ${sys.includes("WEBSITE CONTEXT (real pages") ? "yes" : "none"} (${sys.length} chars)`);
}
