# zdr.dev SEO / AEO / GEO Keyword Map (2026-12-29)

## Research Methodology & Data Sources
- **Google Search Console baseline (owner screenshot, last 3 months to 2026-12-29):** 300 clicks, 18.8K impressions, 1.6% CTR, avg position 8.1. Top queries: `deepseek zdr` (54 clicks / 516 imp), `zdr deepseek` (22 / 142), `zdr` (16 / 2,994), `fireworks zdr` (8 / 510), `deepseek api zdr` (5 / 131).
- **Ahrefs MCP connector:** Attempted `keywords-explorer-overview`, `keywords-explorer-matching-terms`, `site-explorer-organic-keywords`, and `serp-overview`; all returned `MCP error -32001: Insufficient plan`. Per fallback protocol, no volumes are fabricated; unknown monthly volumes are marked `Unknown (Ahrefs plan insufficient)`.
- **Google Autocomplete & Live SERP research (2026-12-29):** Queried Google Autocomplete across 44 ZDR seed patterns and ran live web search SERP checks across head, provider, and comparison queries.

## SERP Competitors & Winning Content Formats
Top non-vendor pages ranking for `zero data retention llm api` and provider ZDR queries:
1. `zeroretentionapi.ai` (router product landing page: "One API key. Zero retention.")
2. `rightnowai.co/blog/zero-data-retention-llm-api-providers` (comparison table: "9 compared - how you get it, what is still kept")
3. `nirmata.com/2026/12/28/what-is-zero-data-retention-zdr-for-llm-apis/` (explainer + carve-outs breakdown)
4. `shakudo.io/zero` (commercial ZDR gateway)
5. `news.littlewolflabs.com/posts/2026-11-23-zero-data-retention-ai-apis-compared` (multi-API comparison)
6. Official provider docs (OpenAI, Anthropic, AWS Bedrock, Azure OpenAI, Google Vertex/Gemini, OpenRouter, Fireworks, DeepSeek).

**Key gap zdr.dev can win:** Competitors publish static one-off blog posts covering 6 to 9 providers or pitch their own proxy. zdr.dev is the only neutral, daily-verified public registry grading 37 endpoints across 22 providers with exact score notation, exception flags, evidence grades, and primary-source ledgers.

## Priority Keyword Map

| Keyword | Volume / Signal | KD | Intent | Target Page on zdr.dev | Current Status |
|---|---|---|---|---|---|
| `zdr` | GSC: 2,994 imp / 16 clicks (3mo); Autocomplete: `zdr`, `zdr meaning` | Unknown (Ahrefs plan insufficient) | Informational / Head | `/what-is-zdr.html` (plus `/zero-data-retention.html` canonical/redirect) | Weak CTR (0.53%); previously redirected to essay `why.html` |
| `zero data retention` | Autocomplete #1 head term; `zero data retention meaning`, `zero data retention (zdr)` | Unknown | Informational / Pillar | `/what-is-zdr.html` | No dedicated pillar page; only philosophical essay `why.html` |
| `zero data retention ai` / `zdr ai` | Autocomplete: `zdr ai`, `zdr ai meaning`, `zdr ai models`, `zdr ai providers`, `zdr ai api` | Unknown | Informational / Commercial | `/what-is-zdr.html` & `/rankings.html` | Missing direct answer-first pillar & FAQ |
| `zero data retention llm` / `zero data retention llm api` | Autocomplete: `zdr llm providers`, `zero data retention llm api` | Unknown | Commercial / Comparison | `/what-is-zdr.html` & `/rankings.html` | Outranked by 6-9 provider blog posts |
| `deepseek zdr` / `zdr deepseek` / `deepseek api zdr` | GSC: 81 clicks / 789 imp combined; Autocomplete: `deepseek zdr agreement`, `deepseek data retention policy`, `does deepseek store prompts` | Unknown | Informational / Verification | `/e/deepseek-api-firstparty.html` & `/p/deepseek.html` | Ranking well; upgrade title/meta & add provider hub |
| `fireworks zdr` / `fireworks ai zero data retention` | GSC: 8 clicks / 510 imp (1.57% CTR); Autocomplete: `fireworks zdr`, `fireworks ai zdr` | Unknown | Informational / Verification | `/e/fireworks-open-models.html` & `/p/fireworks-ai.html` | High impressions, low CTR due to truncated generic title |
| `openai zero data retention` / `openai zdr` | Autocomplete: `openai zero data retention policy`, `agreement`, `api`, `endpoints`, `enterprise`, `does openai store api data` | Unknown | Commercial / Verification | `/p/openai.html`, `/e/openai-api-zdr.html`, `/e/openai-api-default.html` | Split across 2 endpoints; no provider hub |
| `anthropic zero data retention` / `claude zero data retention` | Autocomplete: `claude zero data retention agreement`, `policy`, `api`, `zdr`, `enterprise`, `fable`, `cost`, `request` | Unknown | Commercial / Verification | `/p/anthropic.html`, `/e/anthropic-api-zdr-noncovered.html`, `/e/anthropic-covered-models.html`, `/e/anthropic-api-default.html` | Split across 3 endpoints; no provider hub |
| `openrouter zdr` / `openrouter zero data retention` | Autocomplete: `openrouter zdr models`, `providers`, `setting`, `policy`, `endpoints`, `list`, `openrouter zdr deepseek` | Unknown | Commercial / Verification | `/p/openrouter.html`, `/e/openrouter-zdr-only.html`, `/e/openrouter-zdr.html`, `/e/openrouter-default.html` | Split across 3 endpoints; no provider hub |
| `aws bedrock zero data retention` / `aws bedrock claude zero data retention` | Autocomplete: `aws bedrock zero data retention`, `aws bedrock claude zero data retention` | Unknown | Commercial / Verification | `/p/aws.html`, `/e/bedrock-none-mode.html` | Generic title; no provider hub |
| `azure openai data retention` / `azure openai zero data retention` | Autocomplete: `azure openai data retention policy`, `30 days`, `zero data retention`, `microsoft azure openai zero data retention` | Unknown | Commercial / Verification | `/p/microsoft.html`, `/e/azure-openai-foundry.html` | Generic title; no provider hub |
| `vertex ai zero data retention` / `gemini api data retention` | Autocomplete: `google vertex ai zero data retention`, `gemini api data retention policy`, `gemini api zero data retention` | Unknown | Commercial / Verification | `/p/google.html`, `/e/vertex-geap.html`, `/e/gemini-api-paid.html` | Split across 2 endpoints; no provider hub |
| `mistral zero data retention` | Autocomplete: `mistral zero data retention api`, `mistral ocr zero data retention` | Unknown | Commercial / Verification | `/p/mistral.html`, `/e/mistral-zdr.html`, `/e/mistral-default.html` | Split across 2 endpoints; no provider hub |
| `together ai zdr` / `together ai zero data retention` | Autocomplete: `together ai zdr`, `together ai zero data retention` | Unknown | Verification | `/p/together-ai.html`, `/e/together-zdr.html`, `/e/together-default.html` | Split across 2 endpoints; no provider hub |
| `groq zdr` / `groq zero data retention` | Autocomplete: `groq zdr`, `groq zero data retention` | Unknown | Verification | `/p/groq.html`, `/e/groq-zdr.html`, `/e/groq-default.html` | Split across 2 endpoints; no provider hub |
| `xai zdr` / `xai api zdr` | Autocomplete: `xai zdr`, `xai api zdr`, `xai zero data retention` | Unknown | Verification | `/p/xai.html`, `/e/xai-zdr.html`, `/e/xai-default.html` | Split across 2 endpoints; no provider hub |
| `kimi data retention` / `kimi zero data retention` | Autocomplete: `kimi data retention policy`, `kimi zero data retention`, `kimi k3 zero data retention` | Unknown | Verification | `/p/moonshot.html`, `/e/moonshot-kimi-api.html` | Generic title; no provider hub |
| `qwen zero data retention` / `alibaba model studio data retention` | Autocomplete: `qwen data retention`, `qwen zero data retention`, `qwen cloud data retention` | Unknown | Verification | `/p/alibaba.html`, `/e/alibaba-qwen-model-studio-zdr.html`, `/e/alibaba-qwen-model-studio.html` | New Dec 28 endpoints; no provider hub |
| `cerebras zero data retention` / `cohere zero data retention` / `perplexity api zero data retention` | Autocomplete confirmed for all 3 | Unknown | Verification | `/p/cerebras.html`, `/p/cohere.html`, `/p/perplexity.html` + endpoint pages | Generic titles; no provider hubs |
| `cloudflare workers ai data retention` / `replicate data retention` / `hugging face data retention` / `nvidia nim data retention` / `z ai zero data retention` | Autocomplete confirmed for all 5 | Unknown | Verification | `/p/<provider>.html` + endpoint pages | Generic titles; no provider hubs |
| `openai vs anthropic zero data retention` | High commercial comparison intent (both in top autocomplete suggestions for `zero data retention`) | Unknown | Comparison | `/compare/openai-vs-anthropic-zdr.html` | Missing |
| `aws bedrock vs azure openai` / `bedrock vs vertex vs azure data retention` | Autocomplete: `aws bedrock vs azure openai`, `aws bedrock vs google vertex vs azure openai` | Unknown | Comparison | `/compare/bedrock-vs-azure-vs-vertex-zdr.html` | Missing |
| `hipaa compliant llm api` / `ai data retention policy changes` | Autocomplete: `hipaa compliant llm api`; daily-watch differentiator | Unknown | Informational / Freshness | `/what-is-zdr.html`, `/changelog.html`, `/feed.xml` | No public changelog or RSS/Atom feed |

## Ship Plan Derived From This Map
1. **Answer-first endpoint titles, meta descriptions, and H1/intro** across all 37 endpoint pages (`/e/<id>.html`).
2. **Pillar page `/what-is-zdr.html`** (with `/zero-data-retention.html` pointing to it, linked sitewide in nav and every endpoint page) targeting `zdr`, `zero data retention`, `zero data retention ai`, `zero data retention llm api`, and `hipaa compliant llm api` questions, with live ranked table from `registry.json` and rich FAQ.
3. **22 Provider Hub pages (`/p/<slug>.html`)** aggregating every provider's endpoints with answer-first summary, score comparison across lanes (ZDR vs default), carve-outs, alert signup, and FAQ.
4. **2 Data-backed Comparison pages (`/compare/openai-vs-anthropic-zdr.html` and `/compare/bedrock-vs-azure-vs-vertex-zdr.html`)** strictly built from `registry.json`.
5. **Public Changelog (`/changelog.html`) + Atom/RSS feed (`/feed.xml`)** built automatically from `registry.json` ledgers, newest first.
6. **Structured Data & AI Crawler readiness:** `FAQPage`, `Dataset`, `BreadcrumbList`, `Organization`, `dateModified`; updated `sitemap.xml` with `<lastmod>`; `robots.txt` explicitly allowing `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `Applebot-Extended`; expanded `llms.txt` + `llms-full.txt`.
7. **Neutral Lead & Alert CTAs:** Inline policy-change alert form posting to existing `/api/subscribe` on endpoint, provider, pillar, and changelog pages, plus "Request a provider review / vendor assessment" CTA linking to `/contact.html` (which posts to `/api/lead` -> KV + email to `pch@agi.security`).
