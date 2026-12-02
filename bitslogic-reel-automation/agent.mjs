#!/usr/bin/env node
// Bitsnlogic content agent. Usage:
//   node agent.mjs run              daily pipeline (6 AM task): research -> ... -> asks you to approve
//   node agent.mjs tick             every 30 min: approval -> publish, replies, analytics
//   node agent.mjs step <name>      run one agent on today's run (research hooks strategy script factcheck style video framecheck cover approval publish)
//   node agent.mjs plan             only research -> fact-checked script, no video (cheap test)
//   node agent.mjs approve <eNN>    approve without Telegram
//   node agent.mjs upload <file>    upload your own video file to your channel (privacy / schedule / thumbnail)
//   node agent.mjs replies | analytics | seed | status | login | telegram-id | schedule
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, statSync } from "node:fs";
import { basename, resolve } from "node:path";
import * as A from "./agents.mjs";
import { runState, cfg, ROOT, contentMap, hookBank, lessons, posted, allRuns, currentRunId, newRunId } from "./lib/store.mjs";
import { work, costSoFar } from "./lib/llm.mjs";
import * as yt from "./lib/youtube.mjs";
import * as tg from "./lib/telegram.mjs";

const PIPE = ["research", "hooks", "strategy", "script", "factcheck", "style", "video", "framecheck", "cover", "approval", "publish"];
const PLAN = PIPE.slice(0, 6);

async function pipeline(steps, id = currentRunId()) {
  const s = runState(id);
  if (!contentMap.get().length) A.seed();
  console.log(`Run ${s.date}${s.done.length ? " (resuming after " + s.done.at(-1) + ")" : ""}`);
  for (const step of steps) {
    if (s.done.includes(step)) continue;
    console.log(`> ${step}`);
    s.current = step; s.failed = null; s.save();
    try {
      await A[step](s);
      s.current = null;
    } catch (e) {
      s.current = null; s.failed = step;
      s.note(`${step} FAILED: ${e.message}`);
      await tg.notify(`Content agent stopped at "${step}": ${e.message.slice(0, 300)}`).catch(() => {});
      process.exitCode = 1;
      return s;
    }
    if (step === "approval" && !s.approved) {
      s.save();
      if (s.editRequest) await applyEdit(s);
      return s; // the 30-min tick picks it up again
    }
    s.mark(step);
  }
  console.log(`Done. Claude usage this run: ~$${costSoFar().toFixed(2)} at API list price (covered by your Claude plan when using Claude Code login).`);
  return s;
}

async function applyEdit(s) {
  const note = s.editRequest;
  s.editRequest = null; s.asked = false; s.save();
  await work(`The creator asked for this change to episode ${s.episode}: "${note}".
Apply it in src/ep/${s.episode}.tsx (and in src/scripts.json only if they asked to change words; then also rerun node scripts/make-voice.mjs ${s.episode} and node scripts/make-audio.mjs). Run npx tsc --noEmit, then node scripts/sheet.mjs ${s.episode} 36 and check out/review/${s.episode}.jpg.`,
  { cwd: resolve(ROOT, cfg().video.project), tools: "Read,Edit,Write,Glob,Grep,Bash(node:*),Bash(npx tsc:*)" });
  execFileSync("node", ["scripts/render.mjs", s.episode], { cwd: resolve(ROOT, cfg().video.project), stdio: "inherit" });
  s.note("edit applied and re-rendered, asking again");
  await A.approval(s);
}

const [cmd, arg] = process.argv.slice(2);
switch (cmd) {
  case "run": await pipeline(PIPE, arg === "--new" ? newRunId() : currentRunId()); break;
  case "plan": { const s = await pipeline(PLAN, arg === "--new" ? newRunId() : currentRunId()); if (s.script) console.log("\n" + s.script.title + "\n" + s.script.lines.map((l, i) => `${i}: ${l}`).join("\n")); break; }
  case "tick": {
    // Any run from the last 3 days that is waiting for approval or publish.
    for (const f of allRuns().slice(-6)) {
      const id = f.replace(".json", ""), s = runState(id);
      if (Date.now() - new Date(s.date.slice(0, 10)) < 3 * 864e5 && s.done.includes("cover") && !s.done.includes("publish")) await pipeline(PIPE, id);
    }
    await A.replies().catch((e) => console.log("  reply failed: " + e.message));
    await A.analytics().catch((e) => console.log("  analytics failed: " + e.message));
    break;
  }
  case "step": {
    const s = runState(currentRunId()); s.current = arg; s.failed = null; s.save();
    try { await A[arg](s); s.current = null; s.mark(arg); }
    catch (e) { s.current = null; s.failed = arg; s.note(`${arg} FAILED: ${e.message}`); process.exitCode = 1; }
    break;
  }
  case "dashboard": (await import("./lib/dashboard.mjs")).serve(Number(arg) || 4777); break;
  case "approve": tg.approveLocal(arg); console.log(`Approved ${arg}. The next tick (or: node agent.mjs tick) will publish it.`); break;
  case "replies": await A.replies(); break;
  case "analytics": await A.analytics(); break;
  case "seed": A.seed(); break;
  case "login": await yt.login(); break;
  case "upload": await uploadCli(process.argv.slice(3)); break;
  case "telegram-id": {
    const r = await (await fetch(`https://api.telegram.org/bot${process.env.TELEGRAM_BOT_TOKEN}/getUpdates`)).json();
    const ids = [...new Set((r.result || []).map((u) => u.message?.chat?.id).filter(Boolean))];
    console.log(ids.length ? "Put this in .env as TELEGRAM_CHAT_ID=" + ids[0] : "Send your bot any message on Telegram first, then run this again.");
    break;
  }
  case "status": {
    const m = contentMap.get();
    console.log(`Hook bank: ${hookBank.get().length} | Content map: ${m.length} (${m.filter((x) => x.status === "proven").length} proven, ${m.filter((x) => x.status === "made").length} made) | Lessons: ${lessons.get().length} | Posted by agent: ${posted.get().length}`);
    console.log(`Keys: YouTube API ${yt.hasKey() ? "yes" : "NO"} | YouTube login ${yt.hasOAuth() ? "yes" : "NO"} | Telegram ${tg.hasTelegram() ? "yes" : "NO"}`);
    const last = allRuns().at(-1);
    if (last) { const s = runState(last.replace(".json", "")); console.log(`Last run ${s.date}: done ${s.done.join(" > ") || "-"}\n` + s.log.slice(-8).join("\n")); }
    break;
  }
  case "schedule": {
    const node = process.execPath, here = resolve(ROOT, "agent.mjs");
    const mk = (name, sched, sub) => execFileSync("schtasks", ["/Create", "/F", "/TN", name, "/TR", `cmd /c cd /d "${ROOT}" && "${node}" "${here}" ${sub} >> "${ROOT}\\data\\agent.log" 2>&1`, ...sched], { stdio: "inherit" });
    mk("Bitsnlogic Agent Daily", ["/SC", "DAILY", "/ST", "06:00"], "run");
    mk("Bitsnlogic Agent Tick", ["/SC", "MINUTE", "/MO", "30"], "tick");
    console.log("Scheduled: daily run at 06:00, tick every 30 min. Log: data/agent.log. Remove with: schtasks /Delete /TN \"Bitsnlogic Agent Daily\" /F");
    break;
  }
  default: console.log(help());
}
const UPLOAD_HELP = `Upload one video file to your own channel:

  node agent.mjs upload "C:\\videos\\my-short.mp4" --title "My short" --privacy unlisted

Options:
  --title <text>            video title (default: file name, max 100 chars)
  --description <text>      description / caption
  --description-file <txt>  read the description from a text file (multiline, #shorts etc.)
  --tags "a, b, c"          comma separated tags (total 500 chars max)
  --privacy private|unlisted|public   default private
  --at "2026-12-05 18:00"   schedule it: uploaded private, YouTube makes it public at that time
  --thumbnail <cover.jpg>   set a custom thumbnail (channel must be verified)
  --category <id>           YouTube category id, default 28 (Science & Technology)
  --kids                    declare the video as made for kids
  --dry-run                 validate everything and print the upload payload, upload nothing

Needs a one-time sign in first: copy .env.example to .env, add YT_CLIENT_ID and
YT_CLIENT_SECRET, then run: node agent.mjs login`;

function parseFlags(argv) {
  const flags = {}, rest = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) { rest.push(a); continue; }
    const [k, inline] = a.slice(2).split("=");
    if (inline !== undefined) flags[k] = inline;
    else if (argv[i + 1] && !argv[i + 1].startsWith("--")) flags[k] = argv[++i];
    else flags[k] = true;
  }
  return { flags, rest };
}

function parseWhen(value) {
  // "2026-12-05 18:00" is read in the machine's own timezone; a full ISO string is used as-is.
  const d = new Date(String(value).replace(" ", "T"));
  if (isNaN(d)) throw new Error(`--at is not a date: ${value}`);
  if (d - Date.now() < 5 * 60000) throw new Error("--at must be at least 5 minutes in the future (YouTube rejects past times)");
  return d.toISOString();
}

async function uploadCli(argv) {
  const { flags, rest } = parseFlags(argv);
  if (flags.help) { console.log(UPLOAD_HELP); return; }
  const file = rest[0] || (typeof flags.file === "string" ? flags.file : null);
  if (!file) { console.log(UPLOAD_HELP); process.exitCode = 1; return; }

  const abs = resolve(file);
  if (!existsSync(abs) || !statSync(abs).isFile()) throw new Error("video file not found: " + abs);
  if (statSync(abs).size > 256 * 1024 ** 3) throw new Error("YouTube's limit is 256 GB per file");

  const title = String(flags.title || basename(abs).replace(/\.[^.]+$/, "")).slice(0, 100);
  let description = typeof flags.description === "string" ? flags.description : "";
  if (typeof flags["description-file"] === "string") {
    const p = resolve(flags["description-file"]);
    if (!existsSync(p)) throw new Error("description file not found: " + p);
    description = readFileSync(p, "utf8");
  }
  const tags = (typeof flags.tags === "string" ? flags.tags.split(",") : []).map((t) => t.trim()).filter(Boolean);
  const privacyStatus = typeof flags.privacy === "string" ? flags.privacy : "private";
  if (!["private", "unlisted", "public"].includes(privacyStatus)) throw new Error("--privacy must be private, unlisted or public");
  const publishAt = typeof flags.at === "string" ? parseWhen(flags.at) : undefined;
  const categoryId = typeof flags.category === "string" ? flags.category : "28";
  const thumbnail = typeof flags.thumbnail === "string" ? resolve(flags.thumbnail) : null;
  if (thumbnail && !existsSync(thumbnail)) throw new Error("thumbnail not found: " + thumbnail);

  const plan = { file: abs, bytes: statSync(abs).size, title, description: description.length, tags: tags.length,
    privacy: publishAt ? "scheduled" : privacyStatus, publishAt, categoryId, madeForKids: !!flags.kids, thumbnail };

  if (flags["dry-run"]) {
    console.log("Dry run — nothing was uploaded.\n" + JSON.stringify(plan, null, 2));
    if (!yt.hasOAuth()) console.log("\nNote: YouTube login not found yet, run: node agent.mjs login");
    return;
  }
  if (!yt.hasOAuth()) throw new Error("Not signed in to YouTube. Copy .env.example to .env with YT_CLIENT_ID and YT_CLIENT_SECRET, then run: node agent.mjs login");

  console.log(`Uploading ${basename(abs)} (${(plan.bytes / 1048576).toFixed(1)} MB) — ${title}`);
  let lastPct = -1;
  const id = await yt.upload(abs, { title, description, tags, publishAt,
    privacyStatus, categoryId, madeForKids: !!flags.kids,
    onProgress: (done, total) => {
      const pct = Math.floor((done / total) * 100);
      if (pct >= lastPct + 10 || pct === 100) { lastPct = pct; console.log(`  ${pct}%`); }
    } });

  let thumbNote = "";
  if (thumbnail) thumbNote = (await yt.setThumbnail(id, thumbnail).catch(() => false)) ? "\nThumbnail set." : "\nThumbnail upload failed (channel needs verification) — set it in YouTube Studio.";

  console.log(`\nDone. https://youtu.be/${id}\n${publishAt ? "Scheduled, goes public " + new Date(publishAt).toLocaleString() : "Privacy: " + privacyStatus}${thumbNote}`);
}

function help() { return "Commands: run | plan | tick | dashboard | step <name> | approve <eNN> | upload <file> | replies | analytics | seed | status | login | telegram-id | schedule"; }
