// YouTube Data API v3 (public data, needs YT_API_KEY) + OAuth (your channel: upload, comments, analytics).
import { createServer } from "node:http";
import { readFileSync, statSync, openSync, readSync, closeSync } from "node:fs";
import { execFile } from "node:child_process";
import { join } from "node:path";
import { DATA, readJSON, writeJSON } from "./store.mjs";

const API = "https://www.googleapis.com/youtube/v3";
const TOKEN = join(DATA, "youtube-token.json");
const SCOPES = [
  "https://www.googleapis.com/auth/youtube.upload",
  "https://www.googleapis.com/auth/youtube.force-ssl", // read + reply to comments
  "https://www.googleapis.com/auth/yt-analytics.readonly", // shares, saves-like metrics, subs gained
].join(" ");

export const hasKey = () => !!process.env.YT_API_KEY;
export const hasOAuth = () => !!readJSON(TOKEN, null)?.refresh_token;

async function get(path, params, auth = false) {
  const u = new URL(path.startsWith("http") ? path : API + path);
  for (const [k, v] of Object.entries(params)) u.searchParams.set(k, v);
  const headers = {};
  if (auth) headers.Authorization = "Bearer " + (await accessToken());
  else u.searchParams.set("key", process.env.YT_API_KEY);
  const r = await fetch(u, { headers });
  const j = await r.json();
  if (!r.ok) throw new Error(`YouTube ${path}: ${j.error?.message || r.status}`);
  return j;
}

// ---------- public research ----------
export async function channelByHandle(handle) {
  const j = await get("/channels", { part: "snippet,contentDetails,statistics", forHandle: handle.replace(/^@/, "") });
  const c = j.items?.[0];
  if (!c) throw new Error("channel not found: " + handle);
  return { id: c.id, title: c.snippet.title, uploads: c.contentDetails.relatedPlaylists.uploads, subs: +c.statistics.subscriberCount };
}

const secs = (iso) => { const m = iso.match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/) || []; return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };

export async function videoStats(ids, auth = false) {
  const out = [];
  for (let i = 0; i < ids.length; i += 50) {
    const j = await get("/videos", { part: "snippet,statistics,contentDetails", id: ids.slice(i, i + 50).join(",") }, auth);
    for (const v of j.items)
      out.push({ id: v.id, title: v.snippet.title, description: v.snippet.description?.slice(0, 400), published: v.snippet.publishedAt,
        seconds: secs(v.contentDetails.duration), views: +v.statistics.viewCount || 0, likes: +v.statistics.likeCount || 0,
        comments: +v.statistics.commentCount || 0 });
  }
  return out;
}

export async function lastUploads(playlistId, n = 30, auth = false) {
  const j = await get("/playlistItems", { part: "contentDetails", playlistId, maxResults: Math.min(n, 50) }, auth);
  return videoStats(j.items.map((i) => i.contentDetails.videoId), auth);
}

// ---------- OAuth (one-time: node agent.mjs login) ----------
export async function login() {
  const id = process.env.YT_CLIENT_ID, secret = process.env.YT_CLIENT_SECRET;
  if (!id || !secret) throw new Error("Set YT_CLIENT_ID and YT_CLIENT_SECRET in .env first (see SETUP.md step 2).");
  const port = 53682, redirect = `http://127.0.0.1:${port}/`;
  const url = "https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({ client_id: id, redirect_uri: redirect,
    response_type: "code", scope: SCOPES, access_type: "offline", prompt: "consent" });
  const code = await new Promise((resolve) => {
    const srv = createServer((req, res) => {
      const c = new URL(req.url, redirect).searchParams.get("code");
      res.end(c ? "Signed in. You can close this tab." : "No code.");
      if (c) { srv.close(); resolve(c); }
    }).listen(port);
    console.log("Opening Google sign-in in your browser...\n" + url);
    openBrowser(url);
  });
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", body: new URLSearchParams({ code, client_id: id,
    client_secret: secret, redirect_uri: redirect, grant_type: "authorization_code" }) });
  const t = await r.json();
  if (!t.refresh_token) throw new Error("No refresh token: " + JSON.stringify(t));
  writeJSON(TOKEN, { ...t, expires_at: Date.now() + t.expires_in * 1000 });
  console.log("Saved YouTube login to data/youtube-token.json");
}

async function accessToken() {
  const t = readJSON(TOKEN, null);
  if (!t?.refresh_token) throw new Error("Not signed in to YouTube. Run: node agent.mjs login");
  if (t.expires_at > Date.now() + 60000) return t.access_token;
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", body: new URLSearchParams({ refresh_token: t.refresh_token,
    client_id: process.env.YT_CLIENT_ID, client_secret: process.env.YT_CLIENT_SECRET, grant_type: "refresh_token" }) });
  const n = await r.json();
  if (!n.access_token) throw new Error("Token refresh failed: " + JSON.stringify(n));
  writeJSON(TOKEN, { ...t, access_token: n.access_token, expires_at: Date.now() + n.expires_in * 1000 });
  return n.access_token;
}

export async function myChannel() {
  const j = await get("/channels", { part: "snippet,contentDetails", mine: "true" }, true);
  const c = j.items[0];
  return { id: c.id, title: c.snippet.title, uploads: c.contentDetails.relatedPlaylists.uploads };
}

// Open a URL in the user's own browser on Windows, macOS or Linux.
function openBrowser(url) {
  const [cmd, args] = process.platform === "win32" ? ["cmd", ["/c", "start", "", url]]
    : process.platform === "darwin" ? ["open", [url]] : ["xdg-open", [url]];
  execFile(cmd, args, () => {}); // headless machine: the printed URL still works
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const CHUNK = 8 * 1024 * 1024; // 8 MB per request, so a big file never sits in memory
const RETRY_ON = new Set([500, 502, 503, 504]);

// Resumable, chunked upload. Works for Shorts and normal landscape videos.
// publishAt (ISO) schedules it (YouTube keeps it private until then); otherwise privacyStatus applies.
export async function upload(file, { title, description = "", tags = [], publishAt, madeForKids = false,
  privacyStatus = "private", categoryId = "28", onProgress } = {}) {
  const size = statSync(file).size;
  if (!size) throw new Error("Video file is empty: " + file);
  const status = { selfDeclaredMadeForKids: !!madeForKids };
  if (publishAt) { status.privacyStatus = "private"; status.publishAt = publishAt; }
  else status.privacyStatus = privacyStatus;
  const meta = { snippet: { title, description, tags, categoryId }, status };

  const init = await fetch("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", {
    method: "POST", headers: { Authorization: "Bearer " + (await accessToken()), "Content-Type": "application/json",
      "X-Upload-Content-Type": "video/*", "X-Upload-Content-Length": size }, body: JSON.stringify(meta) });
  if (!init.ok) throw new Error("upload init: " + (await init.text()));
  const session = init.headers.get("location");
  if (!session) throw new Error("upload init: no resumable session URL returned");

  const fd = openSync(file, "r");
  try {
    let offset = 0;
    while (offset < size) {
      const len = Math.min(CHUNK, size - offset);
      const buf = Buffer.allocUnsafe(len);
      readSync(fd, buf, 0, len, offset);

      let res = null, tries = 0;
      for (;;) {
        try {
          res = await fetch(session, { method: "PUT",
            headers: { "Content-Type": "video/*", "Content-Range": `bytes ${offset}-${offset + len - 1}/${size}` }, body: buf });
        } catch { res = null; }
        if (res && !RETRY_ON.has(res.status)) break;
        if (++tries >= 4) throw new Error(`upload: chunk ${offset}-${offset + len - 1} failed after ${tries} tries`
          + (res ? ` (HTTP ${res.status})` : " (network error)"));
        await sleep(1000 * 2 ** tries);
      }

      if (res.status === 308) { // session alive, more bytes needed
        const range = res.headers.get("range"); // e.g. "bytes=0-8388607"
        offset = range ? Number(range.split("-").pop()) + 1 : offset + len;
        onProgress?.(offset, size);
        continue;
      }
      const j = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error("upload: " + JSON.stringify(j.error || j));
      onProgress?.(size, size);
      return j.id;
    }
    throw new Error("upload: session finished without a video id");
  } finally {
    closeSync(fd);
  }
}

export async function setThumbnail(videoId, jpgFile) {
  const r = await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${videoId}`, { method: "POST",
    headers: { Authorization: "Bearer " + (await accessToken()), "Content-Type": "image/jpeg" }, body: readFileSync(jpgFile) });
  return r.ok;
}

export async function commentThreads(videoId) {
  const j = await get("/commentThreads", { part: "snippet,replies", videoId, maxResults: 50, order: "time" }, true);
  return j.items.map((t) => ({ id: t.id, text: t.snippet.topLevelComment.snippet.textOriginal, author: t.snippet.topLevelComment.snippet.authorDisplayName,
    replies: t.snippet.totalReplyCount, myReply: (t.replies?.comments || []).some((c) => c.snippet.authorChannelId?.value === t.snippet.channelId) }));
}

export async function reply(parentId, text) {
  const r = await fetch(API + "/comments?part=snippet", { method: "POST", headers: { Authorization: "Bearer " + (await accessToken()),
    "Content-Type": "application/json" }, body: JSON.stringify({ snippet: { parentId, textOriginal: text } }) });
  if (!r.ok) throw new Error("reply: " + (await r.text()));
}

// YouTube Analytics: views, shares, likes, subscribersGained, avg view % for one video.
export async function videoAnalytics(videoId, since) {
  const j = await get("https://youtubeanalytics.googleapis.com/v2/reports", { ids: "channel==MINE", startDate: since, endDate: new Date().toISOString().slice(0, 10),
    metrics: "views,shares,likes,comments,subscribersGained,averageViewPercentage", filters: "video==" + videoId }, true);
  const row = j.rows?.[0] || [];
  return Object.fromEntries(j.columnHeaders.map((h, i) => [h.name, row[i] ?? 0]));
}
