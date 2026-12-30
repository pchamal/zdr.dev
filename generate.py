#!/usr/bin/env python3
"""Generate the zdr.dev static registry from seed JSON. Redesign 2026-09-05."""

from __future__ import annotations

import html
import json
from urllib.parse import urlparse, quote
import os
import shutil
from pathlib import Path

import gen_ux
import gen_seo
import gen_plan

ROOT = Path(__file__).resolve().parent
SITE = Path(os.environ.get("ZDR_SITE", str(ROOT)))
SRC = ROOT / "registry.json"

FONT_HREF = (
    "https://fonts.googleapis.com/css2?"
    "family=Archivo:wght@400;500;600&"
    "family=IBM+Plex+Mono:ital,wght@0,400;0,500;0,600;1,400&"
    "family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400"
    "&display=swap"
)

DIAL = (
    '<svg class="dial" width="20" height="20" viewBox="0 0 48 48" fill="none" '
    'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<circle cx="24" cy="26" r="18" stroke="currentColor" stroke-width="3"/>'
    '<line x1="24" y1="1" x2="24" y2="14" stroke="currentColor" stroke-width="3"/>'
    "</svg>"
)

LABELS = {
    "oracle-oci-genai-dedicated": "oracle/oci-genai · dedicated",
    "oracle-oci-genai-ondemand": "oracle/oci-genai · on-demand",
    "ibm-watsonx-ai": "ibm/watsonx.ai · foundation models",
    "snowflake-cortex-ai": "snowflake/cortex-ai · default",
    "databricks-ai-assistive-zdr": "databricks/ai-assistive · partner zdr",
    "openai-chatgpt-enterprise-edu": "openai/chatgpt · enterprise & edu",
    "anthropic-claude-for-work": "anthropic/claude-for-work · chat",
    "google-gemini-workspace": "google/gemini · workspace",
    "microsoft-365-copilot": "microsoft/m365-copilot · tenant",
    "perplexity-embeddings-api": "perplexity/embeddings · zdr default",
    "perplexity-api-default": "perplexity/api · default",
    "inference-net-zdr": "inference.net/api · zdr default",
    "featherless-api": "featherless/api · stateless",
    "friendliai-api": "friendliai/api · default",
    "openai-whisper-transcriptions": "openai/audio-transcriptions · default",
    "openai-moderations-api": "openai/moderations · default",
    "openai-realtime-api-default": "openai/realtime · default",
    "openai-embeddings-api-default": "openai/embeddings · default",
    "google-gemini-code-assist": "google/gemini-code-assist · std & ent",
    "sourcegraph-cody-enterprise": "sourcegraph/cody · enterprise",
    "cognition-devin-default": "cognition/devin · default",
    "aws-amazon-q-developer-pro": "aws/amazon-q-developer · pro",
    "google-cloud-stt-sync-streaming": "google/cloud-stt · sync & streaming",
    "google-cloud-stt-async": "google/cloud-stt · async",
    "speechmatics-realtime": "speechmatics/realtime · websocket",
    "speechmatics-batch": "speechmatics/batch · 7d",
    "gladia-enterprise-zdr": "gladia/stt · enterprise zdr",
    "gladia-api-standard": "gladia/stt · free & standard",
    "rev-ai-async-api": "rev-ai/async-stt · 30d max",
    "voyage-ai-api-default": "voyage-ai/api · default",
    "helicone-omit-logs": "helicone/gateway · omit logs",
    "langsmith-cloud-base": "langchain/langsmith-cloud · base 14d",
    "langfuse-cloud-default": "langfuse/cloud · default",
    "openai-api-default": "openai/api · default",
    "openai-api-zdr": "openai/api · zdr org",
    "anthropic-api-default": "anthropic/api · default",
    "anthropic-api-zdr-noncovered": "anthropic/api · zdr org, non-covered",
    "anthropic-covered-models": "anthropic/claude-covered · all platforms",
    "gemini-api-paid": "google/gemini-api · paid tier",
    "vertex-geap": "google/vertex · geap",
    "azure-openai-foundry": "microsoft/azure-openai · foundry",
    "bedrock-none-mode": "aws/bedrock · mode:none",
    "mistral-zdr": "mistral/api · zdr approved",
    "xai-zdr": "xai/api · zdr toggled",
    "groq-zdr": "groq/api · zdr toggled",
    "together-default": "together/api · prompt storage on",
    "together-zdr": "together/api · zdr on",
    "fireworks-open-models": "fireworks/api · open models",
    "cerebras": "cerebras/api · inference",
    "meta-model-api": "meta/model-api",
    "deepseek-api-firstparty": "deepseek/api · first-party",
    "mistral-default": "mistral/api · default",
    "xai-default": "xai/api · default",
    "groq-default": "groq/api · default",
    "openrouter-default": "openrouter/api · default",
    "openrouter-zdr": "openrouter/api · zdr, self-serve default",
    "openrouter-zdr-only": "openrouter/api · zdr only",
    "moonshot-kimi-api": "moonshot/kimi-api · first-party",
    "alibaba-qwen-model-studio": "alibaba/qwen · model studio",
    "alibaba-qwen-model-studio-zdr": "alibaba/qwen · model studio zdr",
    "z-ai-api": "z.ai/api · international",
    "nvidia-api-catalog": "nvidia/api-catalog · trial",
    "cohere-saas-default": "cohere/api · default",
    "cohere-zdr": "cohere/api · zdr",
    "perplexity-api": "perplexity/api · chat completions",
    "minimax-api": "minimax/api · first-party",
    "huggingface-inference-router": "huggingface/inference · router",
    "cloudflare-workers-ai": "cloudflare/workers-ai",
    "replicate-api": "replicate/api · predictions",
    "nodecode-cyber-v1": "nodecode/api · cyber v1",
    "baseten-model-apis": "baseten/model-apis · zdr",
    "baseten-dedicated-sync": "baseten/dedicated · sync",
    "modal-model-apis-zdr": "modal/model-apis · audited zdr",
    "deepinfra-open-models": "deepinfra/api · open models",
    "hyperbolic-inference": "hyperbolic/api · inference",
    "nebius-token-factory-default": "nebius/token-factory · default",
    "nebius-token-factory-zdr": "nebius/token-factory · zdr",
    "vercel-ai-gateway-zdr": "vercel/ai-gateway · zdr",
    "vercel-ai-gateway-audited-zdr": "vercel/ai-gateway · audited zdr",
    "cloudflare-ai-gateway-default": "cloudflare/ai-gateway · default",
    "cloudflare-ai-gateway-logs-off": "cloudflare/ai-gateway · logs off",
    "portkey-saas-enterprise": "portkey/gateway · saas enterprise",
    "portkey-hybrid-vpc": "portkey/gateway · hybrid vpc",
    "cursor-privacy-mode": "cursor/ide · privacy mode",
    "github-copilot-business-enterprise": "github/copilot · business/ent",
    "claude-code-enterprise-zdr": "anthropic/claude-code · ent zdr",
    "elevenlabs-api-default": "elevenlabs/api · default",
    "elevenlabs-zrm-enterprise": "elevenlabs/api · ent zrm",
    "deepgram-llm-think-fast": "deepgram/think · think-fast",
    "assemblyai-api-default": "assemblyai/api · default",
    "cartesia-enterprise-zdr": "cartesia/api · ent zdr",
    "exa-api-zdr": "exa/api · zdr",
    "firecrawl-enterprise-zdr": "firecrawl/api · ent zdr",
    "brave-search-api-default": "brave/search-api · default",
    "brave-search-api-zdr": "brave/search-api · zdr",
}

CHIP = {
    "4.0": "c40",
    "3.0": "c30",
    "2.0": "c20",
    "1.0": "c10",
    "0.5": "c05",
    "0.0": "c00",
}

H1_HOME = "Zero doesn\u2019t always mean 0"


def esc(value) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def fmt_score(score) -> str:
    return f"{float(score):.1f}"


def chip_class(score) -> str:
    return CHIP[fmt_score(score)]


def origin_of(ep: dict) -> dict:
    origin = ep.get("origin") or {}
    iso = origin.get("iso") or ""
    name = origin.get("name") or ""
    if iso not in {"US", "FR", "CN", "CA", "NL", "GB", "DE"}:
        raise SystemExit(f"unverified origin iso for {ep.get('id')}: {iso!r}")
    return {"iso": iso, "name": name}


def verified_of(ep: dict, data: dict) -> str:
    return str(ep.get("verified") or data.get("last_verified") or "")


def sources_date_label(ep: dict, data: dict) -> str:
    if ep.get("verified"):
        return str(ep["verified"])
    lv = data.get("last_verified")
    if lv:
        return f"{lv} (registry)"
    return "Date not recorded"


def flag_img(iso: str, name: str) -> str:
    code = iso.lower()
    return (
        f'<img class="flag" src="https://flagcdn.com/w20/{code}.png" '
        f'srcset="https://flagcdn.com/w40/{code}.png 2x" width="20" height="15" '
        f'alt="{esc(name)}">'
    )


def origin_cell(ep: dict) -> str:
    origin = origin_of(ep)
    return (
        f'<span class="origin-cell">'
        f'{flag_img(origin["iso"], origin["name"])}'
        f'<span class="iso">{esc(origin["iso"])}</span>'
        f"</span>"
    )


def origin_flag_only(ep: dict) -> str:
    origin = origin_of(ep)
    return (
        f'<span class="origin-flag" title="{esc(origin["name"])}">'
        f'{flag_img(origin["iso"], origin["name"])}'
        f'<span class="visually-hidden">{esc(origin["name"])}</span>'
        f"</span>"
    )


def license_label(ep: dict) -> str:
    return str(ep.get("license") or "proprietary")


def hosting_label(ep: dict) -> str:
    return "Self-host" if ep.get("self_host") else "Provider-hosted"


def license_badge(ep: dict) -> str:
    lab = license_label(ep)
    return f'<span class="lic-badge">{esc(lab)}</span>'


def hosting_badge(ep: dict) -> str:
    lab = hosting_label(ep)
    cls = "host-self" if ep.get("self_host") else "host-provider"
    return f'<span class="host-badge {cls}">{esc(lab)}</span>'


def label_of(ep: dict) -> str:
    return LABELS.get(ep["id"], ep["id"])


def notation(ep: dict) -> str:
    flags = list(ep.get("flags") or [])
    score = fmt_score(ep["score"])
    ev = ep["evidence"]
    if flags:
        return f"ZDR {score} ({','.join(flags)}) · {ev}"
    return f"ZDR {score} · {ev}"


def chip(ep: dict) -> str:
    return f'<span class="chip {chip_class(ep["score"])}">{esc(notation(ep))}</span>'


def score_chip_short(ep: dict) -> str:
    return (
        f'<span class="chip {chip_class(ep["score"])}">'
        f'ZDR {esc(fmt_score(ep["score"]))}</span>'
    )


INDEX_TITLE = "ZDR (Zero Data Retention) for AI APIs: Endpoint Rankings | zdr.dev"
INDEX_DESC = (
    "ZDR (zero data retention) for AI APIs: independent 0.0 to 4.0 endpoint rankings "
    "(model x platform x feature) across OpenAI, Anthropic, Google, AWS Bedrock, Azure, "
    "DeepSeek, Mistral, Fireworks, and more, with primary policy quotes."
)
INDEX_HEAD = (
    '  <link rel="canonical" href="https://zdr.dev/">\n'
    f'  <meta property="og:title" content="{INDEX_TITLE}">\n'
    f'  <meta property="og:description" content="{INDEX_DESC}">\n'
    '  <meta property="og:url" content="https://zdr.dev/">\n'
    '  <meta property="og:type" content="website">\n'
    '  <meta property="og:site_name" content="zdr.dev">\n'
    '  <meta name="twitter:card" content="summary">\n'
    f'  <meta name="twitter:title" content="{INDEX_TITLE}">\n'
    f'  <meta name="twitter:description" content="{INDEX_DESC}">\n'
    '  <script type="application/ld+json">'
    '{"@context":"https://schema.org","@graph":['
    '{"@type":"WebSite","name":"zdr.dev","url":"https://zdr.dev/",'
    '"description":"Independent public registry of zero data retention (ZDR) scores for AI endpoints.",'
    '"publisher":{"@id":"https://zdr.dev/#org"}},'
    '{"@type":"Organization","@id":"https://zdr.dev/#org","name":"zdr.dev","url":"https://zdr.dev/"},'
    '{"@type":"DefinedTerm","name":"zero data retention","alternateName":"ZDR",'
    '"description":"The claim that an AI endpoint does not keep the prompt, the completion, '
    'or other residue of a request after the call finishes.",'
    '"url":"https://zdr.dev/why","inDefinedTermSet":"https://zdr.dev/"},'
    '{"@type":"FAQPage","mainEntity":[{'
    '"@type":"Question","name":"What is zero data retention (ZDR)?",'
    '"acceptedAnswer":{"@type":"Answer","text":"Zero data retention (ZDR) is the claim that an AI endpoint '
    'does not keep the prompt, the completion, or other residue of a request after the call finishes."}}]}'
    "]}</script>\n"
)


def flags_cell(flags) -> str:
    if not flags:
        return '<span class="muted">none</span>'
    return esc(",".join(flags))

def nav(prefix: str, current: str, *, home: bool = False) -> str:
    items = [
        (f"{prefix}rankings", "Rankings", current == "rankings"),
        (f"{prefix}registry", "Registry", current == "registry"),
        (f"{prefix}what-is-zdr", "What is ZDR?", current == "what-is-zdr"),
        (f"{prefix}changelog", "Changelog", current == "changelog"),
        (f"{prefix}methodology", "Methodology", current == "methodology"),
        (f"{prefix}consulting", "Consulting", current == "consulting"),
    ]
    links = []
    for href, label, here in items:
        aria = ' aria-current="page"' if here else ""
        links.append(f'<a href="{esc(href)}"{aria}>{esc(label)}</a>')
    return "\n          ".join(links)


def header(prefix: str, current: str, *, home: bool = False) -> str:
    contact = f"{prefix}contact"
    return f"""    <a class="skip-link" href="#main">Skip to content</a>
    <header class="site-nav">
      <div class="nav-inner">
        <a class="wm-lockup" href="/">
          {DIAL}
          <span class="wm-sm">zdr<span class="tld">.dev</span></span>
        </a>
        <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-menu" aria-label="Open menu">
          <span class="nav-toggle-bars" aria-hidden="true"></span>
        </button>
        <div class="nav-panel" id="site-menu">
          <nav class="links" aria-label="Primary">
            {nav(prefix, current, home=home)}
          </nav>
          <div class="nav-cta">
            <a class="nav-expert" href="{contact}">Speak to a ZDR expert</a>
          </div>
        </div>
        <button type="button" class="theme-toggle" aria-label="Switch to dark mode" aria-pressed="false"><span class="theme-ico" aria-hidden="true"></span></button>
      </div>
    </header>"""


def footer(prefix: str, verified: str) -> str:
    return f"""    <footer class="foot">
      <div class="foot-grid">
        <div class="foot-plain">
          <p class="dim">zdr.dev · seed v0.1-draft · last verified {esc(verified)}</p>
          <p class="dim place">San Francisco, CA</p>
          <p class="dim"><a href="{prefix}contact">Contact</a> · <a href="mailto:expert@zdr.dev">expert@zdr.dev</a></p>
        </div>
        <div class="foot-links">
          <p class="foot-h">Research</p>
          <p><a href="{prefix}what-is-zdr">What is ZDR?</a></p>
          <p><a href="{prefix}rankings">Rankings</a></p>
          <p><a href="{prefix}changelog">Changelog</a> · <a href="{prefix}feed.xml">Atom</a></p>
          <p><a href="{prefix}compare/openai-vs-anthropic-zdr">OpenAI vs Anthropic ZDR</a></p>
          <p><a href="{prefix}compare/bedrock-vs-azure-vs-vertex-zdr">Bedrock vs Azure vs Vertex</a></p>
          <p><a href="{prefix}why">Position paper (Why ZDR)</a></p>
          <p><a href="{prefix}scale">Scale</a> · <a href="{prefix}spec/v1">Spec v1</a> · <a href="{prefix}methodology">Methodology</a></p>
          <p><a href="{prefix}crosswalk">ZDR Crosswalk</a> · <a href="{prefix}clause">Contract clause</a></p>
          <p><a href="{prefix}api">API &amp; MCP</a> · <a href="{prefix}check">Coverage check</a></p>
          <p><a href="{prefix}kit">Reviewer kits</a> · <a href="{prefix}state-of-zdr">State of ZDR</a></p>
          <p><a href="{prefix}registry.json">registry.json</a> · <a href="{prefix}llms.txt">llms.txt</a></p>
        </div>
        <div class="foot-links">
          <p class="foot-h">Work with us</p>
          <p><a href="{prefix}consulting">Consulting</a></p>
          <p><a href="{prefix}contact">Speak to a ZDR expert</a></p>
        </div>
      </div>
      <p class="dict-foot"><i>zero data retention</i> (ZDR), n. The claim that an AI endpoint does not keep the prompt, the completion, or other residue of a request after the call finishes.</p>
      <p class="foot-fine">Sponsored by <a href="https://www.securitypalhq.com/?utm_source=zdr.dev" target="_blank" rel="noopener">SecurityPal AI</a>. zdr.dev is a special product of SecurityPal AI, a San Francisco-based Delaware C corporation. We abide by U.S. law, SOC 2 Type 2 standards, and GDPR requirements.</p>
    </footer>"""


def page(
    title: str,
    body: str,
    *,
    prefix: str = "",
    current: str = "",
    essay: bool = False,
    verified: str = "2026-08-24",
    script: str = "",
    description: str | None = None,
    extra_head: str = "",
    home: bool = False,
    canonical_path: str | None = None,
) -> str:
    body_class = ' class="essay"' if essay else ""
    script_html = (
        NAV_H_JS
        + MENU_JS
        + PAGE_JS
        + (f"\n{script}\n" if script else "")
        + f'<script src="{prefix}gloss.js"></script>\n<script src="{prefix}theme.js"></script>\n'
    )
    if description is None:
        description = "Independent scores for AI data-retention claims. Lower is better."
    canon_tag = ""
    if 'rel="canonical"' not in extra_head:
        cpath = canonical_path
        if cpath is None and current in {"registry", "scale", "methodology", "consulting", "contact", "proxy", "subscribe"}:
            cpath = f"/{current}"
        if cpath is not None:
            canon_tag = f'  <link rel="canonical" href="https://zdr.dev{esc(cpath)}">\n'
    extra = (
        '  <script>(function(){try{var t=localStorage.getItem("zdr-theme");'
        'if(t!=="light"&&t!=="dark")t=window.matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";'
        'document.documentElement.setAttribute("data-theme",t);}catch(e){}})();</script>\n'
        + canon_tag
        + extra_head
    )
    if extra and not extra.endswith("\n"):
        extra += "\n"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
{extra}  <link rel="alternate" type="application/atom+xml" title="zdr.dev Policy Changelog" href="{prefix}feed.xml">
  <link rel="icon" href="{prefix}mark.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{FONT_HREF}" rel="stylesheet">
  <link rel="stylesheet" href="{prefix}style.css">
</head>
<body{body_class}>
{header(prefix, current, home=home)}
  <div class="wrap" id="main">
{body}
{footer(prefix, verified)}
  </div>
    <div class="mobile-expert-bar" id="mobile-expert-bar" hidden>
      <a class="btn-primary" href="{prefix}contact">Speak to a ZDR expert</a>
    </div>
{script_html}</body>
</html>
"""


NAV_H_JS = """<script>
(function () {
  var nav = document.querySelector(".site-nav");
  if (!nav) return;
  function set() {
    document.documentElement.style.setProperty("--nav-h", Math.round(nav.getBoundingClientRect().height) + "px");
  }
  set();
  if (window.ResizeObserver) new ResizeObserver(set).observe(nav);
  window.addEventListener("resize", set);
})();
</script>
"""

MENU_JS = """<script>
(function () {
  var btn = document.querySelector(".nav-toggle");
  var panel = document.getElementById("site-menu");
  if (btn && panel) {
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", open ? "false" : "true");
      panel.classList.toggle("is-open", !open);
      btn.setAttribute("aria-label", open ? "Open menu" : "Close menu");
    });
  }
  var bar = document.getElementById("mobile-expert-bar");
  if (!bar) return;
  var hero = document.querySelector(".hero") || document.querySelector(".hero-compact");
  function syncBar() {
    if (window.matchMedia && !window.matchMedia("(max-width: 640px)").matches) {
      bar.hidden = true;
      bar.classList.remove("is-on");
      document.documentElement.classList.remove("has-mobile-expert");
      return;
    }
    var past = true;
    if (hero) {
      var r = hero.getBoundingClientRect();
      past = r.bottom < 8;
    }
    bar.hidden = !past;
    bar.classList.toggle("is-on", past);
    document.documentElement.classList.toggle("has-mobile-expert", past);
  }
  syncBar();
  window.addEventListener("scroll", syncBar, { passive: true });
  window.addEventListener("resize", syncBar);
})();
</script>
"""

PAGE_JS = r"""<script>
(function () {
  document.querySelectorAll("a[href]").forEach(function (a) {
    var h = a.getAttribute("href") || "";
    if (!h || h.charAt(0) === "#" || h.indexOf("mailto:") === 0) return;
    try {
      var u = new URL(a.href, location.href);
      if (u.origin === location.origin) return;
    } catch (err) { return; }
    a.setAttribute("target", "_blank");
    a.setAttribute("rel", "noopener noreferrer");
  });

  var rubric = "The ZDR Scale (zdr.dev)\nLower is better. Grade the endpoint (model x platform x feature), never the company.\n\nzero data retention (ZDR), n. The claim that an AI endpoint does not keep the prompt, the completion, or other residue of a request after the call finishes.\n\nScale\n4.0 Open intake. Trains on content by default, or retention undefined/indefinite.\n3.0 No-training. No training, but retention unbounded or unspecified.\n2.0 Bounded retention. Content retained a defined window (<=90d) for abuse monitoring, possibly human-reviewed, then deleted.\n1.0 Contractual ZDR. Paper ZDR: no content retention by agreement, with typed carve-outs in force.\n0.5 Architectural ZDR. Nothing durably written by provider; stateful features blocked/rejected; still third-party plaintext processing.\n0.0 Sovereign. No external party ever receives plaintext. Earned by architectural verification, never purchased.\n\nException flags\ns  safety-flag retention beyond base window\nf  stateful-feature carve-outs (files, batch, threads, caching, grounding)\nh  human review possible\nr  revocable: provider reserves unilateral downgrade\nx  subprocessor exposure\n\nEvidence grades\nV  cryptographically verified (TEE attestation, transparency logs)\nA  contractual (DPA/agreement-backed)\nB  published documentation\nC  marketing or support-article claims\n\nMethod\nScore published promises. Cite the sentence. Do not invent scores.\n";
  document.querySelectorAll(".copy-rubric").forEach(function (btn) {
    var label = btn.getAttribute("data-label") || "ZDR Assessment Prompt";
    btn.addEventListener("click", function () {
      var done = function () {
        btn.textContent = "Copied";
        setTimeout(function () { btn.textContent = label; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(rubric).then(done).catch(function () {
          window.prompt("ZDR Assessment Prompt", rubric);
        });
      } else {
        window.prompt("ZDR Assessment Prompt", rubric);
      }
    });
  });
})();
</script>
"""

SORT_SEARCH_JS = r"""<script>
(function () {
  var table = document.querySelector(".regtable");
  var mobileList = document.querySelector(".reglist");
  if (!table) return;
  var tbody = table.tBodies[0];
  var headers = table.querySelectorAll("th[data-sort]");
  var key = "score";
  var dir = "asc";
  var custody = "provider";
  var searchInput = document.getElementById("registry-search");
  var clearBtn = document.getElementById("registry-clear");
  var countEl = document.getElementById("registry-count");
  var emptyEl = document.getElementById("registry-empty");
  var total = tbody ? tbody.rows.length : 0;

  function sinkOn() { return custody === "provider"; }
  function val(row, k) { return row.getAttribute("data-" + k) || ""; }
  function query() {
    return (searchInput && searchInput.value ? searchInput.value : "").trim().toLowerCase();
  }
  function rowMatches(row, q) {
    if (!q) return true;
    var hay = (row.getAttribute("data-search") || "").toLowerCase();
    return hay.indexOf(q) !== -1;
  }
  function cmp(a, b) {
    if (sinkOn()) {
      var sa = val(a, "sink-cn") === "1" ? 1 : 0;
      var sb = val(b, "sink-cn") === "1" ? 1 : 0;
      if (sa !== sb) return sa - sb;
    }
    var va = val(a, key);
    var vb = val(b, key);
    var n = key === "score" ? (parseFloat(va) - parseFloat(vb)) : va.localeCompare(vb);
    if (n === 0) n = val(a, "endpoint").localeCompare(val(b, "endpoint"));
    return dir === "asc" ? n : -n;
  }
  function syncMobileOrder(rows) {
    if (!mobileList) return;
    rows.forEach(function (row) {
      var id = row.getAttribute("data-id");
      var item = mobileList.querySelector('[data-id="' + id + '"]');
      if (item) mobileList.appendChild(item);
    });
  }
  function render() {
    var q = query();
    var rows = Array.prototype.slice.call(tbody.rows);
    rows.sort(cmp);
    var visible = 0;
    rows.forEach(function (row) {
      tbody.appendChild(row);
      var show = rowMatches(row, q);
      row.hidden = !show;
      if (show) visible += 1;
      if (mobileList) {
        var item = mobileList.querySelector('[data-id="' + row.getAttribute("data-id") + '"]');
        if (item) item.hidden = !show;
      }
    });
    syncMobileOrder(rows);
    headers.forEach(function (th) {
      var k = th.getAttribute("data-sort");
      var mark = th.querySelector(".sortmark");
      var active = k === key;
      th.setAttribute("aria-sort", active ? (dir === "asc" ? "ascending" : "descending") : "none");
      if (mark) mark.textContent = active ? (dir === "asc" ? "▲" : "▼") : "";
    });
    if (countEl) {
      countEl.textContent = visible === total ? (total + " services") : (visible + " of " + total + " services");
    }
    if (emptyEl) emptyEl.hidden = visible !== 0;
    if (clearBtn) clearBtn.hidden = !q;
    try {
      var url = new URL(location.href);
      if (q) url.searchParams.set("q", searchInput.value.trim());
      else url.searchParams.delete("q");
      history.replaceState(null, "", url.pathname + url.search + url.hash);
    } catch (e) {}
  }
  headers.forEach(function (th) {
    th.addEventListener("click", function () {
      var k = th.getAttribute("data-sort");
      if (key === k) dir = dir === "asc" ? "desc" : "asc";
      else { key = k; dir = "asc"; }
      render();
    });
  });
  document.querySelectorAll('input[name="custody"]').forEach(function (el) {
    el.addEventListener("change", function () {
      if (el.checked) { custody = el.value; render(); }
    });
  });
  if (searchInput) {
    try {
      var params = new URLSearchParams(location.search);
      if (params.get("q")) searchInput.value = params.get("q");
    } catch (e) {}
    searchInput.addEventListener("input", render);
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      if (searchInput) { searchInput.value = ""; searchInput.focus(); }
      render();
    });
  }
  render();
})();
</script>
"""

CONTACT_JS = r"""<script>
(function () {
  var form = document.getElementById("contact-form");
  if (!form) return;
  var status = document.getElementById("contact-status");
  var params = new URLSearchParams(location.search);
  var provider = params.get("provider");
  var intent = params.get("intent");
  var help = form.querySelector('[name="help"]');
  var providerField = form.querySelector('[name="provider"]');
  if (provider && providerField && !providerField.value) providerField.value = provider;
  if (intent && help) {
    var map = {
      review: "Review or negotiate terms.",
      negotiate: "Review or negotiate terms.",
      deployment: "Check an existing deployment.",
      evaluate: "Evaluate a provider.",
      customer: "Answer a customer question.",
      policy: "Understand a policy change."
    };
    var choice = map[intent];
    if (choice) {
      Array.prototype.forEach.call(help.options, function (opt) {
        if (opt.value === choice) help.value = choice;
      });
    }
  }
  function say(msg) {
    if (!status) return;
    status.hidden = false;
    status.textContent = msg;
  }
  var endpointField = form.querySelector('[name="endpoint"]');
  var endpoint = params.get("endpoint");
  if (endpoint && endpointField) endpointField.value = endpoint;
  function mailtoFallback(f) {
    var subject = "ZDR conversation request" + (f.provider ? " · " + f.provider : "");
    var body = [
      "Email: " + f.email,
      "Help need: " + f.help,
      "Provider or service: " + (f.provider || "(not specified)"),
      "Endpoint: " + (f.endpoint || "(not specified)"),
      "Decision date: " + (f.decision || "(not specified)"),
      "",
      "Anything else:",
      f.notes || "(none)"
    ].join("\n");
    window.location.href = "mailto:expert@zdr.dev?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(body);
  }
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var f = {
      email: (form.email.value || "").trim(),
      help: (form.help.value || "").trim(),
      provider: (form.provider.value || "").trim(),
      endpoint: endpointField ? endpointField.value : "",
      notes: (form.notes.value || "").trim(),
      decision: (form.decision.value || "").trim(),
      company_site: (form.company_site && form.company_site.value) || "",
      page: document.referrer || ""
    };
    if (!f.email) { say("Email is required."); form.email.focus(); return; }
    if (!f.help) { say("Please select what you need help with."); form.help.focus(); return; }
    var btn = form.querySelector('button[type="submit"]');
    if (btn) btn.disabled = true;
    say("Sending...");
    fetch("/api/lead", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(f)
    }).then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .then(function () {
        form.reset();
        say("Thanks. Your request reached the zdr.dev team. We reply from expert@zdr.dev, usually within one business day.");
      })
      .catch(function () {
        if (btn) btn.disabled = false;
        say("We could not send that from here, so we are opening your email client instead. You can also write expert@zdr.dev directly.");
        mailtoFallback(f);
      });
  });
})();
</script>
"""

def th_sort(key: str, label: str, *, active: bool = False, direction: str = "") -> str:
    mark = ""
    aria = "none"
    if active:
        mark = "▲" if direction == "asc" else "▼"
        aria = "ascending" if direction == "asc" else "descending"
    return (
        f'<th data-sort="{esc(key)}" aria-sort="{aria}">'
        f'{esc(label)} <span class="sortmark">{mark}</span></th>'
    )


def example_finding_html(*, compact: bool = False) -> str:
    note = "Illustrative example. This is not a finding about a named provider or customer."
    return f"""      <aside class="example-finding" id="example-review">
        <h3>Example review finding</h3>
        <p class="example-label">{esc(note)}</p>
        <dl class="finding-dl">
          <dt>Observation</dt>
          <dd>An application uses a file-storage feature, while the ZDR clause supplied for review refers only to inference requests.</dd>
          <dt>Unresolved question</dt>
          <dd>Whether uploaded files and derived content are covered by the same retention commitment.</dd>
          <dt>Evidence to request</dt>
          <dd>The applicable feature terms, written confirmation of scope, and the deployment&rsquo;s storage and deletion settings.</dd>
          <dt>Request to the provider</dt>
          <dd>Confirm which stored content is covered, when deletion occurs, and which exceptions apply.</dd>
          <dt>Technical follow-up</dt>
          <dd>Check file deletion, application copies, and logging behavior against the confirmed scope.</dd>
        </dl>
      </aside>"""


def registry_rows(data: dict, endpoints: list[dict]) -> tuple[str, str]:
    table_rows = []
    list_items = []
    for ep in endpoints:
        href = f'/e/{esc(ep["id"])}'
        origin = origin_of(ep)
        sink = "1" if origin["iso"] == "CN" else "0"
        verified = esc(sources_date_label(ep, data))
        summary = gen_ux.retention_summary(ep)
        ev = ep["evidence"]
        ev_plain = gen_ux.evidence_plain(ev)
        search = " ".join([
            ep.get("provider") or "",
            ep.get("scope") or "",
            ep.get("id") or "",
            label_of(ep),
            summary,
        ])
        flags = ",".join(ep.get("flags") or [])
        flag_html = f'<span class="flag-note">{esc(flags)}</span>' if flags else ""
        logo = gen_ux.provider_logo_img(esc, ep.get("provider") or "", size=20)
        table_rows.append(
            f"""          <tr data-id="{esc(ep['id'])}" data-score="{esc(fmt_score(ep['score']))}" data-origin="{esc(origin['iso'])}" data-endpoint="{esc(label_of(ep))}" data-verified="{verified}" data-sink-cn="{sink}" data-search="{esc(search)}">
            <td class="col-service">
              <a class="service-link" href="{href}"><span class="svc-provider">{logo}<span class="svc-name">{esc(ep['provider'])}</span></span><span class="svc-scope">{esc(ep['scope'])}</span></a>
              <span class="svc-id mono">{esc(label_of(ep))}</span>
            </td>
            <td class="col-retention">{esc(summary)}</td>
            <td class="col-score"><a class="chip-link" href="/scale" title="ZDR scale definitions">{score_chip_short(ep)}</a>{flag_html}</td>
            <td class="col-evidence"><span class="ev-plain">{esc(ev_plain)}</span><span class="ev-grade mono">{esc(ev)}</span></td>
            <td class="col-sources mono">{verified}</td>
          </tr>"""
        )
        list_items.append(
            f"""        <li class="regitem" data-id="{esc(ep['id'])}" data-search="{esc(search)}" data-score="{esc(fmt_score(ep['score']))}" data-sink-cn="{sink}" data-endpoint="{esc(label_of(ep))}">
          <a class="service-link" href="{href}"><span class="svc-provider">{logo}<span class="svc-name">{esc(ep['provider'])}</span></span><span class="svc-scope">{esc(ep['scope'])}</span></a>
          <p class="col-retention">{esc(summary)}</p>
          <dl class="regmeta">
            <div><dt>ZDR score</dt><dd><a class="chip-link" href="/scale">{score_chip_short(ep)}</a></dd></div>
            <div><dt>Evidence</dt><dd>{esc(ev_plain)} <span class="mono">({esc(ev)})</span></dd></div>
            <div><dt>Sources reviewed</dt><dd class="mono">{verified}</dd></div>
          </dl>
        </li>"""
        )
    return "\n".join(table_rows), "\n".join(list_items)


def index_page(data: dict, endpoints: list[dict]) -> str:
    verified = data["last_verified"]
    n = len(endpoints)
    body = f"""    <section class="hero hero-compact" aria-labelledby="home-h1">
      <div class="hero-row">
        <div class="hero-copy">
          <p class="hero-context">AI data retention research and consulting</p>
          <h1 class="site-h1 hero-line" id="home-h1">{esc(H1_HOME)}</h1>
          <p class="hero-body">An AI provider&rsquo;s zero data retention promise can depend on the model, feature, configuration, and agreement. Compare residual retention on the ZDR Rankings board, then work with us to review coverage and prepare for negotiations. For <a href="/why">why ZDR matters</a> beyond the marketing claim, read the position paper.</p>
          <p class="hero-dict"><i>zero data retention</i> (ZDR), <span class="pos">n.</span> The claim that an AI endpoint does not keep the prompt, the completion, or other residue of a request after the call finishes. <a href="/what-is-zdr">What is ZDR?</a> · <a href="/why">Position paper</a> · <a href="/changelog">Daily changelog</a>.</p>
          <div class="hero-actions">
            <a class="btn-primary" href="/contact">Speak to a ZDR expert</a>
            <a class="text-link" href="#rankings">See ZDR Rankings</a>
          </div>
        </div>
        <aside class="hero-plate" aria-hidden="true">
          <span class="crop tl"></span><span class="crop tr"></span>
          <span class="crop bl"></span><span class="crop br"></span>
          <div class="hero-plate-art" id="hero-plate-art">
            <div class="readout"><span id="hero-plate-count">0000</span><br>ones</div>
            <div class="letter" id="hp-z"><pre></pre></div>
            <div class="letter" id="hp-d"><pre></pre></div>
            <div class="letter" id="hp-r"><pre></pre></div>
          </div>
          <p class="hero-plate-note">ZDR · assay</p>
        </aside>
      </div>
    </section>

{gen_ux.coverage_section(esc, data, chip_class=chip_class, fmt_score=fmt_score)}

{rankings_board_section(data, heading_id="home-rankings-h2", show_heading=True, include_share=True)}

    <section class="consulting-home" id="consulting" aria-labelledby="consulting-h2">
      <h2 id="consulting-h2">Review the terms for your deployment</h2>
      <p class="section-intro">We help engineering, security, procurement, and legal teams check ZDR coverage and prepare negotiation requests for their model providers. A scoped review connects the relevant terms to the services you use and the promises you make to customers.</p>
      <div class="hero-actions">
        <a class="btn-primary" href="/contact?intent=review">Speak to a ZDR expert</a>
        <a class="text-link" href="/registry">Browse the full registry</a>
      </div>
    </section>

    <section class="about-registry" aria-labelledby="about-h2">
      <h2 id="about-h2">About these rankings</h2>
      <p>zdr.dev is an independent public register of zero data retention claims for AI endpoints. The rankings board orders endpoints by residual retention on the ZDR Scale (lower is better). Each dossier cites the published sentences we reviewed. We do not invent scores or Elo ratings.</p>
      <p><a class="text-link" href="/rankings">Open the shareable rankings page</a> · <a class="text-link" href="/methodology">Read our methodology</a></p>
    </section>"""
    plate_script = '<script src="hero-plate.js"></script>\n'
    home_head = (
        INDEX_HEAD
        + '  <link rel="alternate" href="https://zdr.dev/rankings" title="ZDR Rankings">\n'
        + gen_seo.ld_script([gen_seo.org_node(), gen_seo.dataset_ld(data)])
    )
    return page(
        INDEX_TITLE,
        body,
        current="rankings",
        verified=verified,
        script=SHARE_JS + "\n" + ROW_CLICK_JS + "\n" + plate_script,
        description=INDEX_DESC,
        extra_head=home_head,
        home=True,
    )


def registry_page(data: dict, endpoints: list[dict]) -> str:
    rows, items = registry_rows(data, endpoints)
    n = len(endpoints)
    verified = data["last_verified"]
    title = "Provider Registry: Zero Data Retention (ZDR) Endpoint Reviews | zdr.dev"
    desc = (
        "Searchable zero data retention (ZDR) registry for AI endpoints. "
        "Compare published terms, exceptions, evidence grades, and source-review dates."
    )
    head = (
        '  <link rel="canonical" href="https://zdr.dev/registry">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        '  <meta property="og:url" content="https://zdr.dev/registry">\n'
        '  <meta property="og:type" content="website">\n'
        '  <meta property="og:site_name" content="zdr.dev">\n'
        '  <meta name="twitter:card" content="summary">\n'
        f'  <meta name="twitter:title" content="{esc(title)}">\n'
        f'  <meta name="twitter:description" content="{esc(desc)}">\n'
        + gen_seo.ld_script([
            gen_seo.org_node(),
            gen_seo.dataset_ld(data),
            {
                "@type": "CollectionPage",
                "@id": "https://zdr.dev/registry#webpage",
                "name": "Provider Registry",
                "url": "https://zdr.dev/registry",
                "description": desc,
                "dateModified": verified,
                "isPartOf": {"@type": "WebSite", "name": "zdr.dev", "url": "https://zdr.dev/"},
            },
        ])
    )
    body = f"""    <header class="rankings-head">
      <p class="hero-context">Searchable endpoint register</p>
      <h1 class="site-h1" id="registry-h1">Provider registry</h1>
      <p class="site-sub">Find the service you use. Check what its published terms cover, the exceptions, and the evidence behind our assessment. For the viral scoreboard view, see <a href="/rankings">ZDR Rankings</a>.</p>
      <p class="rankings-meta mono">Last verified {esc(verified)} · {n} services</p>
    </header>

    <section class="registry" id="registry" aria-labelledby="registry-h2">
      <h2 id="registry-h2" class="visually-hidden">Registry table</h2>
      <div class="registry-toolbar">
        <div class="search-field">
          <label for="registry-search">Search providers and services</label>
          <div class="search-controls">
            <input id="registry-search" type="search" name="q" placeholder="Provider, service, or endpoint" autocomplete="off" enterkeyhint="search">
            <button type="button" id="registry-clear" class="btn-clear" hidden>Clear</button>
          </div>
        </div>
        <div class="custody" role="group" aria-labelledby="custody-label">
          <div class="custody-label" id="custody-label">Data custodian</div>
          <div class="custody-opts" role="radiogroup" aria-label="Data custodian">
            <label class="custody-opt"><input type="radio" name="custody" value="provider" checked> provider</label>
            <label class="custody-opt"><input type="radio" name="custody" value="customer"> customer</label>
          </div>
          <p class="caption">Who holds the plaintext. Under provider custody, PRC-origin models sort last.</p>
        </div>
        <p class="registry-count" id="registry-count" aria-live="polite">{n} services</p>
      </div>
      <p class="registry-help">Need help applying a provider&rsquo;s terms to your deployment? <a href="/contact">Speak to a ZDR expert</a>.</p>
      <div class="regtablewrap" data-view="desktop">
        <table class="regtable">
          <thead>
            <tr>
              {th_sort("endpoint", "Provider and service")}
              <th>Retention conditions</th>
              {th_sort("score", "ZDR score", active=True, direction="asc")}
              <th>Evidence</th>
              {th_sort("verified", "Sources reviewed")}
            </tr>
          </thead>
          <tbody>
{rows}
          </tbody>
        </table>
      </div>
      <ul class="reglist" data-view="mobile" aria-label="Provider registry">
{items}
      </ul>
      <div class="registry-empty" id="registry-empty" hidden>
        <p>No matching services. Try another provider name or clear the filters.</p>
        <p>Can&rsquo;t find the service you&rsquo;re evaluating? <a href="/contact">Ask a ZDR expert</a>.</p>
      </div>
    </section>"""
    return page(
        title,
        body,
        current="registry",
        verified=verified,
        script=SORT_SEARCH_JS + "\n" + ROW_CLICK_JS,
        description=desc,
        extra_head=head,
    )



def host_of(url: str) -> str:
    try:
        h = urlparse(url).netloc
    except Exception:
        return url
    return h[4:] if h.startswith("www.") else h or url


def artifacts_block(data: dict, ep: dict) -> str:
    vendor = (data.get("vendors") or {}).get(ep.get("provider") or "") or {}
    arts = vendor.get("artifacts") or ep.get("artifacts") or []
    if not arts:
        return ""
    items = []
    for a in arts:
        url = a.get("url") or ""
        label = a.get("label") or a.get("kind") or "page"
        items.append(
            f'          <li><span class="kind">{esc(label)}</span> '
            f'<a href="{esc(url)}" rel="noopener noreferrer">{esc(host_of(url))}</a></li>'
        )
    return (
        '      <h2>Trust and security</h2>\n'
        '      <ul class="artifacts">\n'
        + "\n".join(items)
        + "\n      </ul>"
    )


def dossier(data: dict, ep: dict) -> str:
    score_name = next(
        (s["name"] for s in data["scores"] if float(s["score"]) == float(ep["score"])),
        "",
    )
    score_def = next(
        (s["definition"] for s in data["scores"] if float(s["score"]) == float(ep["score"])),
        "",
    )
    zdr_path = ep.get("zdr_path")
    path_text = str(zdr_path).strip() if zdr_path else ""
    if path_text and path_text.lower() not in {"none", "none recorded", "none recorded."}:
        zdr_path_block = (
            '      <h2>Approval and setup path</h2>\n'
            f'      <p>{esc(path_text)}</p>'
        )
    else:
        zdr_path_block = (
            '      <h2>Approval and setup path</h2>\n'
            '      <p class="muted">Approval and setup path not yet reviewed.</p>'
        )
    carve = ep.get("carve_outs")
    carve_html = esc(carve) if carve else '<span class="muted">No carve-outs recorded on this assessment.</span>'
    sources = "\n".join(
        f'          <li><a href="{esc(url)}" rel="noopener noreferrer">{esc(url)}</a></li>'
        for url in ep.get("sources") or []
    ) or '          <li class="muted">No sources linked on this record.</li>'
    flag_rows = []
    for f in ep.get("flags") or []:
        flag_rows.append(
            f"          <dt>{esc(f)}</dt>\n          <dd>{esc(data['exception_flags'][f])}</dd>"
        )
    if flag_rows:
        flags_block = (
            '      <dl class="defs flags">\n'
            + "\n".join(flag_rows)
            + "\n      </dl>"
        )
    else:
        flags_block = '      <p class="muted">No exception flags on this record.</p>'
    artifacts = artifacts_block(data, ep)
    ev = ep["evidence"]
    ev_def = data["evidence_grades"][ev]
    ev_plain = gen_ux.evidence_plain(ev)
    sources_label = esc(sources_date_label(ep, data))
    summary = gen_ux.retention_summary(ep)
    seo_meta = gen_seo.endpoint_seo(
        ep,
        data,
        notation_fn=notation,
        fmt_score_fn=fmt_score,
        summary_fn=gen_ux.retention_summary,
    )
    h1 = seo_meta["h1"]
    provider = ep.get("provider") or ""
    pslug = gen_seo.provider_slug(provider)
    contact_href = f"/contact?provider={quote(provider)}&endpoint={quote(ep.get('id') or '')}&intent=review"
    alert_html = gen_seo.alert_box_html(
        esc,
        endpoint_key=ep["id"],
        subject_label=seo_meta["short_name"],
        lead_href=contact_href,
        lead_label=f"Request a {provider} vendor assessment",
    )
    where_zdr_html = gen_seo.where_to_run_zdr_html(esc, chip, label_of, data, ep)
    claim_html = gen_seo.claim_dossier_html(esc, ep)
    badge_html = gen_plan.badge_embed_html(esc, ep)
    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/rankings">Rankings</a>
        <span aria-hidden="true">/</span>
        <a href="/registry">Registry</a>
        <span aria-hidden="true">/</span>
        <a href="/p/{esc(pslug)}">{esc(provider)}</a>
      </nav>
      <header class="dossier-head">
        <div class="dossier-title-row">
          {gen_ux.provider_logo_img(esc, provider, prefix="../", size=28, cls="dossier-logo")}
          <h1>{esc(h1)}</h1>
        </div>
        <p class="score-line">{chip(ep)}</p>
      </header>

      <section class="dossier-answer" aria-labelledby="short-answer">
        <h2 id="short-answer">Short answer</h2>
        <p>{esc(summary)}</p>
      </section>

{alert_html}
{where_zdr_html}

      <section class="dossier-scope" aria-labelledby="scope-h">
        <h2 id="scope-h">Scope and evidence</h2>
        <table class="facts">
          <tr><th scope="row">Provider</th><td>{esc(ep["provider"])}</td></tr>
          <tr><th scope="row">Service</th><td>{esc(ep["scope"])}</td></tr>
          <tr><th scope="row">Lane</th><td>{esc(gen_ux.lane_label(ep.get("lane") or ""))}</td></tr>
          <tr><th scope="row">Origin</th><td class="origin">{origin_cell(ep)} <span class="fact-note">{esc(origin_of(ep)["name"])}</span></td></tr>
          <tr><th scope="row">License</th><td>{esc(license_label(ep))}</td></tr>
          <tr><th scope="row">Hosting</th><td>{esc(hosting_label(ep))}</td></tr>
          <tr>
            <th scope="row">Score</th>
            <td>{chip(ep)} <span class="fact-note">{esc(score_name)}. {esc(score_def)}</span></td>
          </tr>
          <tr><th scope="row">Evidence</th><td>{esc(ev_plain)} ({esc(ev)}: {esc(ev_def)})</td></tr>
          <tr><th scope="row">Source-review date</th><td class="mono">{sources_label}</td></tr>
        </table>
      </section>

{gen_ux.lane_strip(esc, chip, label_of, data, ep)}

      <section class="dossier-breakdown" aria-labelledby="breakdown-h">
        <h2 id="breakdown-h">Structured breakdown</h2>
        <dl class="finding-dl">
          <dt>Default posture</dt>
          <dd>{esc(ep.get("default_posture") or "Not yet summarized from published terms.")}</dd>
          <dt>Exceptions and carve-outs</dt>
          <dd>{carve_html}</dd>
        </dl>
{zdr_path_block}
        <h3>Flags on this record</h3>
{flags_block}
      </section>

      <section class="dossier-questions" aria-labelledby="questions-h">
        <h2 id="questions-h">Practical questions for your agreement</h2>
        <ul class="question-list">
          <li>Does your signed agreement cover this exact service, model set, and feature path?</li>
          <li>Which retention, logging, and human-review exceptions still apply after any ZDR election?</li>
          <li>What configuration evidence (flags, project settings, store defaults) confirms the posture you expect?</li>
          <li>Do your customer commitments match what the reviewed evidence supports?</li>
        </ul>
      </section>

      <section class="dossier-consult" aria-labelledby="consult-h">
        <h2 id="consult-h">Does your agreement cover this deployment?</h2>
        <p>We can review the relevant terms, feature choices, and customer commitments, then help your team identify what to clarify or negotiate.</p>
        <p><a class="btn-primary" href="{esc(contact_href)}">Speak to a ZDR expert about {esc(provider)}</a></p>
      </section>

{badge_html}

{claim_html}

      <h2>Sources</h2>
      <ol class="sources">
{sources}
      </ol>
{artifacts}
{gen_ux.ledger_block(esc, chip_class, fmt_score, ep)}
      <p class="notation-line">See all <a href="/p/{esc(pslug)}">{esc(provider)} ZDR endpoints</a> · <a href="/what-is-zdr">What is ZDR?</a> · <a href="/changelog">Daily changelog</a> · <a href="/scale">Scale</a> · <a href="/methodology">Methodology</a>. Notation is always <code>ZDR 1.0 (s,f,r) · A</code>.</p>
    </article>"""
    title = seo_meta["title"]
    desc = seo_meta["description"]
    canon = f"https://zdr.dev/e/{ep['id']}"
    ld_obj = {
        "@context": "https://schema.org",
        "@graph": [
            gen_seo.org_node(),
            {
                "@type": "WebPage",
                "@id": canon + "#webpage",
                "url": canon,
                "name": title,
                "description": desc,
                "dateModified": seo_meta["verified"],
                "publisher": {"@id": "https://zdr.dev/#organization"},
                "isPartOf": {
                    "@type": "WebSite",
                    "name": "zdr.dev",
                    "url": "https://zdr.dev/",
                },
                "about": {
                    "@type": "DefinedTerm",
                    "name": "zero data retention",
                    "alternateName": "ZDR",
                    "url": "https://zdr.dev/what-is-zdr",
                },
            },
            gen_seo.breadcrumb_ld([
                ("zdr.dev", "https://zdr.dev/"),
                ("Registry", "https://zdr.dev/registry"),
                (provider, f"https://zdr.dev/p/{pslug}"),
                (seo_meta["short_name"], canon),
            ]),
            gen_seo.faq_ld(seo_meta["faqs"]),
        ],
    }
    ld = (
        '<script type="application/ld+json">'
        + json.dumps(ld_obj, ensure_ascii=False)
        + "</script>\n"
    )
    head = (
        f'  <link rel="canonical" href="{canon}">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        f'  <meta property="og:url" content="{canon}">\n'
        '  <meta property="og:type" content="article">\n'
        '  <meta property="og:site_name" content="zdr.dev">\n'
        '  <meta name="twitter:card" content="summary">\n'
        f'  <meta name="twitter:title" content="{esc(title)}">\n'
        f'  <meta name="twitter:description" content="{esc(desc)}">\n'
        + ld
    )
    return page(
        title,
        body,
        prefix="../",
        verified=data["last_verified"],
        script=gen_seo.SUBSCRIBE_JS + "\n" + gen_seo.LEAD_INLINE_JS,
        description=desc,
        extra_head=head,
    )



def consulting_page(data: dict) -> str:
    body = f"""    <article class="prose consulting-page">
      <h1 class="site-h1">Consulting</h1>
      <p class="site-sub">Scoped reviews of ZDR coverage for the providers and deployments you actually use.</p>
      <p>We help engineering, security, procurement, and legal teams check zero data retention coverage and prepare negotiation requests. The public registry summarizes published terms. A review applies those terms to your agreements, configuration, and customer commitments.</p>

      <h2>What a review includes</h2>
      <div class="work-table-wrap">
        <table class="work-table">
          <thead>
            <tr><th scope="col">Work</th><th scope="col">Output</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row">Establish coverage</th><td>A map of the relevant providers, services, models, features, and agreements</td></tr>
            <tr><th scope="row">Identify exceptions</th><td>A record of retention and access exceptions, unresolved questions, and supporting evidence</td></tr>
            <tr><th scope="row">Prepare negotiation requests</th><td>Prioritized commitments and clarifications to raise with the provider alongside your team and counsel</td></tr>
            <tr><th scope="row">Review configuration</th><td>Findings about settings and data paths that need confirmation or change</td></tr>
            <tr><th scope="row">Check customer commitments</th><td>A comparison of what you promise customers with what the reviewed evidence supports</td></tr>
          </tbody>
        </table>
      </div>
      <p>We agree on the providers, documents, and configuration evidence included in the review before work begins.</p>

      <h2>How the work usually runs</h2>
      <ol>
        <li>Confirm the services, features, and documents in scope.</li>
        <li>Compare published terms and agreement language against the deployment path.</li>
        <li>Record exceptions, unresolved questions, and evidence still needed.</li>
        <li>Draft prioritized clarification and negotiation requests for your team and counsel.</li>
      </ol>

{example_finding_html()}

      <div class="hero-actions" style="margin-top:2rem">
        <a class="btn-primary" href="/contact?intent=review">Speak to a ZDR expert</a>
        <a class="text-link" href="/registry">Browse the provider registry</a>
      </div>
    </article>"""
    return page(
        "ZDR Consulting: Coverage Reviews & Negotiation Prep | zdr.dev",
        body,
        current="consulting",
        verified=data["last_verified"],
        description=(
            "Scoped ZDR consulting: map coverage, identify exceptions, prepare negotiation "
            "requests, and review configuration against customer commitments."
        ),
    )


def contact_page(data: dict) -> str:
    options = [
        "Review or negotiate terms.",
        "Check an existing deployment.",
        "Evaluate a provider.",
        "Answer a customer question.",
        "Understand a policy change.",
        "Not sure yet.",
    ]
    opts = "\n".join(
        f'            <option value="{esc(o)}">{esc(o)}</option>' for o in options
    )
    body = f"""    <article class="contact-page">
      <h1 class="site-h1">Speak to a ZDR expert</h1>
      <p class="site-sub">Tell us which provider you&rsquo;re using and what you need to resolve. We can help scope a review of your terms, configuration, or customer commitments.</p>

      <form id="contact-form" class="contact-form" action="/api/lead" method="post">
        <div class="field">
          <label for="contact-email">Email <span class="req">(required)</span></label>
          <input id="contact-email" name="email" type="email" required autocomplete="email">
        </div>
        <div class="field">
          <label for="contact-help">What do you need help with? <span class="req">(required)</span></label>
          <select id="contact-help" name="help" required>
            <option value="">Select one</option>
{opts}
          </select>
        </div>
        <div class="field">
          <label for="contact-provider">Provider or service <span class="opt">(optional)</span></label>
          <input id="contact-provider" name="provider" type="text" autocomplete="organization">
        </div>
        <div class="field">
          <label for="contact-notes">Anything else we should know? <span class="opt">(optional)</span></label>
          <textarea id="contact-notes" name="notes" rows="4"></textarea>
          <p class="field-help">A short description is enough. Please leave out contracts, credentials, and customer data.</p>
        </div>
        <input type="hidden" name="endpoint" value="">
        <input type="text" name="company_site" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
        <div class="field">
          <label for="contact-decision">Decision date <span class="opt">(optional)</span></label>
          <input id="contact-decision" name="decision" type="text" placeholder="e.g. 2026-09-30" autocomplete="off">
        </div>
        <div class="hero-actions">
          <button type="submit" class="btn-primary">Request a conversation</button>
        </div>
        <p id="contact-status" class="contact-status" role="status" hidden></p>
      </form>

      <div class="contact-fallback">
        <h2>Email path</h2>
        <p>Requests go to the zdr.dev team and we reply from expert@zdr.dev, usually within one business day. You can also write <a href="mailto:expert@zdr.dev">expert@zdr.dev</a> directly. Advisory work is separate from scoring: a review never changes a published score.</p>
      </div>
    </article>"""
    return page(
        "Speak to a ZDR expert | zdr.dev",
        body,
        current="contact",
        verified=data["last_verified"],
        script=CONTACT_JS,
        description=(
            "Contact a ZDR expert about provider terms, deployment coverage, "
            "configuration, or negotiation questions."
        ),
    )


def scale_page(data: dict) -> str:
    used = {fmt_score(e["score"]) for e in data["endpoints"]}
    score_rows = []
    for s in data["scores"]:
        n = fmt_score(s["score"])
        extra = (
            " No seed endpoint holds this score. That absence is the point of the badge."
            if n not in used
            else ""
        )
        nchip = '<span class="chip ' + chip_class(s["score"]) + '">ZDR ' + esc(n) + "</span>"
        score_rows.append(
            f'        <dt>{nchip}</dt>\n'
            f'        <dd><strong>{esc(s["name"])}.</strong> {esc(s["definition"]).rstrip(".")}.{esc(extra)}</dd>'
        )
    flag_rows = []
    for k, v in data["exception_flags"].items():
        flag_rows.append(f"        <dt>{esc(k)}</dt>\n        <dd>{esc(v)}</dd>")
    grade_rows = []
    for k, v in data["evidence_grades"].items():
        grade_rows.append(f"        <dt>{esc(k)}</dt>\n        <dd>{esc(v)}</dd>")
    body = f"""    <h1 class="site-h1">Scale</h1>
    <p class="site-sub">Distance from zero. Lower values mean lower published retention or custody exposure under this methodology. Write <span class="ink">ZDR 1.0 (s,f,r) · A</span> as score, flags, evidence.</p>
    <div class="cta-row" style="margin:0 0 22px">
      <button type="button" class="cta copy-rubric" data-label="ZDR Assessment Prompt">ZDR Assessment Prompt</button>
    </div>
    <div class="prose">
      <h2>The ZDR Scale</h2>
      <dl class="defs">
{chr(10).join(score_rows)}
      </dl>
      <h2>Exception flags</h2>
      <dl class="defs flags">
{chr(10).join(flag_rows)}
      </dl>
      <h2>Evidence grades</h2>
      <dl class="defs grades">
{chr(10).join(grade_rows)}
      </dl>
      <h2>Universal floor</h2>
      <p>Legal hold, CSAM, lawful process, and operational metadata apply at every score above 0.0. Quoted floor: {esc(data["universal_floor"])}.</p>
      <h2>Procurement language</h2>
      <blockquote>
        <p>No AI subprocessor worse than ZDR 1.0, evidence grade B or above.</p>
      </blockquote>
      <p>No seed endpoint is 0.0. Sovereign is earned by architectural verification that no external party receives plaintext. It is not a pricing tier and it is not for sale.</p>
      <p><a href="/contact">Speak to a ZDR expert</a> if you need help applying the scale to a deployment.</p>
    </div>"""
    return page("zdr.dev: scale", body, current="scale", verified=data["last_verified"])


def methodology_page(data: dict) -> str:
    body = """    <h1 class="site-h1">Methodology</h1>
    <p class="site-sub">An opinion on published documentation. We do not run a penetration test, and we cannot prove absence from outside.</p>
    <div class="prose">
      <p>Public assessments cite their sources and state what was reviewed. Published documentation, an applicable agreement, and deployment evidence answer different questions. We make those distinctions explicit.</p>
      <p>We score published promises. We cite the sentence. We do not invent scores.</p>
      <h2>Four promises ZDR conflates</h2>
      <p>The market uses “zero data retention” for four different promises:</p>
      <ol>
        <li>No-training</li>
        <li>No-retention</li>
        <li>No-logging</li>
        <li>No-human-review</li>
      </ol>
      <p>A vendor can keep three and still fail the fourth. The score records residual third-party retention of content, not the marketing label.</p>
      <h2>What this is</h2>
      <p>An opinion on published documentation: API references, DPAs, trust-center pages, and the sentences linked on each dossier. Last-verified is a clerk mark, not a continuous scan.</p>
      <p>Under provider custody, PRC-origin models are ordered last because third-party retention cannot be independently verified. Under customer custody, order is the score.</p>
      <h2>What this is not</h2>
      <p>We cannot prove absence from outside. A 0.0 requires architectural verification that no external party receives plaintext. No seed endpoint holds that score.</p>
      <h2>Corrections</h2>
      <p>Material error: 48 hours from a sourced correction against the cited sentence.</p>
      <p class="notation-line">Notation: <code>ZDR 1.0 (s,f,r) · A</code> is score, flags, evidence grade, in that order. Lower is better.</p>
      <p><a href="/contact">Speak to a ZDR expert</a> about applying this method to your agreements.</p>
    </div>"""
    return page(
        "zdr.dev: methodology",
        body,
        current="methodology",
        essay=True,
        verified=data["last_verified"],
    )


def not_found_page(data: dict) -> str:
    # Served by Cloudflare static assets (not_found_handling "404-page") with a real 404 status.
    # Root-absolute prefix because this one file answers for any missing path depth.
    body = """    <h1 class="site-h1">Page not found</h1>
    <p class="site-sub">That address is not in the registry.</p>
    <div class="prose">
      <p>The page may have moved, or the link may be mistyped.</p>
      <p><a href="/rankings">See the rankings</a> or <a href="/">go to the homepage</a>.</p>
    </div>"""
    return page(
        "zdr.dev: page not found",
        body,
        prefix="/",
        verified=data["last_verified"],
        description="Page not found.",
        extra_head='  <meta name="robots" content="noindex">\n',
    )


def proxy_page(data: dict) -> str:
    body = """    <article class="dossier">
      <h1 class="site-h1">ZDR Proxy Waitlist</h1>
      <p class="site-sub">Policy-enforced routing and retention checks for teams running AI endpoints in production.</p>
      <section class="proxy-waitlist" aria-labelledby="proxy-waitlist-h">
        <h2 id="proxy-waitlist-h">Join the waitlist</h2>
        <p>Leave your work email and the providers or models you need covered. We will reach out as early access opens.</p>
        <form class="inline-lead-form" action="/api/lead" method="post" data-success="You are on the ZDR Proxy waitlist. We will follow up by email.">
          <input type="hidden" name="type" value="proxy-waitlist">
          <input type="hidden" name="help" value="proxy-waitlist">
          <input type="text" name="company_site" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
          <div class="inline-lead-grid">
            <label>Work email <input name="email" type="email" required placeholder="you@company.com" autocomplete="email"></label>
            <label>Primary AI providers <input name="provider" type="text" placeholder="e.g. OpenAI, Anthropic, Bedrock"></label>
          </div>
          <label>Notes (optional) <textarea name="notes" rows="2" placeholder="Models, compliance requirements, or target timeline."></textarea></label>
          <button type="submit" class="btn-primary">Join proxy waitlist</button>
          <p class="inline-lead-status" role="status" hidden></p>
        </form>
      </section>
      <p><a href="/registry">Browse the provider registry</a> · <a href="/rankings">View ZDR Rankings</a> · <a href="/contact">Speak to a ZDR expert</a></p>
    </article>"""
    return page(
        "ZDR Proxy Waitlist | zdr.dev",
        body,
        current="proxy",
        verified=data["last_verified"],
        script=gen_seo.LEAD_INLINE_JS,
        description="Join the waitlist for the zdr.dev Proxy: policy-enforced routing for zero data retention AI endpoints.",
        canonical_path="/proxy",
    )


def subscribe_page(data: dict) -> str:
    body = f"""    <article class="dossier">
      <h1 class="site-h1">Subscribe to ZDR Policy Alerts</h1>
      <p class="site-sub">Get emailed when AI providers change retention windows, abuse-monitoring policies, or ZDR carve-outs.</p>
{gen_seo.alert_box_html(esc, endpoint_key="all", subject_label="any tracked AI provider's", lead_href="/contact?intent=review", lead_label="Request a provider review")}
      <p class="dim">Prefer RSS? Subscribe to the <a href="feed.xml">Atom feed</a> or read the <a href="/changelog">public changelog</a>.</p>
    </article>"""
    return page(
        "Subscribe to ZDR Policy Alerts | zdr.dev",
        body,
        verified=data["last_verified"],
        script=gen_seo.SUBSCRIBE_JS,
        description="Subscribe to email or Atom feed alerts when AI providers update their zero data retention (ZDR) terms.",
        canonical_path="/subscribe",
    )



EVIDENCE_RANK = {"V": 0, "A": 1, "B": 2, "C": 3}


def pure_score_order(endpoints: list[dict]) -> list[dict]:
    """Pure score ranking: score asc, then evidence strength, then name. No PRC sink."""
    return sorted(
        endpoints,
        key=lambda e: (
            float(e["score"]),
            EVIDENCE_RANK.get(e.get("evidence") or "", 9),
            (e.get("provider") or "").lower(),
            (e.get("scope") or "").lower(),
            e["id"],
        ),
    )


def dense_ranks(endpoints: list[dict]) -> list[tuple[int, dict]]:
    """Dense rank by score only (ties share; next rank is consecutive)."""
    ordered = pure_score_order(endpoints)
    out: list[tuple[int, dict]] = []
    last = None
    rank = 0
    for ep in ordered:
        score = float(ep["score"])
        if score != last:
            rank += 1
            last = score
        out.append((rank, ep))
    return out


def ledger_delta_html(ep: dict) -> str:
    """Score move from ledger, or seeded / dash when no scored change."""
    ledger = list(ep.get("ledger") or [])
    scored_pairs = []
    for i in range(1, len(ledger)):
        prev, cur = ledger[i - 1], ledger[i]
        if cur.get("kind") == "seeded" and prev.get("kind") == "seeded":
            continue
        try:
            old_s = float(prev.get("score"))
            new_s = float(cur.get("score"))
        except (TypeError, ValueError):
            continue
        scored_pairs.append((prev, cur, old_s, new_s))
    if not scored_pairs:
        # Only seeds (or empty): no scored change since seed
        return (
            '<span class="delta seeded" title="No scored change since seed">'
            "seeded</span>"
        )
    _prev, _cur, old_s, new_s = scored_pairs[-1]
    delta = new_s - old_s
    if abs(delta) < 1e-9:
        return (
            f'<span class="delta flat" title="Score unchanged '
            f'({fmt_score(old_s)} → {fmt_score(new_s)})">0.0</span>'
        )
    # Lower is better: negative move is an improvement
    if delta < 0:
        label = f"−{fmt_score(abs(delta))}"
        cls = "delta down"
        title = f"Improved from {fmt_score(old_s)} to {fmt_score(new_s)}"
    else:
        label = f"＋{fmt_score(delta)}"
        cls = "delta up"
        title = f"Moved from {fmt_score(old_s)} to {fmt_score(new_s)}"
    return f'<span class="{cls}" title="{esc(title)}">{esc(label)}</span>'


def recent_ledger_events(data: dict, limit: int = 12) -> list[dict]:
    """Collect non-seed score moves across endpoints, newest first."""
    events = []
    for ep in data.get("endpoints") or []:
        ledger = list(ep.get("ledger") or [])
        for i in range(1, len(ledger)):
            prev, cur = ledger[i - 1], ledger[i]
            if cur.get("kind") == "seeded":
                continue
            try:
                old_s = float(prev.get("score"))
                new_s = float(cur.get("score"))
            except (TypeError, ValueError):
                continue
            events.append(
                {
                    "date": str(cur.get("date") or ""),
                    "endpoint": ep,
                    "old": old_s,
                    "new": new_s,
                    "kind": cur.get("kind") or "update",
                }
            )
    events.sort(key=lambda x: (x["date"], x["endpoint"]["id"]), reverse=True)
    return events[:limit]


def write_og_rankings(data: dict, ranked: list[tuple[int, dict]]) -> None:
    """Paper/ink OG image (~1200×630) for rankings unfurl."""
    from PIL import Image, ImageDraw, ImageFont

    assets = SITE / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    w, h = 1200, 630
    paper = (250, 249, 246)
    ink = (20, 20, 18)
    ink60 = (86, 84, 78)
    ink40 = (139, 136, 127)
    hair = (226, 223, 214)
    chip_colors = {
        "0.0": ((16, 35, 28), (191, 231, 214)),
        "0.5": ((207, 233, 222), (11, 107, 84)),
        "1.0": ((220, 235, 216), (47, 107, 42)),
        "2.0": ((239, 234, 203), (110, 100, 16)),
        "3.0": ((242, 227, 206), (138, 85, 16)),
        "4.0": ((243, 217, 212), (138, 36, 23)),
    }
    img = Image.new("RGB", (w, h), paper)
    draw = ImageDraw.Draw(img)
    try:
        font_lg = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64
        )
        font_md = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28
        )
        font_sm = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22
        )
        font_xs = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 18
        )
        font_wm = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26
        )
    except OSError:
        font_lg = font_md = font_sm = font_xs = font_wm = ImageFont.load_default()

    # Outer frame
    draw.rectangle([24, 24, w - 25, h - 25], outline=ink, width=2)
    draw.rectangle([32, 32, w - 33, h - 33], outline=hair, width=1)

    # Dial mark
    cx, cy, r = 78, 88, 22
    draw.ellipse([cx - r, cy - r + 4, cx + r, cy + r + 4], outline=ink, width=3)
    draw.line([cx, cy - r - 10, cx, cy - 2], fill=ink, width=3)

    draw.text((112, 62), "zdr", font=font_wm, fill=ink)
    tw = draw.textlength("zdr", font=font_wm)
    draw.text((112 + tw, 62), ".dev", font=font_wm, fill=ink40)

    draw.text((64, 130), "ZDR Rankings", font=font_lg, fill=ink)
    draw.text(
        (64, 210),
        "AI endpoint data retention leaderboard  ·  lower is better",
        font=font_md,
        fill=ink60,
    )

    # Top rows
    y = 280
    for rank, ep in ranked[:5]:
        score = fmt_score(ep["score"])
        bg, fg = chip_colors.get(score, ((226, 223, 214), ink))
        name = f"{ep.get('provider') or ''} / {ep.get('scope') or ''}"
        if len(name) > 48:
            name = name[:47] + "…"
        draw.text((64, y + 6), f"#{rank}", font=font_sm, fill=ink40)
        chip = f"ZDR {score}"
        cw = max(110, int(draw.textlength(chip, font=font_sm) + 24))
        draw.rounded_rectangle([130, y, 130 + cw, y + 40], radius=4, fill=bg)
        draw.text((142, y + 8), chip, font=font_sm, fill=fg)
        draw.text((130 + cw + 18, y + 8), name, font=font_xs, fill=ink)
        y += 52

    draw.text(
        (64, h - 78),
        "Accredited to zdr.dev  ·  published promises only  ·  not an Elo arena",
        font=font_xs,
        fill=ink40,
    )
    draw.text((64, h - 52), "https://zdr.dev/rankings", font=font_sm, fill=ink)

    out = assets / "og-rankings.png"
    img.save(out, "PNG", optimize=True)
    img.convert("RGB").save(assets / "og-rankings.jpg", "JPEG", quality=88, optimize=True)
    print(f"wrote {out}")



ROW_CLICK_JS = r"""<script>
(function () {
  // Whole rankings/registry row acts like clicking the name's service-link.
  // Nested links (name, score chip → scale) keep their own targets.
  function bind(root) {
    if (!root) return;
    root.addEventListener("click", function (e) {
      if (e.defaultPrevented) return;
      if (e.button !== 0) return;
      if (e.target.closest("a, button, input, label, select, textarea")) return;
      var row = e.target.closest("tr, .rank-item, .regitem");
      if (!row || !root.contains(row)) return;
      var link = row.querySelector("a.service-link");
      if (!link) return;
      // Same navigation as clicking the name link (modifiers included).
      if (typeof link.click === "function") {
        link.click();
      } else {
        window.location.href = link.href;
      }
    });
  }
  bind(document.querySelector(".ranktablewrap"));
  bind(document.querySelector(".ranklist"));
  bind(document.querySelector(".regtablewrap"));
  bind(document.querySelector(".reglist"));
})();
</script>
"""

SHARE_JS = """<script>
(function () {
  var SHARE_URL = "https://zdr.dev/rankings";
  var SHARE_TITLE = "ZDR Rankings: AI Endpoint Data Retention Leaderboard | zdr.dev";
  var SHARE_TEXT = "Independent zero data retention (ZDR) rankings for AI endpoints. Lower is better. Accredited to zdr.dev.";

  function flash(btn, msg) {
    if (!btn) return;
    var prev = btn.getAttribute("data-label") || btn.textContent;
    btn.setAttribute("data-label", prev);
    btn.textContent = msg;
    setTimeout(function () { btn.textContent = prev; }, 1600);
  }

  function copyLink(btn) {
    function done() { flash(btn, "Copied"); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(SHARE_URL).then(done).catch(function () {
        window.prompt("Copy this link", SHARE_URL);
      });
    } else {
      window.prompt("Copy this link", SHARE_URL);
    }
  }

  function shareNative(btn) {
    if (navigator.share) {
      navigator.share({ title: SHARE_TITLE, text: SHARE_TEXT, url: SHARE_URL }).catch(function () {});
      return;
    }
    copyLink(btn);
  }

  document.querySelectorAll("[data-rankings-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () { copyLink(btn); });
  });
  document.querySelectorAll("[data-rankings-share]").forEach(function (btn) {
    if (!navigator.share) {
      btn.hidden = true;
      return;
    }
    btn.hidden = false;
    btn.addEventListener("click", function () { shareNative(btn); });
  });
})();
</script>
"""


def rankings_share_actions() -> str:
    return """      <div class="rankings-actions">
        <button type="button" class="btn-primary" data-rankings-copy>Copy link</button>
        <button type="button" class="btn-secondary" data-rankings-share hidden>Share</button>
        <a class="text-link" href="/contact">Speak to a ZDR expert</a>
      </div>"""


def rankings_table_rows(data: dict, ranked: list) -> tuple[str, str]:
    rows = []
    list_items = []
    for rank, ep in ranked:
        href = f'/e/{esc(ep["id"])}'
        logo = gen_ux.provider_logo_img(esc, ep.get("provider") or "", size=20)
        lane = esc(gen_ux.lane_label(ep.get("lane") or ""))
        verified_ep = esc(sources_date_label(ep, data))
        delta = ledger_delta_html(ep)
        flag = origin_flag_only(ep)
        lic = license_badge(ep)
        host = hosting_badge(ep)
        rows.append(
            f"""          <tr>
            <td class="col-rank mono">{rank}</td>
            <td class="col-service">
              <a class="service-link" href="{href}"><span class="svc-provider">{logo}{flag}<span class="svc-name">{esc(ep['provider'])}</span></span><span class="svc-scope">{esc(ep['scope'])}</span></a>
              <span class="svc-id mono">{esc(label_of(ep))}</span>
            </td>
            <td class="col-score"><a class="chip-link" href="/scale" title="ZDR scale definitions">{chip(ep)}</a></td>
            <td class="col-lane">{lane}</td>
            <td class="col-host">{host}</td>
            <td class="col-lic">{lic}</td>
            <td class="col-delta">{delta}</td>
            <td class="col-sources mono">{verified_ep}</td>
          </tr>"""
        )
        list_items.append(
            f"""        <li class="rank-item">
          <span class="rank-num mono">#{rank}</span>
          <a class="service-link" href="{href}"><span class="svc-provider">{logo}{flag}<span class="svc-name">{esc(ep['provider'])}</span></span><span class="svc-scope">{esc(ep['scope'])}</span></a>
          <div class="rank-meta">
            <a class="chip-link" href="/scale">{chip(ep)}</a>
            <span class="lane-tag">{lane}</span>
            {lic}{host}
            {delta}
            <span class="mono muted">{verified_ep}</span>
          </div>
        </li>"""
        )
    return "\n".join(rows), "\n".join(list_items)


def rankings_board_section(data: dict, *, heading_id: str = "board-h2", show_heading: bool = True, include_share: bool = True) -> str:
    ranked = dense_ranks(data["endpoints"])
    rows, items = rankings_table_rows(data, ranked)
    h2 = (
        f'      <h2 id="{heading_id}">ZDR Rankings</h2>'
        if show_heading
        else f'      <h2 id="{heading_id}" class="visually-hidden">Leaderboard</h2>'
    )
    share = rankings_share_actions() if include_share else ""
    return f"""    <section class="rankings-board" id="rankings" aria-labelledby="{heading_id}">
{h2}
      <p class="caption rankings-note">Sorted by score ascending (0.0 first), then evidence grade strength, then name. Dense rank: equal scores share a rank; the next distinct score takes the next integer. Origin flag shows lab country. Self-host means published weights can run on customer infrastructure; Provider-hosted means API-only. PRC-origin sink is a registry custody view, not this ranking.</p>
{share}
      <div class="regtablewrap ranktablewrap" data-view="desktop">
        <table class="regtable ranktable">
          <thead>
            <tr>
              <th scope="col">Rank</th>
              <th scope="col">Provider / service</th>
              <th scope="col">Score</th>
              <th scope="col">Lane</th>
              <th scope="col">Hosting</th>
              <th scope="col">License</th>
              <th scope="col">Δ</th>
              <th scope="col">Last verified</th>
            </tr>
          </thead>
          <tbody>
{rows}
          </tbody>
        </table>
      </div>
      <ul class="ranklist" data-view="mobile" aria-label="ZDR Rankings">
{items}
      </ul>
      <p class="rankings-registry-link"><a class="text-link" href="/registry">Full registry with search</a></p>
    </section>"""


def rankings_page(data: dict) -> str:
    ranked = dense_ranks(data["endpoints"])
    write_og_rankings(data, ranked)
    verified = data.get("last_verified") or "2026-08-24"
    events = recent_ledger_events(data)
    if events:
        change_blocks = ['      <ul class="change-list">']
        for ev in events:
            ep = ev["endpoint"]
            change_blocks.append(
                f'        <li><span class="mono">{esc(ev["date"])}</span> '
                f'<a href="/e/{esc(ep["id"])}">{esc(label_of(ep))}</a> '
                f'<span class="mono">− {esc(fmt_score(ev["old"]))} / ＋ {esc(fmt_score(ev["new"]))}</span></li>'
            )
        change_blocks.append("      </ul>")
        changes_html = "\n".join(change_blocks)
    else:
        changes_html = (
            f'      <p class="seed-board">Seed board locked {esc(verified)}. '
            "Scored moves will appear here.</p>"
        )

    elements = []
    for i, (rank, ep) in enumerate(ranked, start=1):
        elements.append(
            "{"
            f'"@type":"ListItem","position":{i},'
            f'"url":"https://zdr.dev/e/{ep["id"]}",'
            f'"name":{json.dumps(notation(ep) + " · " + (ep.get("provider") or "") + " / " + (ep.get("scope") or ""))}'
            "}"
        )
    title = "ZDR Rankings: AI Endpoint Data Retention Leaderboard | zdr.dev"
    desc = (
        "Independent ZDR Rankings for AI endpoints by residual data retention. "
        "Zero data retention scored on the ZDR Scale. Lower is better. Accredited to zdr.dev."
    )
    ld = (
        '<script type="application/ld+json">'
        '{"@context":"https://schema.org","@graph":['
        '{"@type":"WebPage","@id":"https://zdr.dev/rankings#webpage",'
        '"url":"https://zdr.dev/rankings","name":'
        + json.dumps(title)
        + ',"description":'
        + json.dumps(desc)
        + ',"isPartOf":{"@type":"WebSite","name":"zdr.dev","url":"https://zdr.dev/"}},'
        '{"@type":"ItemList","@id":"https://zdr.dev/rankings#list",'
        '"name":"ZDR Rankings","itemListOrder":"https://schema.org/ItemListOrderAscending",'
        '"numberOfItems":'
        + str(len(ranked))
        + ',"itemListElement":['
        + ",".join(elements)
        + "]}"
        "]}</script>\n"
    )
    head = (
        '  <link rel="canonical" href="https://zdr.dev/rankings">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        '  <meta property="og:url" content="https://zdr.dev/rankings">\n'
        '  <meta property="og:type" content="website">\n'
        '  <meta property="og:site_name" content="zdr.dev">\n'
        '  <meta property="og:image" content="https://zdr.dev/assets/og-rankings.png">\n'
        '  <meta property="og:image:width" content="1200">\n'
        '  <meta property="og:image:height" content="630">\n'
        '  <meta name="twitter:card" content="summary_large_image">\n'
        f'  <meta name="twitter:title" content="{esc(title)}">\n'
        f'  <meta name="twitter:description" content="{esc(desc)}">\n'
        '  <meta name="twitter:image" content="https://zdr.dev/assets/og-rankings.png">\n'
        + ld
    )
    n = len(ranked)
    body = f"""    <header class="rankings-head">
      <p class="hero-context">Public comparative board</p>
      <h1 class="site-h1" id="rankings-h1">ZDR Rankings</h1>
      <p class="site-sub">Independent ranking of AI endpoints by residual data retention (The ZDR Scale). Lower is better. Accredited to zdr.dev.</p>
      <p class="rankings-meta mono">Last verified {esc(verified)} · {n} endpoints · dense rank by score</p>
{rankings_share_actions()}
    </header>

{rankings_board_section(data, heading_id="board-h2", show_heading=False, include_share=False)}

    <section class="rankings-method" aria-labelledby="method-rank-h2">
      <h2 id="method-rank-h2">Methodology</h2>
      <p>We score published promises. The unit is the endpoint (model × platform × feature), not the company. Lower is better on the countdown scale; 0.0 (Sovereign) is none issued in the seed. This board is not an LM Arena capability Elo and does not invent votes. It is a public comparative board of residual data retention claims, analogous in presentation only.</p>
      <p><a class="text-link" href="/scale">The ZDR Scale</a> · <a class="text-link" href="/methodology">Full methodology</a></p>
    </section>

    <section class="rankings-changes" aria-labelledby="changes-h2">
      <h2 id="changes-h2">Changes over time</h2>
{changes_html}
    </section>

    <section class="rankings-cta" aria-labelledby="cta-rank-h2">
      <h2 id="cta-rank-h2">Need this applied to your stack?</h2>
      <p class="section-intro">Map coverage, exceptions, and negotiation asks for the endpoints you actually use.</p>
      <div class="hero-actions">
        <a class="btn-primary" href="/contact">Speak to a ZDR expert</a>
        <a class="text-link" href="/registry">Open the provider registry</a>
      </div>
    </section>"""

    return page(
        title,
        body,
        current="rankings",
        verified=verified,
        script=SHARE_JS + "\n" + ROW_CLICK_JS,
        description=desc,
        extra_head=head,
    )



def write_mark() -> None:
    (SITE / "mark.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">'
        '<circle cx="24" cy="26" r="17" stroke="currentColor" stroke-width="4"/>'
        '<line x1="24" y1="0" x2="24" y2="14" stroke="currentColor" stroke-width="4"/>'
        "</svg>\n"
    )


def write_seo(data: dict) -> None:
    (SITE / "robots.txt").write_text(gen_seo.build_robots_txt())
    (SITE / "sitemap.xml").write_text(gen_seo.build_sitemap_xml(data))
    (SITE / "llms.txt").write_text(
        gen_seo.build_llms_txt(
            data,
            notation_fn=notation,
            label_of_fn=label_of,
            summary_fn=gen_ux.retention_summary,
            pure_order_fn=pure_score_order,
        )
    )
    (SITE / "llms-full.txt").write_text(
        gen_seo.build_llms_full_txt(
            data,
            notation_fn=notation,
            label_of_fn=label_of,
            summary_fn=gen_ux.retention_summary,
            pure_order_fn=pure_score_order,
        )
    )
    (SITE / "feed.xml").write_text(
        gen_seo.build_atom_feed(data, label_of_fn=label_of, fmt_score_fn=fmt_score)
    )


def write_identity() -> None:
    p = ROOT / "identity-v0.1.html"
    if not p.exists():
        return
    src = p.read_text()
    if "<html" in src[:200].lower():
        (SITE / "identity.html").write_text(src)
        return
    if "</style>" not in src:
        raise SystemExit("identity-v0.1.html missing </style>")
    head, rest = src.split("</style>", 1)
    (SITE / "identity.html").write_text(
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        + head
        + "</style>\n"
        "</head>\n"
        "<body>\n"
        + rest.strip()
        + "\n</body>\n"
        "</html>\n"
    )


def main() -> None:
    data = json.loads(SRC.read_text())
    endpoints = sorted(
        data["endpoints"],
        key=lambda e: (
            1 if origin_of(e)["iso"] == "CN" else 0,
            float(e["score"]),
            e["provider"],
            e["id"],
        ),
    )
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "e").mkdir(parents=True, exist_ok=True)
    (SITE / "index.html").write_text(index_page(data, endpoints))
    (SITE / "rankings.html").write_text(rankings_page(data))
    (SITE / "registry.html").write_text(registry_page(data, endpoints))
    (SITE / "scale.html").write_text(scale_page(data))
    (SITE / "methodology.html").write_text(methodology_page(data))
    (SITE / "consulting.html").write_text(consulting_page(data))
    (SITE / "contact.html").write_text(contact_page(data))
    (SITE / "proxy.html").write_text(proxy_page(data))
    (SITE / "crosswalk.html").write_text(
        gen_plan.crosswalk_page(
            data,
            esc=esc,
            page_fn=page,
            chip_fn=chip,
            fmt_score_fn=fmt_score,
            notation_fn=notation,
            label_of_fn=label_of,
            breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
            org_node_fn=gen_seo.org_node,
        )
    )
    (SITE / "spec").mkdir(exist_ok=True)
    (SITE / "spec" / "v1.html").write_text(
        gen_plan.spec_v1_page(
            data,
            esc=esc,
            page_fn=page,
            fmt_score_fn=fmt_score,
            breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
            org_node_fn=gen_seo.org_node,
        )
    )
    (SITE / "api.html").write_text(
        gen_plan.api_docs_page(
            data,
            esc=esc,
            page_fn=page,
            breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
            org_node_fn=gen_seo.org_node,
        )
    )
    (SITE / "check.html").write_text(
        gen_plan.coverage_check_page(
            data,
            esc=esc,
            page_fn=page,
            breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
            org_node_fn=gen_seo.org_node,
        )
    )
    (SITE / "state-of-zdr.html").write_text(
        gen_plan.state_of_zdr_page(
            data,
            esc=esc,
            page_fn=page,
            fmt_score_fn=fmt_score,
            group_providers_fn=gen_seo.group_providers,
            breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
            org_node_fn=gen_seo.org_node,
        )
    )
    (SITE / "kit.html").write_text(
        gen_plan.reviewer_kit_index_page(
            data,
            esc=esc,
            page_fn=page,
            group_providers_fn=gen_seo.group_providers,
            provider_slug_fn=gen_seo.provider_slug,
            fmt_score_fn=fmt_score,
            breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
            org_node_fn=gen_seo.org_node,
        )
    )
    (SITE / "kit").mkdir(exist_ok=True)
    for prov, prov_eps in gen_seo.group_providers(data).items():
        pslug = gen_seo.provider_slug(prov)
        (SITE / "kit" / f"{pslug}.html").write_text(
            gen_plan.reviewer_kit_page(
                data,
                prov,
                prov_eps,
                esc=esc,
                page_fn=page,
                chip_fn=chip,
                label_of_fn=label_of,
                provider_slug_fn=gen_seo.provider_slug,
                lead_inline_js=gen_seo.LEAD_INLINE_JS,
                breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
                org_node_fn=gen_seo.org_node,
            )
        )
    (SITE / "clause.html").write_text(
        gen_plan.clause_page(
            data,
            esc=esc,
            page_fn=page,
            breadcrumb_ld_fn=gen_seo.breadcrumb_ld,
            org_node_fn=gen_seo.org_node,
        )
    )
    (SITE / "404.html").write_text(not_found_page(data))
    (SITE / "subscribe.html").write_text(subscribe_page(data))
    if SRC.resolve() != (SITE / "registry.json").resolve():
        shutil.copy2(SRC, SITE / "registry.json")
    write_mark()
    write_identity()
    write_seo(data)
    (SITE / "what-is-zdr.html").write_text(
        gen_seo.what_is_zdr_page(
            data,
            esc=esc,
            page_fn=page,
            chip_fn=chip,
            fmt_score_fn=fmt_score,
            label_of_fn=label_of,
            pure_order_fn=pure_score_order,
            summary_fn=gen_ux.retention_summary,
            lane_label_fn=gen_ux.lane_label,
        )
    )
    (SITE / "zero-data-retention-ai-tools.html").write_text(
        gen_seo.zdr_ai_tools_page(
            data,
            esc=esc,
            page_fn=page,
            chip_fn=chip,
            fmt_score_fn=fmt_score,
            notation_fn=notation,
            label_of_fn=label_of,
            pure_order_fn=pure_score_order,
            summary_fn=gen_ux.retention_summary,
        )
    )
    (SITE / "zero-data-retention.html").write_text(
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta http-equiv="refresh" content="0; url=/what-is-zdr">\n'
        '  <link rel="canonical" href="https://zdr.dev/what-is-zdr">\n'
        "  <title>What is Zero Data Retention (ZDR)? | zdr.dev</title>\n"
        '  <meta name="description" content="Plain definition of zero data retention (ZDR) for AI endpoints, the ZDR Scale, and live scores.">\n'
        '  <script>location.replace("/what-is-zdr");</script>\n'
        "</head>\n"
        "<body>\n"
        '  <p>Moved to <a href="/what-is-zdr">what-is-zdr.html</a> (What is ZDR?).</p>\n'
        "</body>\n"
        "</html>\n"
    )
    (SITE / "changelog.html").write_text(
        gen_seo.changelog_page(
            data,
            esc=esc,
            page_fn=page,
            chip_parts_fn=gen_ux.chip_parts,
            chip_class_fn=chip_class,
            fmt_score_fn=fmt_score,
            label_of_fn=label_of,
        )
    )
    (SITE / "p").mkdir(exist_ok=True)
    for prov, prov_eps in gen_seo.group_providers(data).items():
        pslug = gen_seo.provider_slug(prov)
        (SITE / "p" / f"{pslug}.html").write_text(
            gen_seo.provider_hub_page(
                data,
                prov,
                prov_eps,
                esc=esc,
                page_fn=page,
                chip_fn=chip,
                fmt_score_fn=fmt_score,
                notation_fn=notation,
                label_of_fn=label_of,
                summary_fn=gen_ux.retention_summary,
                lane_label_fn=gen_ux.lane_label,
                provider_logo_fn=gen_ux.provider_logo_img,
            )
        )
    (SITE / "compare").mkdir(exist_ok=True)
    for comp in gen_seo.COMPARISONS:
        (SITE / "compare" / f"{comp['slug']}.html").write_text(
            gen_seo.comparison_page(
                data,
                comp,
                esc=esc,
                page_fn=page,
                chip_fn=chip,
                notation_fn=notation,
                label_of_fn=label_of,
                summary_fn=gen_ux.retention_summary,
                lane_label_fn=gen_ux.lane_label,
            )
        )
    for ep in data["endpoints"]:
        (SITE / "e" / f"{ep['id']}.html").write_text(dossier(data, ep))
    files = sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob("*") if p.is_file())
    print(f"wrote {len(files)} files")
    for f in files:
        print(f)


if __name__ == "__main__":
    main()
