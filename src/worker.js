// zdr.dev Worker: canonical 301 redirects, /api/lead, /api/subscribe,
// read-only /api/v1/* JSON API, remote /mcp JSON-RPC endpoint, and /badge/{id}.svg.
import { EmailMessage } from "cloudflare:email";

const FROM = "leads@zdr.dev";
const MAX = 2000;
const CANONICAL_HOST = "zdr.dev";

const CORS_HEADERS = {
  "access-control-allow-origin": "*",
  "access-control-allow-methods": "GET, POST, OPTIONS",
  "access-control-allow-headers": "content-type, accept, mcp-session-id",
};

function clean(v, n = 300) {
  return String(v == null ? "" : v).replace(/[\r\n]+/g, " ").slice(0, n).trim();
}
function json(body, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...extraHeaders },
  });
}
function apiJson(body, status = 200) {
  return new Response(JSON.stringify(body, null, 2), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "public, max-age=300, stale-while-revalidate=3600",
      ...CORS_HEADERS,
    },
  });
}
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Registry cache per Worker isolate
let REG_CACHE = null;
async function loadRegistry(env, origin) {
  if (REG_CACHE) return REG_CACHE;
  const res = await env.ASSETS.fetch(new Request(new URL("/registry.json", origin)));
  if (!res.ok) throw new Error("registry unavailable");
  REG_CACHE = await res.json();
  return REG_CACHE;
}

function slugifyProvider(name) {
  return String(name || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

function fmtScore(score) {
  return Number(score).toFixed(1);
}

function notationOf(ep) {
  const flags = (ep.flags || []).join(",");
  const flagPart = flags ? ` (${flags})` : "";
  return `ZDR ${fmtScore(ep.score)}${flagPart} · ${ep.evidence || "B"}`;
}

function scoreColor(score) {
  const s = fmtScore(score);
  if (s === "0.0") return "#0b6e4f";
  if (s === "0.5") return "#157f3d";
  if (s === "1.0") return "#2f855a";
  if (s === "2.0") return "#b7791f";
  if (s === "3.0") return "#c05621";
  return "#b91c1c";
}

function escXml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function renderBadgeSvg(ep, lastVerified) {
  const left = "zdr.dev";
  const mid = notationOf(ep);
  const right = ep.verified || lastVerified || "";
  const color = scoreColor(ep.score);
  const lw = 56;
  const mw = Math.max(88, Math.round(mid.length * 7.1) + 16);
  const rw = right ? Math.max(72, Math.round(right.length * 6.5) + 14) : 0;
  const total = lw + mw + rw;
  const title = `${ep.provider} (${ep.id}): ${mid} · verified ${right}`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${total}" height="22" role="img" aria-label="${escXml(title)}">
  <title>${escXml(title)}</title>
  <rect width="${lw}" height="22" fill="#18181b"/>
  <rect x="${lw}" width="${mw}" height="22" fill="${color}"/>
  ${rw ? `<rect x="${lw + mw}" width="${rw}" height="22" fill="#27272a"/>` : ""}
  <g fill="#ffffff" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" font-size="11">
    <text x="${lw / 2}" y="15">${escXml(left)}</text>
    <text x="${lw + mw / 2}" y="15" font-weight="600">${escXml(mid)}</text>
    ${rw ? `<text x="${lw + mw + rw / 2}" y="15" fill="#d4d4d8">${escXml(right)}</text>` : ""}
  </g>
</svg>`;
}

function filterEndpoints(endpoints, opts) {
  let list = endpoints;
  if (opts.provider) {
    const p = String(opts.provider).toLowerCase();
    list = list.filter((e) => (e.provider || "").toLowerCase().includes(p) || slugifyProvider(e.provider) === p);
  }
  if (opts.lane) {
    const l = String(opts.lane).toLowerCase();
    list = list.filter((e) => (e.lane || "").toLowerCase() === l);
  }
  if (opts.max_score !== undefined && opts.max_score !== null && opts.max_score !== "") {
    const ms = Number(opts.max_score);
    if (!Number.isNaN(ms)) list = list.filter((e) => Number(e.score) <= ms);
  }
  if (opts.q) {
    const q = String(opts.q).toLowerCase();
    list = list.filter((e) =>
      [e.id, e.provider, e.scope, e.default_posture, e.carve_outs, e.zdr_path]
        .filter(Boolean)
        .join(" ")
        .toLowerCase()
        .includes(q)
    );
  }
  return list;
}

function summarizeEndpoint(ep, lastVerified) {
  return {
    id: ep.id,
    provider: ep.provider,
    provider_slug: slugifyProvider(ep.provider),
    scope: ep.scope,
    lane: ep.lane,
    score: ep.score,
    flags: ep.flags || [],
    evidence: ep.evidence,
    notation: notationOf(ep),
    verified: ep.verified || lastVerified,
    url: `https://zdr.dev/e/${ep.id}`,
    badge_url: `https://zdr.dev/badge/${ep.id}.svg`,
    default_posture: ep.default_posture,
    zdr_path: ep.zdr_path,
    carve_outs: ep.carve_outs,
    sources: ep.sources || [],
  };
}

async function handleApiV1(url, env) {
  const data = await loadRegistry(env, url.origin);
  const path = url.pathname;
  if (path === "/api/v1/scale" || path === "/api/v1/scale/") {
    return apiJson({
      version: "v1",
      spec_url: "https://zdr.dev/spec/v1",
      last_verified: data.last_verified,
      scale_direction: data.scale_direction,
      universal_floor: data.universal_floor,
      scores: data.scores,
      exception_flags: data.exception_flags,
      evidence_grades: data.evidence_grades,
    });
  }
  if (path === "/api/v1/providers" || path === "/api/v1/providers/") {
    const byProv = new Map();
    for (const ep of data.endpoints) {
      const p = ep.provider;
      if (!byProv.has(p)) byProv.set(p, []);
      byProv.get(p).push(ep);
    }
    const providers = [...byProv.entries()]
      .sort((a, b) => a[0].localeCompare(b[0]))
      .map(([provider, eps]) => {
        const scores = eps.map((e) => Number(e.score));
        const slug = slugifyProvider(provider);
        return {
          provider,
          slug,
          url: `https://zdr.dev/p/${slug}`,
          endpoint_count: eps.length,
          best_score: Math.min(...scores),
          worst_score: Math.max(...scores),
          endpoints: eps.map((e) => e.id),
        };
      });
    return apiJson({
      version: "v1",
      last_verified: data.last_verified,
      count: providers.length,
      providers,
    });
  }
  if (path === "/api/v1/endpoints" || path === "/api/v1/endpoints/") {
    const filtered = filterEndpoints(data.endpoints, {
      provider: url.searchParams.get("provider"),
      lane: url.searchParams.get("lane"),
      max_score: url.searchParams.get("max_score"),
      q: url.searchParams.get("q"),
    });
    return apiJson({
      version: "v1",
      last_verified: data.last_verified,
      count: filtered.length,
      endpoints: filtered.map((ep) => summarizeEndpoint(ep, data.last_verified)),
    });
  }
  if (path.startsWith("/api/v1/endpoints/")) {
    const id = decodeURIComponent(path.slice("/api/v1/endpoints/".length).replace(/\/$/, ""));
    const ep = data.endpoints.find((e) => e.id === id);
    if (!ep) return apiJson({ error: "not_found", id }, 404);
    return apiJson({
      version: "v1",
      last_verified: data.last_verified,
      endpoint: { ...summarizeEndpoint(ep, data.last_verified), origin: ep.origin, license: ep.license, hosting: ep.hosting, ledger: ep.ledger || [] },
    });
  }
  return apiJson({ error: "not_found" }, 404);
}

const MCP_TOOLS = [
  {
    name: "list_endpoints",
    description: "List AI endpoints in the zdr.dev registry with optional filters by provider, lane (zdr, api-default, enterprise), or max_score.",
    inputSchema: {
      type: "object",
      properties: {
        provider: { type: "string", description: "Filter by provider name or slug (e.g. openai, anthropic, aws)" },
        lane: { type: "string", enum: ["zdr", "api-default", "enterprise"], description: "Filter by lane" },
        max_score: { type: "number", description: "Return endpoints with score <= max_score (e.g. 1.0 for ZDR)" },
      },
    },
  },
  {
    name: "get_endpoint",
    description: "Fetch the full zdr.dev dossier record for a single endpoint ID, including score, flags, evidence grade, carve-outs, primary sources, and ledger.",
    inputSchema: {
      type: "object",
      properties: {
        id: { type: "string", description: "Endpoint ID (e.g. openai-api-zdr, bedrock-none-mode)" },
      },
      required: ["id"],
    },
  },
  {
    name: "search",
    description: "Search zdr.dev endpoints by keyword across provider, scope, default posture, carve-outs, and ZDR path.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Search query (e.g. mistral, caching, abuse, bedrock)" },
      },
      required: ["query"],
    },
  },
  {
    name: "get_scale",
    description: "Return The ZDR Scale v1.0 specification: levels (4.0 to 0.0), exception flags (s,f,h,r,x), evidence grades (V,A,B,C), and universal floor.",
    inputSchema: { type: "object", properties: {} },
  },
];

async function handleMcp(request, url, env) {
  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: CORS_HEADERS });
  }
  if (request.method === "GET") {
    return apiJson({
      name: "zdr-dev",
      version: "1.0.0",
      protocol: "MCP JSON-RPC 2.0 over Streamable HTTP (POST /mcp)",
      docs: "https://zdr.dev/api",
      tools: MCP_TOOLS.map((t) => t.name),
    });
  }
  if (request.method !== "POST") {
    return json({ error: "method_not_allowed" }, 405, CORS_HEADERS);
  }
  let rpc;
  try {
    rpc = await request.json();
  } catch {
    return json({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }, 400, CORS_HEADERS);
  }
  const id = rpc && rpc.id !== undefined ? rpc.id : null;
  const method = rpc && rpc.method;
  const params = (rpc && rpc.params) || {};

  if (method === "notifications/initialized") {
    return new Response(null, { status: 202, headers: CORS_HEADERS });
  }
  if (method === "ping") {
    return json({ jsonrpc: "2.0", id, result: {} }, 200, CORS_HEADERS);
  }
  if (method === "initialize") {
    return json({
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: "2025-03-26",
        capabilities: { tools: {} },
        serverInfo: { name: "zdr-dev", version: "1.0.0" },
      },
    }, 200, CORS_HEADERS);
  }
  if (method === "tools/list") {
    return json({ jsonrpc: "2.0", id, result: { tools: MCP_TOOLS } }, 200, CORS_HEADERS);
  }
  if (method === "tools/call") {
    const data = await loadRegistry(env, url.origin);
    const name = params.name;
    const args = params.arguments || {};
    let payload;
    if (name === "get_scale") {
      payload = {
        spec_url: "https://zdr.dev/spec/v1",
        last_verified: data.last_verified,
        scale_direction: data.scale_direction,
        universal_floor: data.universal_floor,
        scores: data.scores,
        exception_flags: data.exception_flags,
        evidence_grades: data.evidence_grades,
      };
    } else if (name === "list_endpoints") {
      const eps = filterEndpoints(data.endpoints, args);
      payload = {
        last_verified: data.last_verified,
        count: eps.length,
        endpoints: eps.map((e) => ({
          id: e.id,
          provider: e.provider,
          scope: e.scope,
          lane: e.lane,
          score: e.score,
          flags: e.flags || [],
          evidence: e.evidence,
          notation: notationOf(e),
          url: `https://zdr.dev/e/${e.id}`,
        })),
      };
    } else if (name === "get_endpoint") {
      const ep = data.endpoints.find((e) => e.id === args.id);
      if (!ep) {
        return json({
          jsonrpc: "2.0",
          id,
          result: { isError: true, content: [{ type: "text", text: JSON.stringify({ error: "not_found", id: args.id }) }] },
        }, 200, CORS_HEADERS);
      }
      payload = { last_verified: data.last_verified, endpoint: { ...summarizeEndpoint(ep, data.last_verified), ledger: ep.ledger || [] } };
    } else if (name === "search") {
      const eps = filterEndpoints(data.endpoints, { q: args.query || "" });
      payload = {
        query: args.query || "",
        count: eps.length,
        endpoints: eps.map((e) => summarizeEndpoint(e, data.last_verified)),
      };
    } else {
      return json({ jsonrpc: "2.0", id, error: { code: -32602, message: `Unknown tool: ${name}` } }, 200, CORS_HEADERS);
    }
    return json({
      jsonrpc: "2.0",
      id,
      result: { content: [{ type: "text", text: JSON.stringify(payload) }] },
    }, 200, CORS_HEADERS);
  }
  return json({ jsonrpc: "2.0", id, error: { code: -32601, message: `Method not found: ${method}` } }, 200, CORS_HEADERS);
}

// Lightweight rate limit: per hashed IP, per path, per hour, counted in KV.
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
  await env.LEAD_MAIL.send(new EmailMessage(FROM, env.LEAD_MAIL_TO || "pch@agi.security", raw));
}

async function handleLead(request, env) {
  const f = await readBody(request);
  if (clean(f.company_site)) return json({ ok: true });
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

function canonicalRedirect(request, url) {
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
    if (url.pathname === "/mcp" || url.pathname === "/mcp/") {
      return await handleMcp(request, url, env);
    }
    if (url.pathname.startsWith("/api/v1/")) {
      if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS_HEADERS });
      if (request.method !== "GET" && request.method !== "HEAD") return apiJson({ error: "method_not_allowed" }, 405);
      return await handleApiV1(url, env);
    }
    if (url.pathname.startsWith("/badge/")) {
      if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS_HEADERS });
      const rawId = decodeURIComponent(url.pathname.slice("/badge/".length)).replace(/\.svg$/, "");
      const data = await loadRegistry(env, url.origin);
      const ep = data.endpoints.find((e) => e.id === rawId);
      if (!ep) return new Response("Not found", { status: 404 });
      return new Response(renderBadgeSvg(ep, data.last_verified), {
        status: 200,
        headers: {
          "content-type": "image/svg+xml; charset=utf-8",
          "cache-control": "public, max-age=3600, stale-while-revalidate=86400",
          ...CORS_HEADERS,
        },
      });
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
