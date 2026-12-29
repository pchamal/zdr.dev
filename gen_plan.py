#!/usr/bin/env python3
"""Additional site pages for zdr.dev: crosswalk, versioned spec, contract clause, API docs, buyer tools."""

from __future__ import annotations

import json
from typing import Callable

SITE_URL = "https://zdr.dev"


def crosswalk_page(
    data: dict,
    *,
    esc: Callable,
    page_fn: Callable,
    chip_fn: Callable,
    fmt_score_fn: Callable,
    notation_fn: Callable,
    label_of_fn: Callable,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    zdr_eps = sorted(
        [e for e in data["endpoints"] if float(e["score"]) <= 1.0 or e.get("lane") == "zdr"],
        key=lambda e: (float(e["score"]), e["provider"].lower(), e["id"]),
    )

    lab_rows = []
    for ep in zdr_eps:
        flags = ", ".join(ep.get("flags") or []) or "none"
        src = (ep.get("sources") or [""])[0]
        src_link = f'<a href="{esc(src)}" rel="noopener noreferrer">Primary source</a>' if src else ""
        lab_rows.append(
            f"          <tr>"
            f'<td><a href="/e/{esc(ep["id"])}"><strong>{esc(label_of_fn(ep))}</strong></a></td>'
            f"<td>{chip_fn(ep)}</td>"
            f"<td><code>{esc(flags)}</code></td>"
            f"<td>{esc(ep.get('zdr_path') or ep.get('default_posture') or '')}</td>"
            f'<td class="mono">{esc(ep.get("verified") or verified)}</td>'
            f"<td>{src_link}</td>"
            f"</tr>"
        )

    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <a href="/spec/v1">Spec v1</a>
        <span aria-hidden="true">/</span>
        <span>Crosswalk</span>
      </nav>
      <header class="dossier-head">
        <h1 class="site-h1">ZDR Program Crosswalk</h1>
        <p class="site-sub">How gateway ZDR verification programs and native lab ZDR tiers map onto <a href="/spec/v1">The ZDR Scale v1.0</a>. Last verified <span class="mono">{esc(verified)}</span>.</p>
      </header>

      <section class="prose" aria-labelledby="gw-crosswalk-h">
        <h2 id="gw-crosswalk-h">Gateway ZDR verification programs</h2>
        <p>Multi-provider gateways have begun introducing independent audit and verification labels on top of contractual ZDR agreements. Because a gateway adds a routing hop and routes across heterogeneous downstream providers, zdr.dev maps each program onto the Scale per endpoint rather than issuing a blanket company badge.</p>

        <div class="regtablewrap">
          <table class="regtable">
            <thead>
              <tr>
                <th scope="col">Program</th>
                <th scope="col">Scale mapping</th>
                <th scope="col">What it verifies (primary source)</th>
                <th scope="col">Key gaps vs. Scale</th>
                <th scope="col">Verified</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>OpenRouter Verified ZDR</strong><br><a href="https://openrouter.ai/blog/announcements/verified-zdr/" rel="noopener noreferrer">Announcement (2026-12-21)</a></td>
                <td><span class="chip c05">ZDR 0.5 (x) · A</span> to <span class="chip c10">ZDR 1.0 (s,f,x) · A</span><br><span class="dim">Per downstream endpoint</span></td>
                <td>Two qualification paths: (1) quarterly independent audit (source code review + live cloud config) against OpenRouter&rsquo;s ZDR definition (no persistent storage, no logs/traces/crash dumps, in-memory-only KV cache, no training/human review), or (2) passing Stripe&rsquo;s vendor security assessment (e.g., Vertex, Bedrock, OpenAI). Plus continuous canary/fingerprinting tests across 127 launch models.</td>
                <td>Dual qualification paths have different evidence strength (code audit vs. vendor assessment); legally required abuse exceptions are permitted if disclosed; OpenRouter itself is an intermediary hop (<code>x</code>); code audits are point-in-time rather than cryptographic TEE attestation (<code>V</code>).</td>
                <td class="mono">{esc(verified)}</td>
              </tr>
              <tr>
                <td><strong>Vercel Audited ZDR (AI Gateway)</strong><br><a href="https://vercel.com/blog/introducing-audited-zdr-on-ai-gateway" rel="noopener noreferrer">Announcement (2026-11-23)</a></td>
                <td><span class="chip c05">ZDR 0.5 (x) · A</span><br><span class="dim">Once public audit report is published</span></td>
                <td>Independent security firm audits serving-path source code, infrastructure configuration, and live marked-prompt tests; confirms zero durable storage, RAM-only KV cache (disclosed), no failover to non-ZDR endpoints, no human access, sub-processor compliance, and no training. Public report published under auditor&rsquo;s name, plus canary monitoring between audits. Launch partners beginning audits: Baseten, Modal, Wafer.</td>
                <td>Launch partners had begun audits at announcement; effective score depends on published report scope per model/endpoint; Vercel AI Gateway is an intermediary routing hop (<code>x</code>); does not constitute cryptographic attestation (<code>V</code>) or sovereign <code>0.0</code>.</td>
                <td class="mono">{esc(verified)}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <h3>Primary source quotes</h3>
        <blockquote>
          <p>&ldquo;Starting today, OpenRouter is launching Verified ZDR, a new tier of Zero Data Retention for providers that meet a higher bar than our standard ZDR requirements. Turn it on, and your requests only go to those providers, across 127 models on day one.&rdquo; &ldquo;Any provider that wants to join Verified ZDR passes a quarterly independent audit against OpenRouter&rsquo;s ZDR definition. Modal is the first.&rdquo; &ldquo;Major cloud platforms and first-party labs can also qualify by passing Stripe&rsquo;s stringent vendor security assessment like Google Vertex, Amazon Bedrock, and OpenAI.&rdquo;</p>
          <footer>OpenRouter, <a href="https://openrouter.ai/blog/announcements/verified-zdr/" rel="noopener noreferrer">Introducing Verified ZDR</a>, published 2026-12-21, verified {esc(verified)}.</footer>
        </blockquote>
        <blockquote>
          <p>&ldquo;A provider is labeled Audited ZDR only after an independent security firm tests its zero data retention claims against its code, infrastructure, and live traffic, then publishes the report. Baseten, Modal, and Wafer are launch partners that have already begun audits.&rdquo; &ldquo;The audit confirms that customer data is never written or retained on durable storage in any system.&rdquo;</p>
          <footer>Vercel, <a href="https://vercel.com/blog/introducing-audited-zdr-on-ai-gateway" rel="noopener noreferrer">Introducing Audited ZDR on AI Gateway</a>, published 2026-11-23, verified {esc(verified)}.</footer>
        </blockquote>
      </section>

      <section aria-labelledby="lab-crosswalk-h">
        <h2 id="lab-crosswalk-h">Native lab and cloud ZDR programs</h2>
        <p>Every native ZDR tier currently scored in the zdr.dev registry, mapped onto <a href="/spec/v1">The ZDR Scale v1.0</a> with its active exception flags and approval path.</p>
        <div class="regtablewrap">
          <table class="regtable">
            <thead>
              <tr>
                <th scope="col">Endpoint</th>
                <th scope="col">Scale score</th>
                <th scope="col">Flags</th>
                <th scope="col">Approval / mechanism</th>
                <th scope="col">Verified</th>
                <th scope="col">Source</th>
              </tr>
            </thead>
            <tbody>
{chr(10).join(lab_rows)}
            </tbody>
          </table>
        </div>
      </section>

      <p class="notation-line">Read <a href="/spec/v1">The ZDR Scale v1.0 specification</a> · Use the <a href="/clause">model contract clause</a> · Compare all endpoints in the <a href="/registry">registry</a>.</p>
    </article>"""

    title = "ZDR Program Crosswalk: OpenRouter Verified, Vercel Audited & Lab ZDR | zdr.dev"
    desc = "Maps OpenRouter Verified ZDR, Vercel Audited ZDR on AI Gateway, and native AI lab ZDR programs onto The ZDR Scale v1.0 with primary quotes."
    canon = f"{SITE_URL}/crosswalk"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {
                    "@type": "WebPage",
                    "@id": canon + "#webpage",
                    "url": canon,
                    "name": title,
                    "description": desc,
                    "dateModified": verified,
                    "publisher": {"@id": f"{SITE_URL}/#organization"},
                },
                breadcrumb_ld_fn([
                    ("zdr.dev", f"{SITE_URL}/"),
                    ("Spec v1", f"{SITE_URL}/spec/v1"),
                    ("Crosswalk", canon),
                ]),
            ],
        }, ensure_ascii=False)
        + "</script>\n"
    )
    head = f'  <link rel="canonical" href="{canon}">\n' + ld
    return page_fn(title, body, verified=verified, description=desc, extra_head=head)


def spec_v1_page(
    data: dict,
    *,
    esc: Callable,
    page_fn: Callable,
    fmt_score_fn: Callable,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    level_rows = "\n".join(
        f"          <tr><td><code>ZDR {esc(fmt_score_fn(s['score']))}</code></td>"
        f"<td><strong>{esc(s['name'])}</strong></td>"
        f"<td>{esc(s['definition'])}</td></tr>"
        for s in data["scores"]
    )
    flag_rows = "\n".join(
        f"          <tr><td><code>{esc(k)}</code></td><td>{esc(v)}</td></tr>"
        for k, v in data["exception_flags"].items()
    )
    ev_rows = "\n".join(
        f"          <tr><td><code>{esc(k)}</code></td><td>{esc(v)}</td></tr>"
        for k, v in data["evidence_grades"].items()
    )

    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <span>Spec v1.0</span>
      </nav>
      <header class="dossier-head">
        <p class="hero-context">Open specification · CC BY 4.0</p>
        <h1 class="site-h1">The ZDR Scale Specification (v1.0)</h1>
        <p class="site-sub">Version 1.0 · Published <span class="mono">2026-12-29</span> · Stable permalink: <code>https://zdr.dev/spec/v1</code> (alias: <code>/spec/latest</code>)</p>
      </header>

      <section class="prose" aria-labelledby="spec-unit">
        <h2 id="spec-unit">1. Unit of measurement</h2>
        <p>The ZDR Scale scores a single <strong>endpoint</strong>, defined as the tuple <code>(model x platform x feature)</code>, never a company. Two APIs from the same vendor, or two modes on the same API (for example, default vs. ZDR-approved org, or stateless chat completions vs. stateful threads), receive separate scores.</p>
        <p>The scale runs downward: <strong>lower is better</strong>. <code>4.0</code> represents open intake; <code>0.0</code> represents sovereign execution where no external party ever receives plaintext.</p>
      </section>

      <section class="prose" aria-labelledby="spec-floor">
        <h2 id="spec-floor">2. Universal floor</h2>
        <p>{esc(data["universal_floor"])}. These statutory and operational realities apply to every score above <code>0.0</code> and do not trigger an exception flag by themselves.</p>
      </section>

      <section aria-labelledby="spec-levels">
        <h2 id="spec-levels">3. Scale levels</h2>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Level</th><th scope="col">Name</th><th scope="col">Normative definition</th></tr></thead>
            <tbody>
{level_rows}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="spec-flags">
        <h2 id="spec-flags">4. Exception flags</h2>
        <p>Flags annotate residual carve-outs that persist at the assigned score. Flags appear in parentheses in canonical order <code>(s,f,h,r,x)</code>.</p>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Flag</th><th scope="col">Meaning</th></tr></thead>
            <tbody>
{flag_rows}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="spec-evidence">
        <h2 id="spec-evidence">5. Evidence grades</h2>
        <p>Every score carries a single evidence grade reflecting the strongest primary artifact verified for the record.</p>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Grade</th><th scope="col">Meaning</th></tr></thead>
            <tbody>
{ev_rows}
            </tbody>
          </table>
        </div>
      </section>

      <section class="prose" aria-labelledby="spec-lanes">
        <h2 id="spec-lanes">6. Lanes</h2>
        <ul>
          <li><code>zdr</code>: A dedicated zero data retention tier, toggle, or approved org posture.</li>
          <li><code>api-default</code>: The standard paid or self-serve API posture before any ZDR addendum or toggle.</li>
          <li><code>enterprise</code>: An enterprise cloud or contracted platform lane with distinct retention terms.</li>
        </ul>
      </section>

      <section class="prose" aria-labelledby="spec-notation">
        <h2 id="spec-notation">7. Canonical notation and scoring rules</h2>
        <p>Canonical notation is <code>ZDR &lt;score&gt; [(&lt;flags&gt;)] · &lt;evidence&gt;</code>, for example <code>ZDR 1.0 (s,f,r) · A</code> or <code>ZDR 0.5 · A</code>.</p>
        <ol>
          <li><strong>Worst-case in scope:</strong> If an endpoint&rsquo;s documented scope allows retention on a default path, the score reflects that default retention. Separate ZDR tiers are scored as separate endpoints.</li>
          <li><strong>Primary sources only:</strong> Scores and score changes require a fetched, dated primary source (DPA, terms, privacy policy, or official documentation). Unverified marketing claims grade no higher than <code>C</code>.</li>
          <li><strong>No paid upgrades:</strong> Scale scores and <code>0.0</code> Sovereign status cannot be purchased.</li>
          <li><strong>Public ledger:</strong> Every change to a score, flag, or evidence grade is appended to the endpoint&rsquo;s ledger with date, old/new values, and source URL.</li>
        </ol>
      </section>

      <section class="prose" aria-labelledby="spec-changelog">
        <h2 id="spec-changelog">8. Specification changelog</h2>
        <ul>
          <li><strong>v1.0 (2026-12-29):</strong> Formalized The ZDR Scale v1.0 specification with 6 levels (4.0 to 0.0), 5 exception flags (s, f, h, r, x), 4 evidence grades (V, A, B, C), 3 lanes, canonical notation, and CC BY 4.0 licensing.</li>
        </ul>
      </section>

      <section class="prose" aria-labelledby="spec-license">
        <h2 id="spec-license">9. License</h2>
        <p>The ZDR Scale v1.0 specification is published under <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener noreferrer">Creative Commons Attribution 4.0 International (CC BY 4.0)</a>. You may reference, cite, or incorporate <code>ZDR Scale v1.0</code> in security policies, RFPs, and vendor questionnaires with attribution to <code>zdr.dev</code>.</p>
      </section>

      <p class="notation-line">See the <a href="/crosswalk">ZDR Program Crosswalk</a> · Copy the <a href="/clause">Model Contract Clause</a> · Browse the <a href="/registry">Registry</a>.</p>
    </article>"""

    title = "The ZDR Scale Specification v1.0 | zdr.dev"
    desc = "Open versioned specification (v1.0, CC BY 4.0) for The ZDR Scale: levels 4.0 to 0.0, exception flags, evidence grades, lanes, and scoring rules."
    canon = f"{SITE_URL}/spec/v1"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {
                    "@type": "TechArticle",
                    "@id": canon + "#spec",
                    "url": canon,
                    "headline": "The ZDR Scale Specification v1.0",
                    "version": "1.0",
                    "datePublished": "2026-12-29",
                    "dateModified": verified,
                    "license": "https://creativecommons.org/licenses/by/4.0/",
                    "publisher": {"@id": f"{SITE_URL}/#organization"},
                },
                breadcrumb_ld_fn([
                    ("zdr.dev", f"{SITE_URL}/"),
                    ("Spec v1.0", canon),
                ]),
            ],
        }, ensure_ascii=False)
        + "</script>\n"
    )
    head = f'  <link rel="canonical" href="{canon}">\n' + ld
    return page_fn(title, body, prefix="../", verified=verified, description=desc, extra_head=head)


def clause_page(
    data: dict,
    *,
    esc: Callable,
    page_fn: Callable,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <a href="/spec/v1">Spec v1</a>
        <span aria-hidden="true">/</span>
        <span>Model Contract Clause</span>
      </nav>
      <header class="dossier-head">
        <p class="hero-context">Template only · Not legal advice</p>
        <h1 class="site-h1">Model Zero Data Retention Contract Clause</h1>
        <p class="site-sub">Draft DPA / addendum language referencing <a href="/spec/v1">The ZDR Scale v1.0</a>. Have qualified legal counsel review and adapt before executing.</p>
      </header>

      <section class="dossier-alternatives" aria-labelledby="clause-notice-h">
        <h2 id="clause-notice-h">Notice</h2>
        <p>This page provides an open template under CC BY 4.0 for discussion with counsel and AI vendors. It is not legal advice and creates no attorney-client relationship.</p>
      </section>

      <section class="prose" aria-labelledby="clause-10-h">
        <h2 id="clause-10-h">Option A: Contractual ZDR (ZDR 1.0 · A)</h2>
        <p>Use when contracting for API-level zero data retention where specific stateful features or statutory exceptions must be enumerated.</p>
        <pre class="clause-block"><code>Section [X]. Zero Data Retention (ZDR Scale v1.0: ZDR 1.0).

1. Covered Endpoints. This Section applies to the models, API endpoints, regions, and
   organization/project IDs listed in Schedule [A] ("Covered Endpoints").

2. No Content Retention. For all Customer Inputs and Outputs processed through Covered
   Endpoints, Provider shall not store, log, cache on durable media, or otherwise retain
   prompt content, completions, system prompts, tool payloads, or uploaded files after
   returning the response, and shall not use such content for model training, fine-tuning,
   or evaluation, consistent with ZDR 1.0 under The ZDR Scale v1.0 (https://zdr.dev/spec/v1).

3. Permitted Exceptions (Explicit Enumeration). No exception applies unless listed in
   Schedule [A] with its exact retention window:
   (a) Safety/Abuse Retention (Flag s): [None / strictly limited to X days for automated
       CSAM or legal-process obligations only].
   (b) Stateful Features (Flag f): Stateful endpoints (files, batch, threads, server-side
       storage) are disabled by default for Covered Endpoints unless explicitly enabled by
       Customer.
   (c) Human Review (Flag h): Prohibited except where required by binding law.
   (d) Subprocessors (Flag x): Provider shall flow down equivalent ZDR obligations to all
       subprocessors handling Covered Endpoint payloads and list them in Schedule [A].

4. No Silent Downgrade (Flag r Mitigation). Provider shall not unilaterally revoke ZDR
   status, route Covered Endpoint traffic to non-ZDR backends, or alter default retention
   windows without at least [30] days prior written notice to Customer.</code></pre>
      </section>

      <section class="prose" aria-labelledby="clause-05-h">
        <h2 id="clause-05-h">Option B: Architectural ZDR (ZDR 0.5 · A)</h2>
        <p>Use when requiring that stateful features be rejected at the API boundary and no content touch durable storage.</p>
        <pre class="clause-block"><code>Section [X]. Architectural Zero Data Retention (ZDR Scale v1.0: ZDR 0.5).

1. Zero Durable Writes. For all Covered Endpoints listed in Schedule [A], Provider
   represents that Customer Inputs and Outputs are processed solely in volatile memory
   (RAM) and are never written to disk, object storage, databases, request logs, crash
   dumps, observability traces, or backups, consistent with ZDR 0.5 under The ZDR Scale
   v1.0 (https://zdr.dev/spec/v1).

2. Stateful Feature Enforcement. Any request invoking a stateful or persistent feature
   (including server-side storage, fine-tuning, or disk-backed caching) on a Covered
   Endpoint shall be rejected with an error rather than silently retaining data.

3. Failover Prohibition. Requests marked for Covered Endpoints shall never fail over to
   non-ZDR regions, models, or sub-providers.

4. Verification. Upon written request, Provider shall supply its most recent independent
   ZDR architecture audit summary or equivalent primary documentation covering Covered
   Endpoints.</code></pre>
      </section>

      <section class="dossier-consult" aria-labelledby="clause-help-h">
        <h2 id="clause-help-h">Applying this to your vendor agreements?</h2>
        <p>We help teams map which clauses and exception flags actually apply to their specific provider and model stack.</p>
        <p><a class="btn-primary" href="/contact?intent=review">Speak to a ZDR expert</a></p>
      </section>

      <p class="notation-line">Reference <a href="/spec/v1">The ZDR Scale v1.0</a> · Compare programs in the <a href="/crosswalk">Crosswalk</a> · Check live scores in the <a href="/registry">Registry</a>.</p>
    </article>"""

    title = "Model Zero Data Retention (ZDR) Contract Clause Template | zdr.dev"
    desc = "Open model contract clause template referencing The ZDR Scale v1.0 (ZDR 1.0 and ZDR 0.5) for AI vendor DPAs and addenda. Template only, not legal advice."
    canon = f"{SITE_URL}/clause"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {
                    "@type": "WebPage",
                    "@id": canon + "#webpage",
                    "url": canon,
                    "name": title,
                    "description": desc,
                    "dateModified": verified,
                    "publisher": {"@id": f"{SITE_URL}/#organization"},
                },
                breadcrumb_ld_fn([
                    ("zdr.dev", f"{SITE_URL}/"),
                    ("Spec v1", f"{SITE_URL}/spec/v1"),
                    ("Model Contract Clause", canon),
                ]),
            ],
        }, ensure_ascii=False)
        + "</script>\n"
    )
    head = f'  <link rel="canonical" href="{canon}">\n' + ld
    return page_fn(title, body, verified=verified, description=desc, extra_head=head)


def badge_embed_html(esc: Callable, ep: dict) -> str:
    eid = ep["id"]
    badge_url = f"{SITE_URL}/badge/{eid}.svg"
    ep_url = f"{SITE_URL}/e/{eid}"
    md = f"[![zdr.dev score]({badge_url})]({ep_url})"
    ht = f'<a href="{ep_url}"><img src="{badge_url}" alt="zdr.dev score"></a>'
    return f"""      <section class="dossier-claim" aria-labelledby="badge-h">
        <details>
          <summary id="badge-h">Embed live ZDR badge</summary>
          <p><img src="/badge/{esc(eid)}.svg" alt="zdr.dev badge for {esc(eid)}" height="22"></p>
          <p class="dim">Markdown:</p>
          <pre class="clause-block"><code>{esc(md)}</code></pre>
          <p class="dim">HTML:</p>
          <pre class="clause-block"><code>{esc(ht)}</code></pre>
        </details>
      </section>"""


def api_docs_page(
    data: dict,
    *,
    esc: Callable,
    page_fn: Callable,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    n_eps = len(data["endpoints"])
    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <span>API &amp; MCP</span>
      </nav>
      <header class="dossier-head">
        <p class="hero-context">Read-only · Open CORS · No key required</p>
        <h1 class="site-h1">zdr.dev API, Remote MCP &amp; Badges</h1>
        <p class="site-sub">Machine-readable access to all {n_eps} verified AI data retention dossiers, updated daily. Last verified <span class="mono">{esc(verified)}</span>.</p>
      </header>

      <section class="prose" aria-labelledby="rest-h">
        <h2 id="rest-h">REST JSON API (v1)</h2>
        <p>All endpoints return UTF-8 JSON with open CORS (<code>Access-Control-Allow-Origin: *</code>) and edge caching.</p>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Endpoint</th><th scope="col">Description</th><th scope="col">Query parameters</th></tr></thead>
            <tbody>
              <tr><td><code>GET /api/v1/endpoints</code></td><td>List all scored endpoints</td><td><code>provider</code>, <code>lane</code>, <code>max_score</code>, <code>q</code></td></tr>
              <tr><td><code>GET /api/v1/endpoints/{{id}}</code></td><td>Full dossier record + ledger for one endpoint</td><td>none</td></tr>
              <tr><td><code>GET /api/v1/providers</code></td><td>Provider summary with endpoint counts and best/worst scores</td><td>none</td></tr>
              <tr><td><code>GET /api/v1/scale</code></td><td>The ZDR Scale v1.0 definitions, flags, and evidence grades</td><td>none</td></tr>
            </tbody>
          </table>
        </div>
        <pre class="clause-block"><code>curl -s "https://zdr.dev/api/v1/endpoints?max_score=1.0"
curl -s "https://zdr.dev/api/v1/endpoints/openai-api-zdr"
curl -s "https://zdr.dev/api/v1/providers"
curl -s "https://zdr.dev/api/v1/scale"</code></pre>
      </section>

      <section class="prose" aria-labelledby="mcp-h">
        <h2 id="mcp-h">Remote MCP Server (<code>POST /mcp</code>)</h2>
        <p>Connect AI agents and IDEs directly to the live registry over Streamable HTTP JSON-RPC 2.0 at <code>https://zdr.dev/mcp</code>. Read-only, no authentication required.</p>
        <ul>
          <li><code>list_endpoints</code>: filter by <code>provider</code>, <code>lane</code>, or <code>max_score</code>.</li>
          <li><code>get_endpoint</code>: fetch a full dossier and ledger by <code>id</code>.</li>
          <li><code>search</code>: keyword search across provider, scope, posture, and carve-outs.</li>
          <li><code>get_scale</code>: fetch The ZDR Scale v1.0 levels, flags, and evidence grades.</li>
        </ul>
        <pre class="clause-block"><code>curl -s -X POST https://zdr.dev/mcp \\
  -H "content-type: application/json" \\
  -d '{{"jsonrpc":"2.0","id":1,"method":"tools/list"}}'

curl -s -X POST https://zdr.dev/mcp \\
  -H "content-type: application/json" \\
  -d '{{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{{"name":"get_endpoint","arguments":{{"id":"bedrock-none-mode"}}}}}}'</code></pre>
      </section>

      <section class="prose" aria-labelledby="badges-h">
        <h2 id="badges-h">Embeddable SVG Badges</h2>
        <p>Every endpoint has a live SVG badge at <code>https://zdr.dev/badge/{{id}}.svg</code> displaying its Scale score, flags, evidence grade, and last-verified date.</p>
        <p><img src="/badge/bedrock-none-mode.svg" alt="AWS Bedrock mode:none badge" height="22"> <img src="/badge/openai-api-zdr.svg" alt="OpenAI ZDR badge" height="22"> <img src="/badge/openai-api-default.svg" alt="OpenAI default badge" height="22"></p>
        <pre class="clause-block"><code>[![zdr.dev score](https://zdr.dev/badge/openai-api-zdr.svg)](https://zdr.dev/e/openai-api-zdr)</code></pre>
      </section>

      <section class="prose" aria-labelledby="raw-h">
        <h2 id="raw-h">Bulk feeds</h2>
        <ul>
          <li>Full JSON snapshot: <a href="/registry.json"><code>https://zdr.dev/registry.json</code></a></li>
          <li>LLM index: <a href="/llms.txt"><code>https://zdr.dev/llms.txt</code></a> and <a href="/llms-full.txt"><code>https://zdr.dev/llms-full.txt</code></a></li>
          <li>Policy changelog Atom feed: <a href="/feed.xml"><code>https://zdr.dev/feed.xml</code></a></li>
        </ul>
      </section>
    </article>"""

    title = "zdr.dev API, Remote MCP Server & Live SVG Badges | zdr.dev"
    desc = "Read-only v1 JSON API, remote MCP endpoint (/mcp), and embeddable SVG badges for the zdr.dev AI zero data retention registry."
    canon = f"{SITE_URL}/api"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {
                    "@type": "WebPage",
                    "@id": canon + "#webpage",
                    "url": canon,
                    "name": title,
                    "description": desc,
                    "dateModified": verified,
                    "publisher": {"@id": f"{SITE_URL}/#organization"},
                },
                breadcrumb_ld_fn([
                    ("zdr.dev", f"{SITE_URL}/"),
                    ("API & MCP", canon),
                ]),
            ],
        }, ensure_ascii=False)
        + "</script>\n"
    )
    head = f'  <link rel="canonical" href="{canon}">\n' + ld
    return page_fn(title, body, verified=verified, description=desc, extra_head=head)


FLAG_QUESTIONS = {
    "s": "Safety-flag retention (flag s): Under what exact criteria can a prompt be retained past the ZDR window for safety or abuse review, how long is it kept, and is the customer notified?",
    "f": "Stateful features (flag f): Which API features (Files, Batch, Threads/Responses store, prompt caching, grounding) bypass ZDR by default, and can they be disabled organization-wide?",
    "h": "Human review (flag h): Can vendor staff or contractors inspect prompts or completions under any circumstance, and is there a contractual bar against human review?",
    "r": "Revocability (flag r): Does the provider reserve the right to downgrade or revoke ZDR unilaterally, and will they agree to 30+ days prior written notice before any change?",
    "x": "Subprocessors (flag x): Which downstream model hosts, cloud providers, or observability subprocessors receive plaintext payloads, and do they carry matching ZDR obligations?",
}


def reviewer_kit_index_page(
    data: dict,
    *,
    esc: Callable,
    page_fn: Callable,
    group_providers_fn: Callable,
    provider_slug_fn: Callable,
    fmt_score_fn: Callable,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    groups = group_providers_fn(data)
    items = []
    for prov, eps in groups.items():
        slug = provider_slug_fn(prov)
        best = min(float(e["score"]) for e in eps)
        all_flags = sorted({f for e in eps for f in (e.get("flags") or [])})
        f_txt = ", ".join(all_flags) if all_flags else "none"
        items.append(
            f'          <tr>'
            f'<td><a href="/kit/{esc(slug)}"><strong>{esc(prov)} Reviewer Kit</strong></a></td>'
            f'<td class="mono">{len(eps)}</td>'
            f'<td class="mono">ZDR {esc(fmt_score_fn(best))}</td>'
            f'<td><code>{esc(f_txt)}</code></td>'
            f'</tr>'
        )
    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <span>Reviewer Kits</span>
      </nav>
      <header class="dossier-head">
        <h1 class="site-h1">AI Provider ZDR Reviewer Kits</h1>
        <p class="site-sub">Open security-review checklists, registry-derived exception flags, and contract addendum pointers for {len(groups)} AI providers. All facts visible without signup.</p>
      </header>
      <div class="regtablewrap">
        <table class="regtable">
          <thead><tr><th scope="col">Provider kit</th><th scope="col">Endpoints</th><th scope="col">Best score</th><th scope="col">Active flags</th></tr></thead>
          <tbody>
{chr(10).join(items)}
          </tbody>
        </table>
      </div>
      <p class="notation-line">Run a multi-provider <a href="/check">Self-Serve ZDR Coverage Check</a> · Copy the <a href="/clause">Model Contract Clause</a>.</p>
    </article>"""
    title = "AI Provider ZDR Reviewer Kits | zdr.dev"
    desc = "Free security reviewer kits for AI providers: questions to ask, verified retention exceptions from registry flags, and DPA contract clause pointers."
    canon = f"{SITE_URL}/kit"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {"@type": "WebPage", "@id": canon + "#webpage", "url": canon, "name": title, "description": desc, "dateModified": verified},
                breadcrumb_ld_fn([("zdr.dev", f"{SITE_URL}/"), ("Reviewer Kits", canon)]),
            ],
        }, ensure_ascii=False)
        + "<\/script>\n"
    )
    return page_fn(title, body, verified=verified, description=desc, extra_head=f'  <link rel="canonical" href="{canon}">\n' + ld)


def reviewer_kit_page(
    data: dict,
    provider: str,
    prov_eps: list[dict],
    *,
    esc: Callable,
    page_fn: Callable,
    chip_fn: Callable,
    label_of_fn: Callable,
    provider_slug_fn: Callable,
    lead_inline_js: str,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    slug = provider_slug_fn(provider)
    eps = sorted(prov_eps, key=lambda e: (float(e["score"]), e["id"]))
    active_flags = []
    for f in ["s", "f", "h", "r", "x"]:
        if any(f in (e.get("flags") or []) for e in eps):
            active_flags.append(f)

    ep_rows = []
    carve_blocks = []
    for ep in eps:
        fl = ", ".join(ep.get("flags") or []) or "none"
        ep_rows.append(
            f'          <tr>'
            f'<td><a href="/e/{esc(ep["id"])}"><strong>{esc(label_of_fn(ep))}</strong></a></td>'
            f'<td>{chip_fn(ep)}</td>'
            f'<td><code>{esc(ep.get("lane") or "")}</code></td>'
            f'<td><code>{esc(fl)}</code></td>'
            f'<td>{esc(ep.get("zdr_path") or "")}</td>'
            f'</tr>'
        )
        if ep.get("carve_outs"):
            carve_blocks.append(f'          <li><strong>{esc(label_of_fn(ep))}:</strong> {esc(ep["carve_outs"])}</li>')

    q_items = [
        f"Confirm in writing which exact {provider} organization IDs, API endpoints, models, and regions are covered by ZDR.",
        f"Confirm whether default API traffic (before ZDR activation) retains prompts or completions, and verify how ZDR status is confirmed in API headers or console settings.",
    ]
    for f in active_flags:
        q_items.append(FLAG_QUESTIONS[f])
    q_items.append("Confirm whether customer data is excluded from model training, evaluation, and fine-tuning across both default and ZDR lanes.")

    q_html = "\n".join(f"          <li>{esc(q)}</li>" for q in q_items)
    carve_html = "\n".join(carve_blocks) if carve_blocks else "          <li>No specific carve-outs recorded beyond the universal floor.</li>"

    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <a href="/kit">Reviewer Kits</a>
        <span aria-hidden="true">/</span>
        <a href="/p/{esc(slug)}">{esc(provider)}</a>
      </nav>
      <header class="dossier-head">
        <p class="hero-context">Security &amp; legal reviewer kit</p>
        <h1 class="site-h1">{esc(provider)} ZDR Reviewer Kit</h1>
        <p class="site-sub">Verified endpoints, exception flags, vendor questions, and contract addendum pointers for reviewing {esc(provider)}. Last verified <span class="mono">{esc(verified)}</span>.</p>
      </header>

      <section aria-labelledby="kit-eps-h">
        <h2 id="kit-eps-h">1. Scored {esc(provider)} endpoints</h2>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Endpoint</th><th scope="col">Score</th><th scope="col">Lane</th><th scope="col">Flags</th><th scope="col">ZDR path</th></tr></thead>
            <tbody>
{chr(10).join(ep_rows)}
            </tbody>
          </table>
        </div>
      </section>

      <section class="prose" aria-labelledby="kit-ex-h">
        <h2 id="kit-ex-h">2. Documented exceptions and carve-outs</h2>
        <ul>
{carve_html}
        </ul>
      </section>

      <section class="prose" aria-labelledby="kit-q-h">
        <h2 id="kit-q-h">3. Questions to ask {esc(provider)}</h2>
        <ol>
{q_html}
        </ol>
      </section>

      <section class="prose" aria-labelledby="kit-clause-h">
        <h2 id="kit-clause-h">4. Contract addendum pointer</h2>
        <p>When negotiating a DPA or ZDR addendum with {esc(provider)}, reference <a href="/spec/v1">The ZDR Scale v1.0</a> and adapt the <a href="/clause">Model ZDR Contract Clause</a> (Option A for Contractual ZDR <code>1.0</code>, Option B for Architectural ZDR <code>0.5</code>) with your legal counsel.</p>
      </section>

      <section class="proxy-waitlist" aria-labelledby="kit-email-h">
        <h2 id="kit-email-h">Get updates if {esc(provider)} changes terms (optional)</h2>
        <p>Everything above is open without signup. If you want an updated checklist or a neutral review of your {esc(provider)} agreement, leave your work email below.</p>
        <form class="inline-lead-form" action="/api/lead" method="post" data-success="Received. We will follow up by email.">
          <input type="hidden" name="type" value="reviewer-kit">
          <input type="hidden" name="provider" value="{esc(provider)}">
          <input type="hidden" name="help" value="reviewer-kit">
          <input type="text" name="company_site" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
          <div class="inline-lead-grid">
            <label>Work email <input name="email" type="email" required placeholder="you@company.com" autocomplete="email"></label>
            <label>Decision timeline (optional) <input name="decision" type="text" placeholder="e.g. Q1 2027"></label>
          </div>
          <label>Notes (optional) <textarea name="notes" rows="2" placeholder="Specific models, regions, or DPA questions."></textarea></label>
          <button type="submit" class="btn-primary">Request {esc(provider)} kit follow-up</button>
          <p class="inline-lead-status" role="status" hidden></p>
        </form>
      </section>

      <p class="notation-line">Open <a href="/p/{esc(slug)}">{esc(provider)} provider hub</a> · Run a <a href="/check">multi-provider coverage check</a> · Browse all <a href="/kit">reviewer kits</a>.</p>
    </article>"""

    title = f"{provider} ZDR Reviewer Kit: Questions, Exceptions & DPA Checklist | zdr.dev"
    desc = f"Security and legal reviewer kit for {provider} zero data retention: scored endpoints, documented carve-outs, vendor questions, and contract clause pointers."
    canon = f"{SITE_URL}/kit/{slug}"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {"@type": "WebPage", "@id": canon + "#webpage", "url": canon, "name": title, "description": desc, "dateModified": verified},
                breadcrumb_ld_fn([
                    ("zdr.dev", f"{SITE_URL}/"),
                    ("Reviewer Kits", f"{SITE_URL}/kit"),
                    (provider, canon),
                ]),
            ],
        }, ensure_ascii=False)
        + "<\/script>\n"
    )
    return page_fn(
        title,
        body,
        prefix="../",
        verified=verified,
        script=lead_inline_js,
        description=desc,
        extra_head=f'  <link rel="canonical" href="{canon}">\n' + ld,
    )


def coverage_check_page(
    data: dict,
    *,
    esc: Callable,
    page_fn: Callable,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <span>Coverage Check</span>
      </nav>
      <header class="dossier-head">
        <p class="hero-context">Free · Client-side · Zero data sent</p>
        <h1 class="site-h1">Self-Serve ZDR Coverage Check</h1>
        <p class="site-sub">Select the AI endpoints and features in your stack to build an instant residual-retention gap map from the live zdr.dev registry. Runs locally in your browser.</p>
      </header>

      <section class="check-controls" aria-labelledby="check-step1">
        <h2 id="check-step1">1. Features your application uses</h2>
        <div class="check-features">
          <label><input type="checkbox" class="feat-cb" value="f"> Stateful features (Files, Batch, Threads, server-side storage, prompt caching)</label>
          <label><input type="checkbox" class="feat-cb" value="s"> Regulated / sensitive content where safety-flag retention is unacceptable</label>
          <label><input type="checkbox" class="feat-cb" value="h"> Strict prohibition on human review of prompts or outputs</label>
          <label><input type="checkbox" class="feat-cb" value="x"> Subprocessor / third-party routing review required</label>
        </div>

        <h2 id="check-step2">2. Select endpoints in your stack</h2>
        <input id="check-filter" type="search" placeholder="Filter by provider or endpoint (e.g. openai, bedrock, mistral)..." aria-label="Filter endpoints">
        <div id="check-list" class="check-grid"><p class="dim">Loading registry...</p></div>
      </section>

      <section id="check-results" class="dossier-alternatives" aria-labelledby="check-res-h" hidden>
        <h2 id="check-res-h">Your ZDR Gap Map</h2>
        <p id="check-summary" class="mono"></p>
        <div id="check-table-wrap" class="regtablewrap"></div>
        <div class="hero-actions" style="margin-top:14px">
          <button type="button" id="check-copy" class="btn-primary">Copy plain-text gap summary</button>
          <a class="text-link" href="/contact?intent=review">Request a neutral expert review of this stack</a>
        </div>
        <p id="check-copy-status" class="inline-lead-status" role="status" hidden></p>
      </section>

      <section class="dossier-consult" aria-labelledby="check-cta-h">
        <h2 id="check-cta-h">Need a formal review of your signed agreements?</h2>
        <p>This tool checks published policies. If you need a neutral review of your signed DPAs, enterprise addenda, and feature configurations, talk to a ZDR expert.</p>
        <p><a class="btn-primary" href="/contact?intent=review">Speak to a ZDR expert</a></p>
      </section>
    </article>"""

    check_js = """<script>
(function () {
  var listEl = document.getElementById("check-list");
  var filterEl = document.getElementById("check-filter");
  var resEl = document.getElementById("check-results");
  var sumEl = document.getElementById("check-summary");
  var tblWrap = document.getElementById("check-table-wrap");
  var copyBtn = document.getElementById("check-copy");
  var copySt = document.getElementById("check-copy-status");
  var endpoints = [];
  var selected = new Set();

  function esc(s) {
    return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  }

  function renderList() {
    var q = (filterEl.value || "").trim().toLowerCase();
    var filtered = endpoints.filter(function (e) {
      if (!q) return true;
      return (e.provider + " " + e.id + " " + e.scope + " " + (e.lane || "")).toLowerCase().indexOf(q) !== -1;
    });
    listEl.innerHTML = filtered.map(function (e) {
      var chk = selected.has(e.id) ? " checked" : "";
      return '<label class="check-item">' +
        '<input type="checkbox" data-id="' + esc(e.id) + '"' + chk + '> ' +
        '<span><strong>' + esc(e.provider) + '</strong> · ' + esc(e.scope) +
        ' <code class="mono">ZDR ' + Number(e.score).toFixed(1) + '</code></span></label>';
    }).join("") || '<p class="dim">No matching endpoints.</p>';
    listEl.querySelectorAll("input[data-id]").forEach(function (cb) {
      cb.addEventListener("change", function () {
        if (cb.checked) selected.add(cb.dataset.id); else selected.delete(cb.dataset.id);
        renderResults();
      });
    });
  }

  function activeFeatureFlags() {
    var out = [];
    document.querySelectorAll(".feat-cb:checked").forEach(function (cb) { out.push(cb.value); });
    return out;
  }

  function renderResults() {
    var chosen = endpoints.filter(function (e) { return selected.has(e.id); });
    if (!chosen.length) { resEl.hidden = true; return; }
    resEl.hidden = false;
    var feats = activeFeatureFlags();
    var scores = chosen.map(function (e) { return Number(e.score); });
    var worst = Math.max.apply(null, scores);
    var best = Math.min.apply(null, scores);
    var nonZdr = chosen.filter(function (e) { return Number(e.score) >= 2.0; }).length;
    sumEl.textContent = chosen.length + " selected · worst score ZDR " + worst.toFixed(1) +
      " · best score ZDR " + best.toFixed(1) + " · " + nonZdr + " non-ZDR endpoint(s)";

    var rows = chosen.sort(function (a, b) { return Number(b.score) - Number(a.score); }).map(function (e) {
      var epFlags = e.flags || [];
      var conflicts = feats.filter(function (f) { return epFlags.indexOf(f) !== -1; });
      var status = Number(e.score) >= 2.0 ? "GAP: Not ZDR" : (conflicts.length ? "CHECK: Flag conflict (" + conflicts.join(",") + ")" : "OK (verify org settings)");
      return '<tr>' +
        '<td><a href="/e/' + esc(e.id) + '"><strong>' + esc(e.provider) + '</strong> · ' + esc(e.scope) + '</a></td>' +
        '<td class="mono">ZDR ' + Number(e.score).toFixed(1) + (epFlags.length ? ' (' + esc(epFlags.join(",")) + ')' : '') + ' · ' + esc(e.evidence) + '</td>' +
        '<td><strong>' + esc(status) + '</strong></td>' +
        '<td>' + esc(e.carve_outs || e.default_posture || "") + '</td>' +
      '</tr>';
    }).join("");
    tblWrap.innerHTML = '<table class="regtable"><thead><tr><th>Endpoint</th><th>Score</th><th>Assessment</th><th>Key carve-outs</th></tr></thead><tbody>' + rows + '</tbody></table>';
  }

  copyBtn.addEventListener("click", function () {
    var chosen = endpoints.filter(function (e) { return selected.has(e.id); });
    var lines = ["zdr.dev Self-Serve Coverage Check", sumEl.textContent, ""];
    chosen.forEach(function (e) {
      lines.push("- " + e.provider + " (" + e.id + "): ZDR " + Number(e.score).toFixed(1) + " flags=[" + (e.flags || []).join(",") + "] https://zdr.dev/e/" + e.id);
    });
    navigator.clipboard.writeText(lines.join("\\n")).then(function () {
      copySt.hidden = false; copySt.textContent = "Copied gap summary to clipboard.";
    }).catch(function () {
      copySt.hidden = false; copySt.textContent = "Copy failed in this browser.";
    });
  });

  document.querySelectorAll(".feat-cb").forEach(function (cb) { cb.addEventListener("change", renderResults); });
  filterEl.addEventListener("input", renderList);

  fetch("/registry.json").then(function (r) { return r.json(); }).then(function (d) {
    endpoints = (d.endpoints || []).slice().sort(function (a, b) {
      return (a.provider || "").localeCompare(b.provider || "") || Number(a.score) - Number(b.score);
    });
    renderList();
  }).catch(function () {
    listEl.innerHTML = '<p class="dim">Could not load registry.json.</p>';
  });
})();
<\/script>"""

    title = "Free Self-Serve AI ZDR Coverage Check | zdr.dev"
    desc = "Interactive client-side tool to map residual data retention gaps across your AI providers, endpoints, and features using the live zdr.dev registry."
    canon = f"{SITE_URL}/check"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {"@type": "WebApplication", "@id": canon + "#app", "url": canon, "name": title, "description": desc, "applicationCategory": "SecurityApplication", "operatingSystem": "Any"},
                breadcrumb_ld_fn([("zdr.dev", f"{SITE_URL}/"), ("Coverage Check", canon)]),
            ],
        }, ensure_ascii=False)
        + "<\/script>\n"
    )
    return page_fn(title, body, verified=verified, script=check_js, description=desc, extra_head=f'  <link rel="canonical" href="{canon}">\n' + ld)


def state_of_zdr_page(
    data: dict,
    *,
    esc: Callable,
    page_fn: Callable,
    fmt_score_fn: Callable,
    group_providers_fn: Callable,
    breadcrumb_ld_fn: Callable,
    org_node_fn: Callable,
) -> str:
    verified = data["last_verified"]
    eps = data["endpoints"]
    n = len(eps)
    n_prov = len(group_providers_fn(data))

    score_counts = {}
    for s in data["scores"]:
        score_counts[fmt_score_fn(s["score"])] = 0
    for ep in eps:
        k = fmt_score_fn(ep["score"])
        score_counts[k] = score_counts.get(k, 0) + 1

    flag_counts = {k: 0 for k in data["exception_flags"]}
    for ep in eps:
        for f in (ep.get("flags") or []):
            if f in flag_counts:
                flag_counts[f] += 1

    ev_counts = {k: 0 for k in data["evidence_grades"]}
    for ep in eps:
        ev = ep.get("evidence")
        if ev in ev_counts:
            ev_counts[ev] += 1

    lane_counts: dict[str, int] = {}
    for ep in eps:
        l = ep.get("lane") or "unspecified"
        lane_counts[l] = lane_counts.get(l, 0) + 1

    zdr_count = sum(1 for e in eps if float(e["score"]) <= 1.0)
    non_zdr_count = n - zdr_count

    score_rows = "\n".join(
        f'          <tr><td><code>ZDR {esc(fmt_score_fn(s["score"]))}</code></td>'
        f'<td>{esc(s["name"])}</td>'
        f'<td class="mono">{score_counts[fmt_score_fn(s["score"])]}</td>'
        f'<td class="mono">{(100.0 * score_counts[fmt_score_fn(s["score"])] / n if n else 0):.1f}%</td></tr>'
        for s in data["scores"]
    )
    flag_rows = "\n".join(
        f'          <tr><td><code>{esc(k)}</code></td><td>{esc(v)}</td>'
        f'<td class="mono">{flag_counts[k]}</td>'
        f'<td class="mono">{(100.0 * flag_counts[k] / n if n else 0):.1f}%</td></tr>'
        for k, v in data["exception_flags"].items()
    )
    ev_rows = "\n".join(
        f'          <tr><td><code>{esc(k)}</code></td><td>{esc(v)}</td>'
        f'<td class="mono">{ev_counts[k]}</td>'
        f'<td class="mono">{(100.0 * ev_counts[k] / n if n else 0):.1f}%</td></tr>'
        for k, v in data["evidence_grades"].items()
    )
    lane_rows = "\n".join(
        f'          <tr><td><code>{esc(k)}</code></td><td class="mono">{v}</td>'
        f'<td class="mono">{(100.0 * v / n if n else 0):.1f}%</td></tr>'
        for k, v in sorted(lane_counts.items())
    )

    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <span>State of ZDR</span>
      </nav>
      <header class="dossier-head">
        <p class="hero-context">Live registry statistics · Q4 2026</p>
        <h1 class="site-h1">State of Zero Data Retention (Q4 2026)</h1>
        <p class="site-sub">Empirical snapshot computed directly from {n} verified endpoints across {n_prov} AI providers on zdr.dev. Snapshot date: <span class="mono">{esc(verified)}</span>.</p>
      </header>

      <section class="dossier-alternatives" aria-labelledby="soz-key-h">
        <h2 id="soz-key-h">Headline numbers</h2>
        <ul>
          <li><strong>{n}</strong> verified endpoints across <strong>{n_prov}</strong> providers.</li>
          <li><strong>{zdr_count}</strong> endpoints ({(100.0 * zdr_count / n if n else 0):.1f}%) score <code>ZDR 1.0</code> or better; <strong>{non_zdr_count}</strong> ({(100.0 * non_zdr_count / n if n else 0):.1f}%) retain content by default (<code>2.0</code> to <code>4.0</code>).</li>
          <li><strong>{score_counts.get("0.0", 0)}</strong> endpoints currently earn <code>ZDR 0.0</code> (Sovereign); <strong>{score_counts.get("0.5", 0)}</strong> earn <code>ZDR 0.5</code> (Architectural ZDR).</li>
          <li><strong>{flag_counts.get("f", 0)}</strong> endpoints ({(100.0 * flag_counts.get("f", 0) / n if n else 0):.1f}%) carry stateful-feature carve-outs (<code>f</code>).</li>
        </ul>
      </section>

      <section aria-labelledby="soz-scale-h">
        <h2 id="soz-scale-h">Distribution by ZDR Scale level</h2>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Level</th><th scope="col">Name</th><th scope="col">Endpoints</th><th scope="col">Share</th></tr></thead>
            <tbody>
{score_rows}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="soz-flags-h">
        <h2 id="soz-flags-h">Prevalence of exception flags</h2>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Flag</th><th scope="col">Meaning</th><th scope="col">Endpoints</th><th scope="col">Share</th></tr></thead>
            <tbody>
{flag_rows}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="soz-ev-h">
        <h2 id="soz-ev-h">Distribution by evidence grade and lane</h2>
        <div class="regtablewrap">
          <table class="regtable">
            <thead><tr><th scope="col">Grade</th><th scope="col">Definition</th><th scope="col">Endpoints</th><th scope="col">Share</th></tr></thead>
            <tbody>
{ev_rows}
            </tbody>
          </table>
        </div>
        <div class="regtablewrap" style="margin-top:16px">
          <table class="regtable">
            <thead><tr><th scope="col">Lane</th><th scope="col">Endpoints</th><th scope="col">Share</th></tr></thead>
            <tbody>
{lane_rows}
            </tbody>
          </table>
        </div>
      </section>

      <p class="notation-line">Download raw data via <a href="/registry.json">registry.json</a> or <a href="/api">REST API / MCP</a> · Read <a href="/spec/v1">Spec v1.0</a> · Run a <a href="/check">Coverage Check</a>.</p>
    </article>"""

    title = "State of Zero Data Retention (Q4 2026) | zdr.dev"
    desc = f"Empirical report on AI zero data retention across {n} verified endpoints and {n_prov} providers: distribution by Scale level, exception flags, and evidence grades."
    canon = f"{SITE_URL}/state-of-zdr"
    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                org_node_fn(),
                {"@type": "Report", "@id": canon + "#report", "url": canon, "name": title, "description": desc, "dateModified": verified},
                breadcrumb_ld_fn([("zdr.dev", f"{SITE_URL}/"), ("State of ZDR", canon)]),
            ],
        }, ensure_ascii=False)
        + "<\/script>\n"
    )
    return page_fn(title, body, verified=verified, description=desc, extra_head=f'  <link rel="canonical" href="{canon}">\n' + ld)
