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
