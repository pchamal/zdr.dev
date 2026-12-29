// zdr.dev lead + subscribe handler. Deployed 2026-11-02.
// Stores each submission in KV (so nothing is lost if mail fails) and sends
// a plain-text notification through Cloudflare Email Routing.
import { EmailMessage } from "cloudflare:email";

const FROM = "leads@zdr.dev";
const MAX = 2000;

function clean(v, n = 300) {
  return String(v == null ? "" : v).replace(/[\r\n]+/g, " ").slice(0, n).trim();
}
function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json", "cache-control": "no-store" },
  });
}
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Lightweight rate limit: per hashed IP, per path, per hour, counted in KV.
// No cookies; the raw IP is never stored.
const RATE_LIMIT = 5;
async function ipHash(request) {
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  const data = new TextEncoder().encode("zdr.dev-rl:" + ip);
  const buf = await crypto.subtle.digest("SHA-256", data);
  return [...new Uint8Array(buf)].slice(0, 12).map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function rateLimited(request, env, path) {
  const hour = new Date().toISOString().slice(0, 13);
  const key = `rl:${path}:${hour}:${await ipHash(request)}`;
  const n = parseInt((await env.LEADS.get(key)) || "0", 10);
  if (n >= RATE_LIMIT) return true;
  await env.LEADS.put(key, String(n + 1), { expirationTtl: 3600 });
  return false;
}

async function readBody(request) {
  const type = request.headers.get("content-type") || "";
  if (type.includes("application/json")) return await request.json();
  const fd = await request.formData();
  return Object.fromEntries(fd.entries());
}

async function notify(env, subject, lines) {
  if (!env.LEAD_MAIL) return;
  const id = crypto.randomUUID();
  const raw = [
    `From: zdr.dev leads <${FROM}>`,
    `To: ${env.LEAD_MAIL_TO || "expert@zdr.dev"}`,
    `Subject: ${clean(subject, 200)}`,
    `Message-ID: <${id}@zdr.dev>`,
    `Date: ${new Date().toUTCString()}`,
    "MIME-Version: 1.0",
    "Content-Type: text/plain; charset=utf-8",
    "",
    ...lines,
  ].join("\r\n");
  // destination is fixed by the send_email binding in wrangler.jsonc
  await env.LEAD_MAIL.send(new EmailMessage(FROM, env.LEAD_MAIL_TO || "pch@agi.security", raw));
}

async function handleLead(request, env) {
  const f = await readBody(request);
  if (clean(f.company_site)) return json({ ok: true }); // honeypot
  const email = clean(f.email, 254);
  if (!EMAIL_RE.test(email)) return json({ ok: false, error: "email" }, 400);
  const leadType = clean(f.type, 40) || "lead";
  const rec = {
    kind: "lead",
    type: leadType,
    at: new Date().toISOString(),
    email,
    help: clean(f.help),
    provider: clean(f.provider),
    endpoint: clean(f.endpoint, 120),
    source_url: clean(f.source_url, 500),
    decision: clean(f.decision, 40),
    notes: String(f.notes || "").slice(0, MAX),
    page: clean(f.page, 300),
    country: request.cf && request.cf.country,
  };
  const key = `lead:${leadType}:${rec.at}:${crypto.randomUUID()}`;
  await env.LEADS.put(key, JSON.stringify(rec));
  const subjPrefix = leadType === "lead" ? "ZDR conversation request" : `zdr.dev [${leadType}]`;
  try {
    await notify(env, `${subjPrefix}${rec.provider ? " · " + rec.provider : ""}`, [
      `Type: ${rec.type}`,
      `Email: ${rec.email}`,
      `Help need: ${rec.help || "(not specified)"}`,
      `Provider: ${rec.provider || "(not specified)"}`,
      `Endpoint: ${rec.endpoint || "(not specified)"}`,
      `Source URL: ${rec.source_url || "(not specified)"}`,
      `Decision date: ${rec.decision || "(not specified)"}`,
      `From page: ${rec.page || "(unknown)"}`,
      "",
      rec.notes || "(no notes)",
      "",
      `KV key: ${key}`,
    ]);
    console.log("lead mail sent", key);
  } catch (e) {
    console.log("lead mail error", key, e && e.message);
    // Stored in KV already; do not fail the visitor.
  }
  return json({ ok: true });
}

async function handleSubscribe(request, env) {
  const f = await readBody(request);
  if (clean(f.company_site)) return json({ ok: true });
  const email = clean(f.email, 254);
  if (!EMAIL_RE.test(email)) return json({ ok: false, error: "email" }, 400);
  const endpoint = clean(f.endpoint, 120) || "all";
  await env.LEADS.put(`sub:${endpoint}:${email}`, JSON.stringify({ at: new Date().toISOString(), email, endpoint }));
  try {
    await notify(env, `zdr.dev alert signup · ${endpoint}`, [`Email: ${email}`, `Endpoint: ${endpoint}`]);
  } catch (e) {}
  return json({ ok: true });
}

const CANONICAL_HOST = "zdr.dev";

function canonicalRedirect(request, url) {
  // Only redirect for production hostnames (don't break workers.dev or localhost previews)
  const host = url.hostname.toLowerCase();
  const isProdHost = host === "zdr.dev" || host === "www.zdr.dev";
  const needsHttps = isProdHost && url.protocol === "http:";
  const needsApex = host === "www.zdr.dev";

  let path = url.pathname;
  let pathChanged = false;

  if (path === "/index.html" || path === "/index") {
    path = "/";
    pathChanged = true;
  } else if (path === "/zero-data-retention" || path === "/zero-data-retention.html") {
    path = "/what-is-zdr";
    pathChanged = true;
  } else if (path.endsWith("/index.html")) {
    path = path.slice(0, -"/index.html".length) || "/";
    pathChanged = true;
  } else if (path.endsWith(".html")) {
    path = path.slice(0, -".html".length);
    pathChanged = true;
  }

  if (needsHttps || needsApex || pathChanged) {
    const targetHost = isProdHost ? CANONICAL_HOST : url.host;
    const targetProto = isProdHost ? "https:" : url.protocol;
    const dest = `${targetProto}//${targetHost}${path}${url.search}`;
    return Response.redirect(dest, 301);
  }
  return null;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "GET" || request.method === "HEAD") {
      const redir = canonicalRedirect(request, url);
      if (redir) return redir;
      if (url.pathname === "/spec" || url.pathname === "/spec/" || url.pathname === "/spec/latest" || url.pathname === "/spec/latest/") {
        return Response.redirect(`${url.origin}/spec/v1`, 302);
      }
    }
    if (url.pathname === "/api/lead" || url.pathname === "/api/subscribe") {
      if (request.method !== "POST") return json({ ok: false, error: "method" }, 405);
      try {
        if (await rateLimited(request, env, url.pathname.slice(5))) {
          return json({ ok: false, error: "rate" }, 429);
        }
        return url.pathname === "/api/lead" ? await handleLead(request, env) : await handleSubscribe(request, env);
      } catch (e) {
        return json({ ok: false, error: "server" }, 500);
      }
    }
    return env.ASSETS.fetch(request);
  },
};
