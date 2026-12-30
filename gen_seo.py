"""SEO, AEO, GEO, provider hubs, comparisons, changelog, and alert CTAs for zdr.dev.

Imported by generate.py so every daily watch regeneration preserves all SEO/AEO pages,
structured data, feeds, and lead capture CTAs automatically.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape


SITE_URL = "https://zdr.dev"

PROVIDER_SLUGS = {
    "AWS": "aws",
    "Alibaba": "alibaba",
    "Anthropic": "anthropic",
    "Cerebras": "cerebras",
    "Cloudflare": "cloudflare",
    "Cohere": "cohere",
    "DeepSeek": "deepseek",
    "Fireworks AI": "fireworks-ai",
    "Google": "google",
    "Groq": "groq",
    "Hugging Face": "huggingface",
    "Meta": "meta",
    "Microsoft": "microsoft",
    "MiniMax": "minimax",
    "Mistral": "mistral",
    "Moonshot": "moonshot",
    "NVIDIA": "nvidia",
    "Nodecode": "nodecode",
    "OpenAI": "openai",
    "OpenRouter": "openrouter",
    "Perplexity": "perplexity",
    "Replicate": "replicate",
    "Together AI": "together-ai",
    "Z.AI": "z-ai",
    "xAI": "xai",
}

# Short, search-friendly names for answer-first endpoint titles (target <= 65 chars).
SHORT_ENDPOINT_NAMES = {
    "openai-api-default": "OpenAI API default",
    "openai-api-zdr": "OpenAI API ZDR",
    "anthropic-api-default": "Anthropic Claude API default",
    "anthropic-api-zdr-noncovered": "Anthropic Claude ZDR",
    "anthropic-covered-models": "Anthropic covered models",
    "gemini-api-paid": "Google Gemini API",
    "vertex-geap": "Google Vertex AI",
    "azure-openai-foundry": "Azure OpenAI",
    "bedrock-none-mode": "AWS Bedrock",
    "mistral-zdr": "Mistral ZDR",
    "mistral-default": "Mistral API default",
    "xai-zdr": "xAI Grok ZDR",
    "xai-default": "xAI Grok API default",
    "groq-zdr": "Groq ZDR",
    "groq-default": "Groq API default",
    "together-default": "Together AI default",
    "together-zdr": "Together AI ZDR",
    "fireworks-open-models": "Fireworks AI",
    "cerebras": "Cerebras API",
    "meta-model-api": "Meta Llama API",
    "deepseek-api-firstparty": "DeepSeek API",
    "openrouter-default": "OpenRouter default",
    "openrouter-zdr": "OpenRouter ZDR toggle",
    "openrouter-zdr-only": "OpenRouter ZDR-only",
    "moonshot-kimi-api": "Moonshot Kimi API",
    "alibaba-qwen-model-studio": "Alibaba Qwen default",
    "alibaba-qwen-model-studio-zdr": "Alibaba Qwen ZDR",
    "z-ai-api": "Z.AI API",
    "nvidia-api-catalog": "NVIDIA NIM API",
    "cohere-saas-default": "Cohere API default",
    "cohere-zdr": "Cohere ZDR",
    "perplexity-api": "Perplexity API",
    "minimax-api": "MiniMax API",
    "huggingface-inference-router": "Hugging Face Router",
    "cloudflare-workers-ai": "Cloudflare Workers AI",
    "replicate-api": "Replicate API",
    "nodecode-cyber-v1": "Nodecode API",
}

# Answer-first custom titles, meta descriptions, and H1s for high-impression priority pages.
# Facts are strictly grounded in registry.json.
PRIORITY_ENDPOINT_SNIPPETS = {
    "mistral-zdr": {
        "title": "Does Mistral offer ZDR? Yes, on request (Score 1.0) | zdr.dev",
        "description": (
            "Yes, on request for pay-as-you-go accounts with discretionary approval. "
            "Mistral ZDR scores ZDR 1.0 (f) B for stateless API endpoints; Agents, Batch, Files, and Labs excluded."
        ),
        "h1": "Does Mistral offer ZDR? Yes, on request for stateless API endpoints",
    },
    "mistral-default": {
        "title": "Does Mistral API have ZDR by default? No, 30d logs (2.0) | zdr.dev",
        "description": (
            "No by default. Mistral first-party API keeps 30-day rolling abuse logs in the EU "
            "(ZDR 2.0 (f) B). Contractual ZDR (1.0) requires pay-as-you-go approval."
        ),
        "h1": "Does Mistral API have ZDR by default? No, 30-day rolling abuse logs",
    },
    "fireworks-open-models": {
        "title": "Does Fireworks AI have ZDR? Yes, by default (Score 0.5) | zdr.dev",
        "description": (
            "Yes, by default for open models. Fireworks AI scores ZDR 0.5 (f) B: volatile memory only, "
            "with admin ZDR policy enforcement. Excludes Batch API and Responses store=true."
        ),
        "h1": "Does Fireworks AI have ZDR? Yes, by default for open models",
    },
    "vertex-geap": {
        "title": "Does Google Vertex AI have ZDR? Yes, cache off (1.0) | zdr.dev",
        "description": (
            "Yes, for non-frontier models on a Google Cloud Master Agreement with 24h caching disabled "
            "(ZDR 1.0 (s,f,r) B). Excludes frontier models and partner-gated models."
        ),
        "h1": "Does Google Vertex AI have ZDR? Yes, on Master Agreement with cache off",
    },
    "gemini-api-paid": {
        "title": "Does Google Gemini API have ZDR? No, 55d logs (2.0) | zdr.dev",
        "description": (
            "No on Gemini Developer API paid tier (ZDR 2.0 (f,h) B): up to 55-day abuse and developer logs, "
            "30-day search grounding. Google directs ZDR workloads to Vertex AI."
        ),
        "h1": "Does Google Gemini API have ZDR? No, paid tier retains logs up to 55 days",
    },
    "bedrock-none-mode": {
        "title": "Does AWS Bedrock have ZDR? Yes, mode:none (0.5) | zdr.dev",
        "description": (
            "Yes, architectural ZDR (0.5 A) with data_retention_mode:none for non-covered models: "
            "zero operator access, SCP-enforceable. Covered frontier models need separate ZDR approval."
        ),
        "h1": "Does AWS Bedrock have ZDR? Yes, with data_retention_mode:none",
    },
    "azure-openai-foundry": {
        "title": "Does Azure OpenAI / Foundry have ZDR? Yes, via MAM (1.0) | zdr.dev",
        "description": (
            "Yes, via Modified Abuse Monitoring (Limited Access approval, ContentLogging:false) "
            "for pre-2027-01-15 models (ZDR 1.0 (s,f,h,r) B). Automated review continues."
        ),
        "h1": "Does Azure OpenAI / Foundry have ZDR? Yes, via Modified Abuse Monitoring",
    },
}

PRIORITY_HUB_SNIPPETS = {
    "Mistral": {
        "title": "Does Mistral have ZDR? Yes on request (1.0) vs default (2.0) | zdr.dev",
        "description": (
            "Yes, Mistral offers contractual ZDR (1.0) on request for approved pay-as-you-go stateless "
            "endpoints. Default API keeps 30-day rolling EU abuse logs (2.0)."
        ),
        "h1": "Does Mistral have ZDR? Yes on request (1.0), no by default (2.0)",
    },
    "Fireworks AI": {
        "title": "Does Fireworks AI have ZDR? Yes, by default (0.5) | zdr.dev",
        "description": (
            "Yes, Fireworks AI offers architectural ZDR (0.5) by default for open models in volatile "
            "memory only. Batch API and Responses store=true are excluded."
        ),
        "h1": "Does Fireworks AI have ZDR? Yes, by default for open models (0.5)",
    },
    "Google": {
        "title": "Does Google have ZDR? Vertex AI yes (1.0), Gemini no (2.0) | zdr.dev",
        "description": (
            "Vertex AI offers contractual ZDR (1.0) for non-frontier models on a Master Agreement with "
            "cache off. Gemini Developer API paid tier has no ZDR (2.0, up to 55d logs)."
        ),
        "h1": "Does Google have ZDR? Vertex AI yes (1.0), Gemini API no (2.0)",
    },
    "AWS": {
        "title": "Does AWS Bedrock have ZDR? Yes, mode:none (Score 0.5) | zdr.dev",
        "description": (
            "Yes, Amazon Bedrock scores ZDR 0.5 A under data_retention_mode:none for non-covered "
            "models: no durable storage and no model-provider sharing. SCP-enforceable."
        ),
        "h1": "Does AWS Bedrock have ZDR? Yes, architectural ZDR under mode:none (0.5)",
    },
    "Microsoft": {
        "title": "Does Microsoft Azure Foundry have ZDR? Yes, via MAM (1.0) | zdr.dev",
        "description": (
            "Yes, Azure OpenAI / Foundry offers contractual ZDR (1.0) via Modified Abuse Monitoring "
            "(Limited Access, ContentLogging:false) for models made available before Jan 15, 2027."
        ),
        "h1": "Does Microsoft Azure Foundry have ZDR? Yes, via Modified Abuse Monitoring (1.0)",
    },
}

COMPARISONS = [
    {
        "slug": "enterprise-clouds-zdr",
        "title": "Enterprise Cloud AI ZDR Compared: AWS vs Google vs Azure vs Oracle vs IBM | zdr.dev",
        "h1": "Enterprise cloud AI zero data retention (ZDR) compared",
        "description": (
            "Compare ZDR across major cloud AI platforms: AWS Bedrock, Google Vertex AI, "
            "Microsoft Azure Foundry, Oracle OCI Generative AI, IBM watsonx.ai, Databricks, and Snowflake."
        ),
        "intro": (
            "Enterprise cloud platforms differ sharply on whether zero data retention is architectural "
            "by default (0.5), contractual with approval or configuration (1.0), or no-training only (3.0). "
            "This table compares each cloud endpoint graded in the zdr.dev registry."
        ),
        "providers": ["AWS", "Google", "Microsoft", "Oracle", "IBM", "Databricks", "Snowflake"],
        "endpoint_ids": [
            "bedrock-none-mode",
            "oracle-oci-genai-dedicated",
            "oracle-oci-genai-ondemand",
            "ibm-watsonx-ai",
            "vertex-geap",
            "azure-openai-foundry",
            "databricks-ai-assistive-zdr",
            "snowflake-cortex-ai",
        ],
    },
    {
        "slug": "voice-speech-apis-zdr",
        "title": "Voice & Speech AI APIs ZDR Compared: Google STT, Speechmatics, Gladia, ElevenLabs | zdr.dev",
        "h1": "Voice and speech AI APIs zero data retention (ZDR) compared",
        "description": (
            "Compare zero data retention (ZDR) across speech-to-text and voice AI APIs: OpenAI Whisper, "
            "Google Cloud STT, Speechmatics, Gladia, ElevenLabs, Cartesia, Rev AI, Deepgram, and AssemblyAI."
        ),
        "intro": (
            "Audio and transcription APIs split sharply between in-memory streaming/sync endpoints "
            "(ZDR 0.5) and asynchronous batch endpoints that store audio and transcripts for days or "
            "up to a year. Compare verified voice and speech endpoints below."
        ),
        "providers": ["OpenAI", "Google", "Speechmatics", "Gladia", "ElevenLabs", "Cartesia", "Rev AI", "Deepgram", "AssemblyAI"],
        "endpoint_ids": [
            "openai-whisper-transcriptions",
            "google-cloud-stt-sync-streaming",
            "speechmatics-realtime",
            "cartesia-enterprise-zdr",
            "elevenlabs-zrm-enterprise",
            "gladia-enterprise-zdr",
            "google-cloud-stt-async",
            "speechmatics-batch",
            "rev-ai-async-api",
            "elevenlabs-api-default",
            "gladia-api-standard",
            "deepgram-llm-think-fast",
            "assemblyai-api-default",
        ],
    },
    {
        "slug": "ai-gateways-zdr",
        "title": "AI Gateways ZDR Compared: OpenRouter vs Vercel vs Cloudflare vs Portkey | zdr.dev",
        "h1": "AI gateways zero data retention (ZDR) compared",
        "description": (
            "Side-by-side ZDR comparison of OpenRouter, Vercel AI Gateway, Cloudflare AI Gateway, "
            "and Portkey: audited ZDR routing, log toggles, hybrid VPC, and upstream retention."
        ),
        "intro": (
            "AI gateways sit in front of upstream model providers, so residual retention depends on "
            "both gateway logging and whether the gateway enforces ZDR-only upstream routing. "
            "Scores below compare each gateway lane in the zdr.dev registry."
        ),
        "providers": ["OpenRouter", "Vercel", "Cloudflare", "Portkey"],
        "endpoint_ids": [
            "vercel-ai-gateway-audited-zdr",
            "openrouter-zdr-only",
            "vercel-ai-gateway-zdr",
            "cloudflare-ai-gateway-logs-off",
            "portkey-hybrid-vpc",
            "cloudflare-ai-gateway-default",
            "portkey-saas-enterprise",
            "openrouter-zdr",
            "openrouter-default",
        ],
    },
    {
        "slug": "ai-coding-tools-zdr",
        "title": "AI Coding Tools ZDR Compared: Cursor vs GitHub Copilot vs Claude Code | zdr.dev",
        "h1": "AI coding tools zero data retention (ZDR) compared",
        "description": (
            "Compare zero data retention (ZDR) for AI coding tools: Cursor Privacy Mode, "
            "GitHub Copilot Business/Enterprise, and Claude Code Enterprise ZDR."
        ),
        "intro": (
            "Coding assistants send repository snippets, diffs, and prompts to upstream model APIs. "
            "All three endpoints below reach contractual ZDR (1.0) when configured on their enterprise "
            "or privacy-mode lanes, with different scope and subprocessor carve-outs."
        ),
        "providers": ["Cursor", "GitHub", "Anthropic", "Google", "Sourcegraph", "AWS", "Cognition"],
        "endpoint_ids": [
            "claude-code-enterprise-zdr",
            "cursor-privacy-mode",
            "github-copilot-business-enterprise",
            "google-gemini-code-assist",
            "sourcegraph-cody-enterprise",
            "aws-amazon-q-developer-pro",
            "cognition-devin-default",
        ],
    },
    {
        "slug": "deepseek-qwen-kimi-zdr-hosts",
        "title": "DeepSeek, Qwen, Kimi & GLM ZDR: First-Party API vs ZDR Hosts | zdr.dev",
        "h1": "DeepSeek, Qwen, Kimi, GLM, and MiniMax: first-party APIs vs ZDR hosts",
        "description": (
            "First-party DeepSeek, Moonshot Kimi, MiniMax, and Z.AI APIs do not offer default ZDR "
            "(scores 3.0 to 4.0). Compare verified ZDR open-weights hosts scoring 0.5 to 1.0."
        ),
        "intro": (
            "Open-weights models such as DeepSeek, Qwen, Kimi, GLM, and MiniMax can be called either "
            "through first-party APIs (most scoring 2.0 to 4.0) or through third-party ZDR inference "
            "hosts and clouds scoring 0.5 to 1.0. Because zdr.dev grades endpoints rather than model "
            "families, switching host changes the retention posture."
        ),
        "providers": ["DeepSeek", "Alibaba", "Moonshot", "Z.AI", "MiniMax", "AWS", "Fireworks AI", "Baseten", "Together AI"],
        "endpoint_ids": [
            "bedrock-none-mode",
            "fireworks-open-models",
            "baseten-model-apis",
            "deepinfra-open-models",
            "together-zdr",
            "alibaba-qwen-model-studio-zdr",
            "alibaba-qwen-model-studio",
            "z-ai-api",
            "deepseek-api-firstparty",
            "moonshot-kimi-api",
            "minimax-api",
        ],
    },
    {
        "slug": "openai-vs-anthropic-zdr",
        "title": "OpenAI vs Anthropic ZDR: Zero Data Retention Compared | zdr.dev",
        "h1": "OpenAI vs Anthropic zero data retention (ZDR) compared",
        "description": (
            "Side-by-side comparison of OpenAI and Anthropic Claude zero data retention (ZDR) "
            "endpoints: scores, 30-day defaults, covered models, carve-outs, and evidence."
        ),
        "intro": (
            "Both OpenAI and Anthropic offer contractual Zero Data Retention (ZDR) at score 1.0, "
            "while their default paid API tiers sit at score 2.0 with bounded retention windows. "
            "On zdr.dev, scores apply to individual endpoints rather than companies, because "
            "covered models, safety reviews, and stateful features change what is retained."
        ),
        "providers": ["OpenAI", "Anthropic"],
        "endpoint_ids": [
            "openai-api-zdr",
            "openai-api-default",
            "anthropic-api-zdr-noncovered",
            "anthropic-covered-models",
            "anthropic-api-default",
        ],
    },
    {
        "slug": "bedrock-vs-azure-vs-vertex-zdr",
        "title": "AWS Bedrock vs Azure OpenAI vs Vertex AI ZDR Compared | zdr.dev",
        "h1": "AWS Bedrock vs Azure OpenAI vs Google Vertex AI ZDR compared",
        "description": (
            "Compare zero data retention (ZDR) on AWS Bedrock (0.5), Azure OpenAI (1.0), and "
            "Google Vertex AI (1.0): abuse monitoring opt-outs, carve-outs, and verified sources."
        ),
        "intro": (
            "Enterprise teams evaluating hyperscaler LLM platforms often compare AWS Bedrock, "
            "Microsoft Azure OpenAI, and Google Cloud Vertex AI. All three separate enterprise "
            "inference from consumer model training, yet their default logging, abuse monitoring, "
            "and approval requirements differ at the endpoint level."
        ),
        "providers": ["AWS", "Microsoft", "Google"],
        "endpoint_ids": [
            "bedrock-none-mode",
            "azure-openai-foundry",
            "vertex-geap",
            "gemini-api-paid",
        ],
    },
]


SUBSCRIBE_JS = """<script>
(function () {
  var forms = document.querySelectorAll(".alert-form");
  if (!forms.length) return;
  forms.forEach(function (form) {
    var status = form.querySelector(".alert-status");
    var btn = form.querySelector('button[type="submit"]');
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var emailInput = form.querySelector('input[name="email"]');
      var epInput = form.querySelector('input[name="endpoint"]');
      var hpInput = form.querySelector('input[name="company_site"]');
      var email = emailInput ? emailInput.value.trim() : "";
      if (!email) return;
      if (btn) btn.disabled = true;
      if (status) {
        status.hidden = false;
        status.textContent = "Saving alert subscription...";
      }
      fetch("/api/subscribe", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          email: email,
          endpoint: epInput ? epInput.value : "all",
          company_site: hpInput ? hpInput.value : ""
        })
      }).then(function (res) {
        if (res.ok) {
          if (status) status.textContent = "Subscribed. We will email you when this retention record changes.";
          if (emailInput) emailInput.value = "";
        } else if (res.status === 429) {
          if (status) status.textContent = "Too many requests from this network. Please try again in an hour.";
        } else {
          if (status) status.textContent = "Please enter a valid email address and try again.";
        }
      }).catch(function () {
        if (status) status.textContent = "Could not reach the alert service. Email expert@zdr.dev to subscribe.";
      }).finally(function () {
        if (btn) btn.disabled = false;
      });
    });
  });
})();
</script>
"""


def provider_slug(provider: str) -> str:
    if provider in PROVIDER_SLUGS:
        return PROVIDER_SLUGS[provider]
    slug = re.sub(r"[^a-z0-9]+", "-", provider.lower()).strip("-")
    return slug or "provider"


def short_date(iso_date: str) -> str:
    try:
        dt = datetime.strptime(iso_date[:10], "%Y-%m-%d")
        return dt.strftime("%b ") + str(dt.day)
    except Exception:
        return iso_date


def full_date(iso_date: str) -> str:
    try:
        dt = datetime.strptime(iso_date[:10], "%Y-%m-%d")
        return dt.strftime("%b ") + f"{dt.day}, {dt.year}"
    except Exception:
        return iso_date


def latest_date_for_ep(ep: dict, default_verified: str) -> str:
    dates = [ep.get("last_verified") or default_verified]
    for row in ep.get("ledger") or []:
        if row.get("date"):
            dates.append(str(row["date"]))
    return max(dates)


def score_answer_word(score: float) -> str:
    s = float(score)
    if s <= 0.5:
        return "Yes (Architectural ZDR)"
    if s <= 1.0:
        return "Yes (Contractual ZDR)"
    if s <= 2.0:
        return "No (Bounded retention)"
    if s <= 3.0:
        return "No (No-training only)"
    return "No (Open intake)"


def trim_meta(text: str, limit: int = 158) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= limit:
        return clean
    cut = clean[: limit - 1].rsplit(" ", 1)[0].rstrip(".,;:")
    return cut + "."


def endpoint_seo(ep: dict, data: dict, *, notation_fn, fmt_score_fn, summary_fn) -> dict:
    """Return answer-first title (<=65 chars target), description (~155 chars), H1, and FAQs."""
    ep_id = ep["id"]
    short_name = SHORT_ENDPOINT_NAMES.get(ep_id, f"{ep['provider']} {ep['scope']}")
    score_num = float(ep["score"])
    score_str = fmt_score_fn(score_num)
    verified = latest_date_for_ep(ep, data["last_verified"])
    ver_short = short_date(verified)
    ver_full = full_date(verified)
    summary = summary_fn(ep)
    note = notation_fn(ep)

    has_zdr_word = "zdr" in short_name.lower()
    if has_zdr_word:
        cand = f"{short_name}: Score {score_str} ({ver_short}) | zdr.dev"
        short_cand = f"{short_name}: Score {score_str} | zdr.dev"
    elif score_num <= 0.5:
        cand = f"Does {short_name} have ZDR? Score {score_str} ({ver_short}) | zdr.dev"
        short_cand = f"Does {short_name} have ZDR? Score {score_str} | zdr.dev"
    elif score_num <= 1.0:
        cand = f"Does {short_name} have ZDR? Score {score_str} ({ver_short}) | zdr.dev"
        short_cand = f"{short_name} ZDR: Score {score_str} | zdr.dev"
    elif score_num >= 4.0:
        cand = f"Does {short_name} have ZDR? No, Score {score_str} | zdr.dev"
        short_cand = f"{short_name} ZDR? No ({score_str}) | zdr.dev"
    else:
        cand = f"Does {short_name} have ZDR? Score {score_str} | zdr.dev"
        short_cand = f"{short_name} ZDR: Score {score_str} | zdr.dev"

    title = cand if len(cand) <= 65 else short_cand
    if len(title) > 65:
        title = f"{short_name} ({score_str}) | zdr.dev" if has_zdr_word else f"{short_name} ZDR ({score_str}) | zdr.dev"

    answer_lead = score_answer_word(score_num)
    desc_raw = f"{answer_lead}. {short_name} scores {note}. {summary} Verified {ver_full}."
    desc = trim_meta(desc_raw, 158)

    h1 = (
        f"{short_name}: zero data retention terms and score"
        if has_zdr_word
        else f"Does {short_name} have zero data retention (ZDR)?"
    )
    carve = ep.get("carve_outs") or "No additional carve-outs are recorded on this assessment."
    zdr_path = ep.get("zdr_path") or "No separate approval or setup path is recorded for this lane."

    faqs = [
        (
            f"Does {short_name} offer zero data retention (ZDR)?",
            f"{answer_lead}. On zdr.dev, {short_name} ({ep['scope']}) is graded {note} as of {ver_full}. {summary}",
        ),
        (
            f"What data or exceptions still apply on {short_name}?",
            f"{carve}",
        ),
        (
            f"How do you enable or qualify for ZDR on {short_name}?",
            f"{zdr_path}",
        ),
    ]
    override = PRIORITY_ENDPOINT_SNIPPETS.get(ep_id)
    if override:
        title = override["title"]
        desc = trim_meta(override["description"], 158)
        h1 = override["h1"]
    return {
        "title": title,
        "description": desc,
        "h1": h1,
        "short_name": short_name,
        "verified": verified,
        "faqs": faqs,
    }


def org_node() -> dict:
    return {
        "@type": "Organization",
        "@id": f"{SITE_URL}/#organization",
        "name": "zdr.dev",
        "url": f"{SITE_URL}/",
        "email": "expert@zdr.dev",
        "description": (
            "Independent public registry scoring residual third-party data retention "
            "per AI endpoint (model x platform x feature)."
        ),
    }


def breadcrumb_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": name,
                "item": url,
            }
            for idx, (name, url) in enumerate(items, 1)
        ],
    }


def faq_ld(faqs: list[tuple[str, str]]) -> dict:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }


def dataset_ld(data: dict) -> dict:
    verified = data.get("last_verified", "2026-12-29")
    return {
        "@type": "Dataset",
        "@id": f"{SITE_URL}/#dataset",
        "name": "zdr.dev AI Zero Data Retention Registry",
        "description": (
            f"Machine-readable registry of {len(data.get('endpoints') or [])} graded AI endpoints "
            "scored on the ZDR Scale (4.0 open intake down to 0.0 sovereign), with exception flags, "
            "evidence grades, primary-source citations, and policy-change ledgers."
        ),
        "url": f"{SITE_URL}/registry",
        "dateModified": verified,
        "creator": {"@id": f"{SITE_URL}/#organization"},
        "distribution": [
            {
                "@type": "DataDownload",
                "encodingFormat": "application/json",
                "contentUrl": f"{SITE_URL}/registry.json",
            }
        ],
    }


def ld_script(graph: list[dict]) -> str:
    payload = {"@context": "https://schema.org", "@graph": graph}
    return (
        '  <script type="application/ld+json">'
        + json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
        + "</script>\n"
    )


def alert_box_html(
    esc,
    *,
    endpoint_key: str,
    subject_label: str,
    lead_href: str,
    lead_label: str = "Request a provider review",
) -> str:
    fid = re.sub(r"[^a-z0-9]+", "-", endpoint_key.lower()).strip("-") or "all"
    return f"""      <section class="alert-box" aria-labelledby="alert-h-{esc(fid)}">
        <div class="alert-box-copy">
          <h2 id="alert-h-{esc(fid)}">Get alerts when {esc(subject_label)} retention terms change</h2>
          <p>We watch primary policy pages every day and log verified updates to the public ledger. Leave your email for change alerts on this record, or request a neutral vendor assessment.</p>
        </div>
        <form class="alert-form" action="/api/subscribe" method="post">
          <label class="sr-only" for="alert-email-{esc(fid)}">Work email</label>
          <input id="alert-email-{esc(fid)}" name="email" type="email" required placeholder="you@company.com" autocomplete="email">
          <input type="hidden" name="endpoint" value="{esc(endpoint_key)}">
          <input type="text" name="company_site" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
          <button type="submit" class="btn-primary">Get policy alerts</button>
          <a class="text-link alert-review-link" href="{esc(lead_href)}">{esc(lead_label)}</a>
          <p class="alert-status" role="status" hidden></p>
        </form>
      </section>"""


def group_providers(data: dict) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for ep in data["endpoints"]:
        groups.setdefault(ep["provider"], []).append(ep)
    return dict(sorted(groups.items(), key=lambda kv: kv[0].lower()))


def what_is_zdr_page(data: dict, *, esc, page_fn, chip_fn, fmt_score_fn, label_of_fn, pure_order_fn, summary_fn, lane_label_fn) -> str:
    verified = data["last_verified"]
    ver_full = full_date(verified)
    ordered = pure_order_fn(data["endpoints"])
    providers = group_providers(data)
    zdr_05 = [e for e in ordered if float(e["score"]) <= 0.5]
    zdr_10 = [e for e in ordered if 0.5 < float(e["score"]) <= 1.0]

    scale_rows = "\n".join(
        f"          <tr><td><code>{esc(fmt_score_fn(s['score']))}</code></td>"
        f"<td><strong>{esc(s['name'])}</strong></td>"
        f"<td>{esc(s['definition'])}</td></tr>"
        for s in data["scores"]
    )
    flag_rows = "\n".join(
        f"          <tr><td><code>{esc(k)}</code></td><td>{esc(v)}</td></tr>"
        for k, v in data["exception_flags"].items()
    )
    table_rows = []
    for ep in ordered:
        pslug = provider_slug(ep["provider"])
        table_rows.append(
            f'          <tr>'
            f'<td><a href="/e/{esc(ep["id"])}">{esc(label_of_fn(ep))}</a></td>'
            f'<td><a href="/p/{esc(pslug)}">{esc(ep["provider"])}</a></td>'
            f'<td>{chip_fn(ep)}</td>'
            f'<td>{esc(lane_label_fn(ep.get("lane") or ""))}</td>'
            f'<td>{esc(latest_date_for_ep(ep, verified))}</td>'
            f'</tr>'
        )
    provider_pills = "\n".join(
        f'        <li><a href="/p/{esc(provider_slug(p))}">{esc(p)} ZDR ({len(eps)})</a></li>'
        for p, eps in providers.items()
    )

    faqs = [
        (
            "What is zero data retention (ZDR) in AI?",
            (
                "Zero data retention (ZDR) is the claim that an AI endpoint does not retain "
                "your prompt, completion, or other request payload after the API call finishes. "
                "On zdr.dev, endpoints are graded from 4.0 (open intake) down to 0.0 (sovereign) "
                "because contractual ZDR often still permits narrow safety, abuse, or stateful-feature retention."
            ),
        ),
        (
            "Which LLM APIs currently score best for zero data retention?",
            (
                f"As of {ver_full}, {len(zdr_05)} endpoints achieve score 0.5 (architectural ZDR), "
                "including AWS Bedrock (mode none), Fireworks AI, Cerebras, Groq ZDR, xAI ZDR, "
                "OpenRouter ZDR-only, Perplexity API, and Nodecode. Another "
                f"{len(zdr_10)} endpoints achieve score 1.0 (contractual ZDR), including OpenAI API ZDR, "
                "Anthropic Claude ZDR, Azure OpenAI, Google Vertex AI, Mistral ZDR, Cohere ZDR, "
                "Together AI ZDR, Alibaba Qwen ZDR, and Cloudflare Workers AI. No third-party endpoint has earned 0.0."
            ),
        ),
        (
            "Does zero data retention mean zero logging or zero human review?",
            (
                "Not automatically. Many contractual ZDR agreements (score 1.0) still carry exception flags: "
                "s (safety or abuse-review carve-out), f (stateful features such as files, caches, or threads), "
                "h (human review of flagged prompts), r (provider may suspend or revoke ZDR), or x (sub-processor hops). "
                "Always check the endpoint dossier for exact carve-outs."
            ),
        ),
        (
            "What is the difference between contractual ZDR (1.0) and architectural ZDR (0.5)?",
            (
                "Contractual ZDR (1.0) means the provider promises not to store prompts and outputs by policy or addendum, "
                "often requiring an enterprise agreement or opt-in approval. Architectural ZDR (0.5) means the request path "
                "is designed not to persist payloads on disk by default, leaving fewer operational or revocation carve-outs."
            ),
        ),
        (
            "Is a ZDR endpoint enough for HIPAA or enterprise compliance?",
            (
                "ZDR reduces third-party retention risk, but regulated workloads such as HIPAA still require an executed "
                "Business Associate Agreement (BAA), verified feature exclusions (such as disabling stateful storage or "
                "unsupported models), and alignment with your customer commitments."
            ),
        ),
        (
            "How often are zdr.dev scores and policy records verified?",
            (
                f"zdr.dev monitors primary provider policy pages daily and publishes verified changes to the public "
                f"changelog. The registry was last verified on {ver_full} across {len(ordered)} endpoints and {len(providers)} providers."
            ),
        ),
    ]
    faq_html = "\n".join(
        f'        <div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>'
        for q, a in faqs
    )

    body = f"""    <article class="pillar-page">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <span>What is ZDR?</span>
      </nav>
      <h1 class="site-h1">What is Zero Data Retention (ZDR) for AI?</h1>
      <p class="site-sub">A plain-English guide to zero data retention (ZDR) across LLM APIs, the ZDR Scale (4.0 down to 0.0), and live endpoint scores across {len(providers)} providers. Last verified {esc(ver_full)}.</p>

      <section class="dossier-answer" aria-labelledby="zdr-def-h">
        <h2 id="zdr-def-h">Definition</h2>
        <p><strong>Zero data retention (ZDR)</strong> is the claim that an AI endpoint does not keep the prompt, the completion, or other residue of a request after the API call finishes. On zdr.dev, we grade individual endpoints (model &times; platform &times; feature), never companies, because the same provider can offer a 1.0 ZDR lane alongside a 2.0 or 3.0 default API.</p>
      </section>

      <section aria-labelledby="zdr-scale-h">
        <h2 id="zdr-scale-h">The ZDR Scale (4.0 down to 0.0, lower is better)</h2>
        <p>Not all "zero retention" claims are equal. A provider that does not train on API inputs may still retain prompts for 30 days for abuse monitoring (2.0), or offer contractual ZDR with safety and feature carve-outs (1.0). Every score pairs a number with exception flags and an evidence grade (V, A, B, or C).</p>
        <div class="table-wrap">
          <table class="facts seo-table">
            <thead><tr><th>Score</th><th>Tier</th><th>Meaning</th></tr></thead>
            <tbody>
{scale_rows}
            </tbody>
          </table>
        </div>
        <h3>Exception flags</h3>
        <div class="table-wrap">
          <table class="facts seo-table">
            <thead><tr><th>Flag</th><th>What it means</th></tr></thead>
            <tbody>
{flag_rows}
            </tbody>
          </table>
        </div>
        <p><a class="text-link" href="/scale">Read the full ZDR Scale</a> · <a class="text-link" href="/methodology">Read our methodology</a> · <a class="text-link" href="/why">Read the position paper (Why ZDR)</a></p>
      </section>

      <section aria-labelledby="zdr-live-table-h">
        <h2 id="zdr-live-table-h">Live ZDR rankings across {len(ordered)} AI endpoints</h2>
        <p>Ordered from lowest residual retention (0.5 architectural ZDR) to highest (4.0 open intake). Every row links to the primary-source endpoint dossier and provider hub.</p>
        <div class="table-wrap">
          <table class="facts seo-table">
            <thead>
              <tr><th>Endpoint</th><th>Provider</th><th>ZDR Score</th><th>Lane</th><th>Verified</th></tr>
            </thead>
            <tbody>
{chr(10).join(table_rows)}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="zdr-providers-h">
        <h2 id="zdr-providers-h">Zero data retention by provider</h2>
        <p>Inspect every graded lane, default vs ZDR difference, and carve-out by provider:</p>
        <ul class="provider-pill-list">
{provider_pills}
        </ul>
        <p>Side-by-side comparisons: <a href="/compare/openai-vs-anthropic-zdr">OpenAI vs Anthropic ZDR</a> · <a href="/compare/bedrock-vs-azure-vs-vertex-zdr">AWS Bedrock vs Azure OpenAI vs Vertex AI ZDR</a> · <a href="/changelog">Daily policy changelog</a>.</p>
      </section>

      <section class="faq-section" aria-labelledby="zdr-faq-h">
        <h2 id="zdr-faq-h">Frequently asked questions</h2>
{faq_html}
      </section>

{alert_box_html(esc, endpoint_key="all", subject_label="AI provider", lead_href="/contact?intent=review", lead_label="Request a provider review / vendor assessment")}
    </article>"""

    title = "What is Zero Data Retention (ZDR)? AI Scale & Guide | zdr.dev"
    desc = trim_meta(
        f"Plain definition of zero data retention (ZDR) for AI and LLM APIs, the 4.0 to 0.0 ZDR Scale, "
        f"live scores across {len(ordered)} endpoints and {len(providers)} providers, and FAQs. Verified {ver_full}.",
        158,
    )
    canon = f"{SITE_URL}/what-is-zdr"
    extra_head = (
        f'  <link rel="canonical" href="{canon}">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        f'  <meta property="og:url" content="{canon}">\n'
        f'  <meta property="og:type" content="article">\n'
        + ld_script([
            org_node(),
            {
                "@type": "WebPage",
                "@id": canon + "#webpage",
                "url": canon,
                "name": title,
                "description": desc,
                "dateModified": verified,
                "publisher": {"@id": f"{SITE_URL}/#organization"},
            },
            breadcrumb_ld([("zdr.dev", f"{SITE_URL}/"), ("What is ZDR?", canon)]),
            faq_ld(faqs),
        ])
    )
    return page_fn(
        title,
        body,
        current="what-is-zdr",
        verified=verified,
        script=SUBSCRIBE_JS,
        description=desc,
        extra_head=extra_head,
    )


def provider_hub_page(
    data: dict,
    provider: str,
    eps: list[dict],
    *,
    esc,
    page_fn,
    chip_fn,
    fmt_score_fn,
    notation_fn,
    label_of_fn,
    summary_fn,
    lane_label_fn,
    provider_logo_fn,
) -> str:
    verified = max(latest_date_for_ep(e, data["last_verified"]) for e in eps)
    ver_full = full_date(verified)
    slug = provider_slug(provider)
    ordered = sorted(eps, key=lambda e: (float(e["score"]), e["id"]))
    best = ordered[0]
    worst = ordered[-1]
    best_s = fmt_score_fn(best["score"])
    worst_s = fmt_score_fn(worst["score"])

    if len(ordered) == 1:
        range_text = f"1 graded endpoint scoring {notation_fn(best)}"
        short_answer = (
            f"{score_answer_word(best['score'])}. {provider} ({best['scope']}) is graded {notation_fn(best)} "
            f"as of {ver_full}. {summary_fn(best)}"
        )
        title_cand = f"Does {provider} have ZDR? Score {best_s} ({short_date(verified)}) | zdr.dev"
        if len(title_cand) > 65:
            title_cand = f"Does {provider} have ZDR? Score {best_s} | zdr.dev"
    else:
        range_text = f"{len(ordered)} graded endpoints ranging from {best_s} to {worst_s}"
        short_answer = (
            f"It depends on the endpoint. {provider} has {range_text} as of {ver_full}. "
            f"Its lowest-retention lane is {label_of_fn(best)} at {notation_fn(best)}, while "
            f"{label_of_fn(worst)} sits at {notation_fn(worst)}."
        )
        title_cand = f"Does {provider} have ZDR? Scores {best_s} to {worst_s} | zdr.dev"
        if len(title_cand) > 65:
            title_cand = f"{provider} ZDR: Scores {best_s} to {worst_s} | zdr.dev"

    rows = []
    details_blocks = []
    for ep in ordered:
        ep_ver = latest_date_for_ep(ep, data["last_verified"])
        flags_txt = ",".join(ep.get("flags") or []) or "none"
        rows.append(
            f'          <tr>'
            f'<td><a href="/e/{esc(ep["id"])}">{esc(label_of_fn(ep))}</a></td>'
            f'<td>{chip_fn(ep)}</td>'
            f'<td>{esc(lane_label_fn(ep.get("lane") or ""))}</td>'
            f'<td><code>{esc(flags_txt)}</code></td>'
            f'<td>{esc(ep_ver)}</td>'
            f'</tr>'
        )
        carve = ep.get("carve_outs") or "No additional carve-outs recorded."
        zdr_path = ep.get("zdr_path") or "No separate approval path recorded."
        details_blocks.append(
            f'      <section class="hub-ep-card">\n'
            f'        <h3><a href="/e/{esc(ep["id"])}">{esc(label_of_fn(ep))}</a> {chip_fn(ep)}</h3>\n'
            f'        <p>{esc(summary_fn(ep))}</p>\n'
            f'        <p class="dim"><strong>Carve-outs:</strong> {esc(carve)}</p>\n'
            f'        <p class="dim"><strong>Approval / setup:</strong> {esc(zdr_path)}</p>\n'
            f'        <p><a class="text-link" href="/e/{esc(ep["id"])}">Open full dossier &amp; primary sources</a></p>\n'
            f'      </section>'
        )

    related_comp = []
    for c in COMPARISONS:
        if provider in c["providers"]:
            related_comp.append(f'<a href="/compare/{esc(c["slug"])}">{esc(c["h1"])}</a>')
    comp_html = (
        f'<p>Related comparison: {" · ".join(related_comp)}</p>'
        if related_comp
        else ""
    )

    faqs = [
        (
            f"Does {provider} offer zero data retention (ZDR)?",
            short_answer,
        ),
        (
            f"Does zdr.dev give {provider} a single company score?",
            (
                f"No. zdr.dev grades individual endpoints (model x platform x feature), never companies. "
                f"{provider} currently has {range_text}."
            ),
        ),
    ]
    faq_html = "\n".join(
        f'        <div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>'
        for q, a in faqs
    )

    logo = provider_logo_fn(esc, provider, prefix="../", size=28, cls="dossier-logo")
    contact_href = f"/contact?provider={quote(provider)}&intent=review"
    hub_h1 = f"{provider} zero data retention (ZDR) endpoints"
    hub_ov = PRIORITY_HUB_SNIPPETS.get(provider)
    if hub_ov:
        title_cand = hub_ov["title"]
        hub_h1 = hub_ov["h1"]
        short_answer = hub_ov["description"]
    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/rankings">Rankings</a>
        <span aria-hidden="true">/</span>
        <a href="/registry">Registry</a>
        <span aria-hidden="true">/</span>
        <span>{esc(provider)}</span>
      </nav>
      <header class="dossier-head">
        <div class="dossier-title-row">
          {logo}
          <h1>{esc(hub_h1)}</h1>
        </div>
        <p class="dim">zdr.dev grades endpoints (model &times; platform &times; feature), never companies. Last verified {esc(ver_full)}.</p>
      </header>

      <section class="dossier-answer" aria-labelledby="hub-answer-h">
        <h2 id="hub-answer-h">Short answer</h2>
        <p>{esc(short_answer)}</p>
      </section>

      <section aria-labelledby="hub-table-h">
        <h2 id="hub-table-h">Graded {esc(provider)} endpoints</h2>
        <div class="table-wrap">
          <table class="facts seo-table">
            <thead>
              <tr><th>Endpoint</th><th>ZDR Score</th><th>Lane</th><th>Flags</th><th>Verified</th></tr>
            </thead>
            <tbody>
{chr(10).join(rows)}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="hub-details-h">
        <h2 id="hub-details-h">Endpoint breakdown</h2>
{chr(10).join(details_blocks)}
        {comp_html}
      </section>

      <section class="faq-section" aria-labelledby="hub-faq-h">
        <h2 id="hub-faq-h">Frequently asked questions</h2>
{faq_html}
      </section>

{alert_box_html(esc, endpoint_key=f"provider:{slug}", subject_label=provider, lead_href=contact_href, lead_label=f"Request a {provider} vendor assessment")}

      <p class="notation-line"><a href="/kit/{esc(slug)}">Open {esc(provider)} Reviewer Kit</a> · <a href="/check">Run ZDR Coverage Check</a> · <a href="/what-is-zdr">What is ZDR?</a> · <a href="/changelog">Changelog</a>.</p>
    </article>"""

    desc = trim_meta(short_answer, 158)
    canon = f"{SITE_URL}/p/{slug}"
    extra_head = (
        f'  <link rel="canonical" href="{canon}">\n'
        f'  <meta property="og:title" content="{esc(title_cand)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        f'  <meta property="og:url" content="{canon}">\n'
        f'  <meta property="og:type" content="article">\n'
        + ld_script([
            org_node(),
            {
                "@type": "WebPage",
                "@id": canon + "#webpage",
                "url": canon,
                "name": title_cand,
                "description": desc,
                "dateModified": verified,
                "publisher": {"@id": f"{SITE_URL}/#organization"},
            },
            breadcrumb_ld([
                ("zdr.dev", f"{SITE_URL}/"),
                ("Registry", f"{SITE_URL}/registry"),
                (provider, canon),
            ]),
            faq_ld(faqs),
        ])
    )
    return page_fn(
        title_cand,
        body,
        prefix="../",
        current="registry",
        verified=verified,
        script=SUBSCRIBE_JS,
        description=desc,
        extra_head=extra_head,
    )


def comparison_page(
    data: dict,
    spec: dict,
    *,
    esc,
    page_fn,
    chip_fn,
    notation_fn,
    label_of_fn,
    summary_fn,
    lane_label_fn,
) -> str:
    by_id = {e["id"]: e for e in data["endpoints"]}
    eps = [by_id[eid] for eid in spec["endpoint_ids"] if eid in by_id]
    verified = max(latest_date_for_ep(e, data["last_verified"]) for e in eps)
    ver_full = full_date(verified)

    rows = []
    for ep in eps:
        pslug = provider_slug(ep["provider"])
        flags_txt = ",".join(ep.get("flags") or []) or "none"
        carve = ep.get("carve_outs") or "None recorded."
        rows.append(
            f'          <tr>'
            f'<td><a href="/e/{esc(ep["id"])}">{esc(label_of_fn(ep))}</a></td>'
            f'<td><a href="/p/{esc(pslug)}">{esc(ep["provider"])}</a></td>'
            f'<td>{chip_fn(ep)}</td>'
            f'<td>{esc(lane_label_fn(ep.get("lane") or ""))}</td>'
            f'<td><code>{esc(flags_txt)}</code></td>'
            f'<td>{esc(carve)}</td>'
            f'</tr>'
        )

    faqs = [
        (
            f"{spec['h1']}?",
            spec["intro"]
            + " "
            + " ".join(f"{label_of_fn(e)}: {notation_fn(e)}." for e in eps),
        ),
        (
            "Where does this comparison data come from?",
            f"Every score, exception flag, and carve-out on this page is generated directly from zdr.dev's primary-source registry (registry.json), last verified {ver_full}.",
        ),
    ]
    faq_html = "\n".join(
        f'        <div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>'
        for q, a in faqs
    )

    prov_links = " · ".join(
        f'<a href="/p/{esc(provider_slug(p))}">{esc(p)} ZDR hub</a>'
        for p in spec["providers"]
    )
    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <a href="/what-is-zdr">What is ZDR?</a>
        <span aria-hidden="true">/</span>
        <span>{esc(spec["h1"])}</span>
      </nav>
      <h1 class="site-h1">{esc(spec["h1"])}</h1>
      <p class="site-sub">Endpoint-level comparison from primary provider documentation. Last verified {esc(ver_full)}.</p>

      <section class="dossier-answer" aria-labelledby="comp-ans-h">
        <h2 id="comp-ans-h">Summary</h2>
        <p>{esc(spec["intro"])}</p>
      </section>

      <section aria-labelledby="comp-table-h">
        <h2 id="comp-table-h">Side-by-side endpoint scores</h2>
        <div class="table-wrap">
          <table class="facts seo-table">
            <thead>
              <tr><th>Endpoint</th><th>Provider</th><th>ZDR Score</th><th>Lane</th><th>Flags</th><th>Key carve-outs</th></tr>
            </thead>
            <tbody>
{chr(10).join(rows)}
            </tbody>
          </table>
        </div>
        <p>Provider hubs: {prov_links}</p>
      </section>

      <section class="faq-section" aria-labelledby="comp-faq-h">
        <h2 id="comp-faq-h">Frequently asked questions</h2>
{faq_html}
      </section>

{alert_box_html(esc, endpoint_key=f"compare:{spec['slug']}", subject_label="these providers'", lead_href="/contact?intent=review", lead_label="Request a vendor comparison assessment")}
    </article>"""

    canon = f"{SITE_URL}/compare/{spec['slug']}"
    desc = trim_meta(spec["description"], 158)
    extra_head = (
        f'  <link rel="canonical" href="{canon}">\n'
        f'  <meta property="og:title" content="{esc(spec["title"])}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        f'  <meta property="og:url" content="{canon}">\n'
        f'  <meta property="og:type" content="article">\n'
        + ld_script([
            org_node(),
            {
                "@type": "WebPage",
                "@id": canon + "#webpage",
                "url": canon,
                "name": spec["title"],
                "description": desc,
                "dateModified": verified,
                "publisher": {"@id": f"{SITE_URL}/#organization"},
            },
            breadcrumb_ld([
                ("zdr.dev", f"{SITE_URL}/"),
                ("What is ZDR?", f"{SITE_URL}/what-is-zdr"),
                (spec["h1"], canon),
            ]),
            faq_ld(faqs),
        ])
    )
    return page_fn(
        spec["title"],
        body,
        prefix="../",
        current="what-is-zdr",
        verified=verified,
        script=SUBSCRIBE_JS,
        description=desc,
        extra_head=extra_head,
    )


def all_ledger_events(data: dict) -> list[dict]:
    events = []
    for ep in data["endpoints"]:
        ledger = ep.get("ledger") or []
        prev_score = None
        for idx, row in enumerate(ledger):
            events.append({
                "date": str(row.get("date") or ""),
                "kind": row.get("kind") or "note",
                "ep": ep,
                "score": row.get("score", ep["score"]),
                "prev_score": prev_score,
                "flags": row.get("flags") or [],
                "evidence": row.get("evidence") or ep["evidence"],
                "note": row.get("note") or "",
                "source": row.get("source"),
                "seq": idx,
            })
            prev_score = row.get("score", prev_score)
    events.sort(key=lambda r: (r["date"], 1 if r["kind"] != "seeded" else 0, r["ep"]["id"], r["seq"]), reverse=True)
    return events


def changelog_page(data: dict, *, esc, page_fn, chip_parts_fn, chip_class_fn, fmt_score_fn, label_of_fn) -> str:
    verified = data["last_verified"]
    ver_full = full_date(verified)
    events = all_ledger_events(data)
    by_date: dict[str, list[dict]] = {}
    for ev in events:
        by_date.setdefault(ev["date"], []).append(ev)

    groups_html = []
    for dt_str, rows in by_date.items():
        items = []
        for r in rows:
            ep = r["ep"]
            pslug = provider_slug(ep["provider"])
            chip_html = chip_parts_fn(esc, chip_class_fn, fmt_score_fn, r["score"], r["flags"], r["evidence"])
            delta_txt = ""
            if r["prev_score"] is not None and float(r["prev_score"]) != float(r["score"]):
                delta_txt = (
                    f' <span class="ledger-delta">moved from {esc(fmt_score_fn(r["prev_score"]))} '
                    f'to {esc(fmt_score_fn(r["score"]))}</span>'
                )
            src_html = (
                f' <a class="dim" href="{esc(r["source"])}" rel="noopener noreferrer">Source</a>'
                if r.get("source")
                else ""
            )
            items.append(
                f'          <li class="changelog-item">'
                f'<div class="changelog-head">'
                f'<a href="/e/{esc(ep["id"])}"><strong>{esc(label_of_fn(ep))}</strong></a> '
                f'(<a href="/p/{esc(pslug)}">{esc(ep["provider"])}</a>) '
                f'{chip_html}{delta_txt}'
                f'</div>'
                f'<p>{esc(r["note"])}{src_html}</p>'
                f'</li>'
            )
        groups_html.append(
            f'      <section class="changelog-day" id="d-{esc(dt_str)}">\n'
            f'        <h2>{esc(full_date(dt_str))} <span class="dim">({esc(dt_str)})</span></h2>\n'
            f'        <ul class="changelog-list">\n'
            + "\n".join(items)
            + "\n        </ul>\n      </section>"
        )

    body = f"""    <article class="dossier">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">zdr.dev</a>
        <span aria-hidden="true">/</span>
        <span>Changelog</span>
      </nav>
      <h1 class="site-h1">AI Data Retention Policy Changelog</h1>
      <p class="site-sub">Verified policy-page changes, score updates, and new endpoints tracked on zdr.dev, newest first. Last verified {esc(ver_full)}. Subscribe via <a href="feed.xml">Atom feed (RSS)</a> or email below.</p>

{alert_box_html(esc, endpoint_key="all", subject_label="any tracked AI provider's", lead_href="/contact?intent=review", lead_label="Request a provider review")}

{chr(10).join(groups_html)}
    </article>"""

    title = "AI Data Retention Policy Changelog (ZDR Updates) | zdr.dev"
    desc = trim_meta(
        f"Daily-verified changelog of AI zero data retention (ZDR) policy updates, score changes, "
        f"and new endpoint dossiers across {len(data['endpoints'])} endpoints. Last verified {ver_full}.",
        158,
    )
    canon = f"{SITE_URL}/changelog"
    extra_head = (
        f'  <link rel="canonical" href="{canon}">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        f'  <meta property="og:url" content="{canon}">\n'
        + ld_script([
            org_node(),
            {
                "@type": "WebPage",
                "@id": canon + "#webpage",
                "url": canon,
                "name": title,
                "description": desc,
                "dateModified": verified,
                "publisher": {"@id": f"{SITE_URL}/#organization"},
            },
            breadcrumb_ld([("zdr.dev", f"{SITE_URL}/"), ("Changelog", canon)]),
        ])
    )
    return page_fn(
        title,
        body,
        current="changelog",
        verified=verified,
        script=SUBSCRIBE_JS,
        description=desc,
        extra_head=extra_head,
    )


def build_atom_feed(data: dict, *, label_of_fn, fmt_score_fn) -> str:
    verified = data["last_verified"]
    events = [e for e in all_ledger_events(data) if e["kind"] != "seeded"][:40]
    if not events:
        events = all_ledger_events(data)[:40]
    entries = []
    for ev in events:
        ep = ev["ep"]
        ep_url = f"{SITE_URL}/e/{ep['id']}"
        entry_id = f"tag:zdr.dev,{ev['date']}:{ep['id']}:{ev['seq']}"
        title = f"{label_of_fn(ep)} (ZDR {fmt_score_fn(ev['score'])})"
        summary = ev["note"] or "Policy record verified."
        updated = f"{ev['date']}T12:00:00Z"
        entries.append(
            "  <entry>\n"
            f"    <id>{xml_escape(entry_id)}</id>\n"
            f"    <title>{xml_escape(title)}</title>\n"
            f'    <link href="{xml_escape(ep_url)}"/>\n'
            f"    <updated>{xml_escape(updated)}</updated>\n"
            f"    <summary>{xml_escape(summary)}</summary>\n"
            "  </entry>"
        )
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        f"  <id>{SITE_URL}/feed.xml</id>\n"
        "  <title>zdr.dev AI Data Retention Policy Changelog</title>\n"
        f"  <subtitle>Verified zero data retention (ZDR) policy updates and score changes across AI endpoints.</subtitle>\n"
        f'  <link href="{SITE_URL}/feed.xml" rel="self"/>\n'
        f'  <link href="{SITE_URL}/changelog"/>\n'
        f"  <updated>{xml_escape(verified)}T12:00:00Z</updated>\n"
        "  <author><name>zdr.dev</name></author>\n"
        + "\n".join(entries)
        + "\n</feed>\n"
    )


def build_robots_txt() -> str:
    crawlers = [
        "*",
        "GPTBot",
        "OAI-SearchBot",
        "ChatGPT-User",
        "ClaudeBot",
        "Claude-Web",
        "PerplexityBot",
        "Google-Extended",
        "Applebot-Extended",
        "CCBot",
    ]
    blocks = [f"User-agent: {ua}\nAllow: /" for ua in crawlers]
    return "\n\n".join(blocks) + f"\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def build_sitemap_xml(data: dict) -> str:
    verified = data["last_verified"]
    providers = group_providers(data)
    urls: list[tuple[str, str]] = [
        (f"{SITE_URL}/", verified),
        (f"{SITE_URL}/what-is-zdr", verified),
        (f"{SITE_URL}/zero-data-retention-ai-tools", verified),
        (f"{SITE_URL}/rankings", verified),
        (f"{SITE_URL}/registry", verified),
        (f"{SITE_URL}/changelog", verified),
        (f"{SITE_URL}/why", verified),
        (f"{SITE_URL}/scale", verified),
        (f"{SITE_URL}/methodology", verified),
        (f"{SITE_URL}/consulting", verified),
        (f"{SITE_URL}/contact", verified),
        (f"{SITE_URL}/subscribe", verified),
        (f"{SITE_URL}/proxy", verified),
        (f"{SITE_URL}/crosswalk", verified),
        (f"{SITE_URL}/spec/v1", verified),
        (f"{SITE_URL}/clause", verified),
        (f"{SITE_URL}/api", verified),
        (f"{SITE_URL}/check", verified),
        (f"{SITE_URL}/state-of-zdr", verified),
        (f"{SITE_URL}/kit", verified),
        (f"{SITE_URL}/registry.json", verified),
        (f"{SITE_URL}/feed.xml", verified),
    ]
    for c in COMPARISONS:
        urls.append((f"{SITE_URL}/compare/{c['slug']}", verified))
    for prov, eps in providers.items():
        p_ver = max(latest_date_for_ep(e, verified) for e in eps)
        urls.append((f"{SITE_URL}/p/{provider_slug(prov)}", p_ver))
        urls.append((f"{SITE_URL}/kit/{provider_slug(prov)}", p_ver))
    for ep in sorted(data["endpoints"], key=lambda e: e["id"]):
        urls.append((f"{SITE_URL}/e/{ep['id']}", latest_date_for_ep(ep, verified)))

    body = "\n".join(
        f"  <url><loc>{xml_escape(loc)}</loc><lastmod>{xml_escape(lm)}</lastmod></url>"
        for loc, lm in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{body}\n"
        "</urlset>\n"
    )


def build_llms_txt(data: dict, *, notation_fn, label_of_fn, summary_fn, pure_order_fn) -> str:
    verified = data["last_verified"]
    ordered = pure_order_fn(data["endpoints"])
    providers = group_providers(data)
    ep_lines = "\n".join(
        f"- {label_of_fn(ep)} ({notation_fn(ep)}): {SITE_URL}/e/{ep['id']}"
        for ep in ordered
    )
    prov_lines = "\n".join(
        f"- {p} ZDR ({len(eps)} endpoints): {SITE_URL}/p/{provider_slug(p)}"
        for p, eps in providers.items()
    )
    comp_lines = "\n".join(
        f"- {c['h1']}: {SITE_URL}/compare/{c['slug']}"
        for c in COMPARISONS
    )
    return (
        "# zdr.dev\n\n"
        "> Independent public registry of zero data retention (ZDR) scores for AI endpoints.\n\n"
        "Zero data retention (ZDR) is the claim that an AI endpoint does not keep the prompt, "
        "the completion, or other residue of a request after the call finishes. zdr.dev scores "
        "that claim per endpoint (model x platform x feature), never per company. "
        "Scale: 4.0 (open intake) down to 0.0 (sovereign). Lower is better.\n\n"
        f"Last verified: {verified}. {len(ordered)} endpoints across {len(providers)} providers. "
        f"Full markdown digest: {SITE_URL}/llms-full.txt\n\n"
        "## Core pages\n"
        f"- What is ZDR? (pillar guide + live table): {SITE_URL}/what-is-zdr\n"
        f"- Rankings board: {SITE_URL}/rankings\n"
        f"- Full registry: {SITE_URL}/registry\n"
        f"- Policy changelog: {SITE_URL}/changelog\n"
        f"- Atom feed: {SITE_URL}/feed.xml\n"
        f"- Scale & flags: {SITE_URL}/scale\n"
        f"- Methodology: {SITE_URL}/methodology\n"
        f"- ZDR Scale Specification v1.0 (CC BY 4.0): {SITE_URL}/spec/v1\n"
        f"- ZDR Program Crosswalk (OpenRouter Verified, Vercel Audited, Labs): {SITE_URL}/crosswalk\n"
        f"- Model ZDR Contract Clause (template): {SITE_URL}/clause\n"
        f"- Read-only JSON API (v1): {SITE_URL}/api/v1/endpoints (docs: {SITE_URL}/api)\n"
        f"- Remote MCP server (JSON-RPC 2.0): {SITE_URL}/mcp\n"
        f"- Embeddable SVG badges: {SITE_URL}/badge/{{endpoint_id}}.svg\n"
        f"- Self-Serve ZDR Coverage Check: {SITE_URL}/check\n"
        f"- Provider Reviewer Kits: {SITE_URL}/kit\n"
        f"- State of ZDR (Q4 2026 empirical stats): {SITE_URL}/state-of-zdr\n"
        f"- Raw JSON dataset: {SITE_URL}/registry.json\n\n"
        "## Comparisons\n"
        f"{comp_lines}\n\n"
        "## Provider hubs\n"
        f"{prov_lines}\n\n"
        "## Graded endpoints (lowest residual retention first)\n"
        f"{ep_lines}\n"
    )


def build_llms_full_txt(data: dict, *, notation_fn, label_of_fn, summary_fn, pure_order_fn) -> str:
    verified = data["last_verified"]
    ordered = pure_order_fn(data["endpoints"])
    lines = [
        "# zdr.dev Full Registry Digest",
        "",
        f"Last verified: {verified}",
        f"Canonical dataset: {SITE_URL}/registry.json",
        "Grading unit: endpoint (model x platform x feature), never company. Lower score is better.",
        "",
        "## Scale",
    ]
    for s in data["scores"]:
        lines.append(f"- {s['score']}: {s['name']} - {s['definition']}")
    lines.append("")
    lines.append("## Exception flags")
    for k, v in data["exception_flags"].items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## Endpoints")
    for ep in ordered:
        lines.append("")
        lines.append(f"### {label_of_fn(ep)} ({notation_fn(ep)})")
        lines.append(f"- URL: {SITE_URL}/e/{ep['id']}")
        lines.append(f"- Provider hub: {SITE_URL}/p/{provider_slug(ep['provider'])}")
        lines.append(f"- Scope: {ep['scope']}")
        lines.append(f"- Lane: {ep.get('lane') or ''}")
        lines.append(f"- Verified: {latest_date_for_ep(ep, verified)}")
        lines.append(f"- Summary: {summary_fn(ep)}")
        if ep.get("carve_outs"):
            lines.append(f"- Carve-outs: {ep['carve_outs']}")
        if ep.get("zdr_path"):
            lines.append(f"- Approval path: {ep['zdr_path']}")
        if ep.get("sources"):
            lines.append("- Sources: " + ", ".join(ep["sources"]))
    return "\n".join(lines) + "\n"


LEAD_INLINE_JS = """<script>
(function () {
  document.querySelectorAll("form.inline-lead-form").forEach(function (form) {
    form.addEventListener("submit", async function (ev) {
      ev.preventDefault();
      var st = form.querySelector(".inline-lead-status");
      var btn = form.querySelector("button[type=submit]");
      if (st) { st.hidden = false; st.textContent = "Submitting..."; }
      if (btn) btn.disabled = true;
      try {
        var fd = new FormData(form);
        fd.set("page", location.pathname);
        var res = await fetch("/api/lead", { method: "POST", body: fd });
        var j = await res.json().catch(function () { return {}; });
        if (res.ok && j.ok) {
          if (st) st.textContent = form.dataset.success || "Received. Our team will review and follow up by email.";
          form.reset();
        } else if (res.status === 429) {
          if (st) st.textContent = "Too many requests from this address. Try again in an hour.";
        } else {
          if (st) st.textContent = "Check that your email address is valid and try again.";
        }
      } catch (e) {
        if (st) st.textContent = "Network error. Try again or email expert@zdr.dev.";
      } finally {
        if (btn) btn.disabled = false;
      }
    });
  });
})();
</script>"""


OPEN_WEIGHT_PROVIDERS = {"Meta", "DeepSeek", "Alibaba", "Mistral", "Moonshot", "Z.AI", "MiniMax"}
OPEN_WEIGHT_HOST_IDS = {
    "bedrock-none-mode",
    "vertex-geap",
    "fireworks-open-models",
    "baseten-model-apis",
    "modal-model-apis-zdr",
    "deepinfra-open-models",
    "together-zdr",
    "groq-zdr",
    "cerebras",
    "nebius-token-factory-zdr",
    "hyperbolic-inference",
    "inference-net-zdr",
    "featherless-api",
    "cloudflare-workers-ai",
    "openrouter-zdr-only",
    "vercel-ai-gateway-audited-zdr",
}
MODEL_FAMILY_ZDR_HOSTS = {
    "OpenAI": ["openai-api-zdr", "azure-openai-foundry", "bedrock-none-mode", "openrouter-zdr-only", "vercel-ai-gateway-audited-zdr"],
    "Anthropic": ["anthropic-api-zdr-noncovered", "bedrock-none-mode", "vertex-geap", "openrouter-zdr-only", "vercel-ai-gateway-audited-zdr"],
    "Google": ["vertex-geap", "openrouter-zdr-only", "vercel-ai-gateway-audited-zdr"],
    "Cohere": ["cohere-zdr", "bedrock-none-mode", "openrouter-zdr-only"],
    "Mistral": ["mistral-zdr", "bedrock-none-mode", "vertex-geap", "fireworks-open-models", "together-zdr", "deepinfra-open-models", "openrouter-zdr-only"],
    "xAI": ["xai-zdr", "openrouter-zdr-only", "vercel-ai-gateway-audited-zdr"],
    "DeepSeek": [
        "bedrock-none-mode",
        "vertex-geap",
        "fireworks-open-models",
        "baseten-model-apis",
        "modal-model-apis-zdr",
        "deepinfra-open-models",
        "together-zdr",
        "nebius-token-factory-zdr",
        "hyperbolic-inference",
        "inference-net-zdr",
        "featherless-api",
        "openrouter-zdr-only",
        "vercel-ai-gateway-audited-zdr",
    ],
    "Alibaba": [
        "alibaba-qwen-model-studio-zdr",
        "bedrock-none-mode",
        "vertex-geap",
        "fireworks-open-models",
        "baseten-model-apis",
        "deepinfra-open-models",
        "together-zdr",
        "cerebras",
        "nebius-token-factory-zdr",
        "hyperbolic-inference",
        "inference-net-zdr",
        "featherless-api",
        "openrouter-zdr-only",
        "vercel-ai-gateway-audited-zdr",
    ],
    "Moonshot": [
        "bedrock-none-mode",
        "fireworks-open-models",
        "baseten-model-apis",
        "deepinfra-open-models",
        "together-zdr",
        "groq-zdr",
        "openrouter-zdr-only",
        "vercel-ai-gateway-audited-zdr",
    ],
    "Z.AI": [
        "fireworks-open-models",
        "baseten-model-apis",
        "modal-model-apis-zdr",
        "deepinfra-open-models",
        "together-zdr",
        "cerebras",
        "openrouter-zdr-only",
        "vercel-ai-gateway-audited-zdr",
    ],
    "MiniMax": [
        "fireworks-open-models",
        "baseten-model-apis",
        "deepinfra-open-models",
        "together-zdr",
        "openrouter-zdr-only",
        "vercel-ai-gateway-audited-zdr",
    ],
    "Meta": [
        "bedrock-none-mode",
        "vertex-geap",
        "fireworks-open-models",
        "groq-zdr",
        "cerebras",
        "baseten-model-apis",
        "deepinfra-open-models",
        "together-zdr",
        "nebius-token-factory-zdr",
        "cloudflare-workers-ai",
        "openrouter-zdr-only",
        "vercel-ai-gateway-audited-zdr",
    ],
}


def where_to_run_zdr_html(esc, chip_fn, label_of_fn, data: dict, ep: dict) -> str:
    score = float(ep["score"])
    if score < 2.0:
        return ""
    by_id = {e["id"]: e for e in data["endpoints"]}
    prov = ep.get("provider") or ""
    cand_ids: list[tuple[str, str]] = []
    seen = {ep["id"]}

    # 1. Same provider lower-score endpoints
    for other in data["endpoints"]:
        if other["id"] in seen:
            continue
        if other.get("provider") == prov and float(other["score"]) < score and float(other["score"]) <= 1.0:
            cand_ids.append((other["id"], f"Same provider ({prov}), ZDR lane"))
            seen.add(other["id"])

    # 2. Explicit model-family hosts
    for cid in MODEL_FAMILY_ZDR_HOSTS.get(prov, []):
        if cid in by_id and cid not in seen and float(by_id[cid]["score"]) < score and float(by_id[cid]["score"]) <= 1.0:
            c = by_id[cid]
            reason = f"Same provider ({prov}), ZDR lane" if c.get("provider") == prov else f"Third-party ZDR host ({c.get('provider')})"
            cand_ids.append((cid, reason))
            seen.add(cid)

    # 3. Open-weights model families or multi-model routers
    lic = (ep.get("license") or "").lower()
    is_open = prov in OPEN_WEIGHT_PROVIDERS or "open" in lic or prov in {"OpenRouter", "HuggingFace", "Cloudflare", "NVIDIA", "Replicate", "Together AI", "Groq"}
    if is_open:
        for other in data["endpoints"]:
            if other["id"] in seen:
                continue
            if float(other["score"]) <= 1.0 and (other["id"] in OPEN_WEIGHT_HOST_IDS or (other.get("lane") == "zdr" and "open" in (other.get("license") or "").lower())):
                cand_ids.append((other["id"], f"Lower-retention ZDR host ({other.get('provider')})"))
                seen.add(other["id"])

    if not cand_ids:
        return ""

    ev_order = {"V": 0, "A": 1, "B": 2, "C": 3}
    cands = sorted(
        [(by_id[cid], reason) for cid, reason in cand_ids],
        key=lambda item: (float(item[0]["score"]), ev_order.get(item[0].get("evidence", "C"), 9), item[0]["provider"]),
    )[:8]

    rows = []
    for c, reason in cands:
        rows.append(
            f'          <li>'
            f'<a href="/e/{esc(c["id"])}"><strong>{esc(label_of_fn(c))}</strong></a> '
            f'{chip_fn(c)} '
            f'<span class="alt-reason">{esc(reason)}</span>'
            f'</li>'
        )
    return f"""      <section class="dossier-alternatives" aria-labelledby="where-zdr-h">
        <h2 id="where-zdr-h">Where can I run this with ZDR?</h2>
        <p>This endpoint scores <code>ZDR {score:.1f}</code> (not ZDR). Lower-retention registry endpoints for this model family or compatible open-weights hosting:</p>
        <ul class="alt-list">
{chr(10).join(rows)}
        </ul>
      </section>"""


def claim_dossier_html(esc, ep: dict) -> str:
    eid = ep["id"]
    prov = ep.get("provider") or ""
    return f"""      <section class="dossier-claim" aria-labelledby="claim-h">
        <details>
          <summary id="claim-h">Claim this dossier or submit primary evidence</summary>
          <p>Work on the security, privacy, or legal team at {esc(prov)}? Submit a primary policy URL, DPA clause, or technical correction to update this record. Scores change only on verifiable primary sources.</p>
          <form class="inline-lead-form" action="/api/lead" method="post" data-success="Evidence submitted. We will verify the primary source and log any confirmed update to the public ledger.">
            <input type="hidden" name="type" value="claim-dossier">
            <input type="hidden" name="provider" value="{esc(prov)}">
            <input type="hidden" name="endpoint" value="{esc(eid)}">
            <input type="text" name="company_site" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
            <div class="inline-lead-grid">
              <label>Work email <input name="email" type="email" required placeholder="security@provider.com" autocomplete="email"></label>
              <label>Primary source URL <input name="source_url" type="url" placeholder="https://docs.provider.com/data-retention"></label>
            </div>
            <label>Correction or evidence note <textarea name="notes" rows="3" required placeholder="Quote the relevant clause, carve-out, or effective date."></textarea></label>
            <button type="submit" class="btn-primary">Submit evidence</button>
            <p class="inline-lead-status" role="status" hidden></p>
          </form>
        </details>
      </section>"""


def zdr_ai_tools_page(
    data: dict,
    *,
    esc,
    page_fn,
    chip_fn,
    fmt_score_fn,
    notation_fn,
    label_of_fn,
    pure_order_fn,
    summary_fn,
) -> str:
    """Answer page targeting 'which ai tools offer zero data retention for company data?'"""
    verified = data["last_verified"]
    ver_full = full_date(verified)
    ordered = pure_order_fn(data["endpoints"])
    zdr_eps = [e for e in ordered if float(e["score"]) <= 1.0]
    arch_eps = [e for e in zdr_eps if float(e["score"]) <= 0.5]
    contract_eps = [e for e in zdr_eps if 0.5 < float(e["score"]) <= 1.0]
    total_eps = len(ordered)
    zdr_providers = sorted({e["provider"] for e in zdr_eps})

    def render_table(eps: list[dict]) -> str:
        rows = []
        for ep in eps:
            pslug = provider_slug(ep["provider"])
            zpath = ep.get("zdr_path") or "Default on this endpoint"
            rows.append(
                f'          <tr>'
                f'<td><a href="/e/{esc(ep["id"])}"><strong>{esc(label_of_fn(ep))}</strong></a> '
                f'<span class="dim">(<a href="/p/{esc(pslug)}">{esc(ep["provider"])}</a>)</span></td>'
                f'<td>{chip_fn(ep)}</td>'
                f'<td>{esc(trim_meta(zpath, 120))}</td>'
                f'</tr>'
            )
        joined = chr(10).join(rows)
        return (
            '      <div class="table-wrap">\n'
            '        <table class="reg-table">\n'
            '          <thead><tr><th>Endpoint</th><th>ZDR Score</th><th>How to qualify / enable</th></tr></thead>\n'
            '          <tbody>\n'
            f'{joined}\n'
            '          </tbody>\n'
            '        </table>\n'
            '      </div>'
        )

    faqs = [
        (
            "Which AI tools offer zero data retention for company data?",
            f"As of {ver_full}, {len(zdr_eps)} of {total_eps} graded endpoints across {len(zdr_providers)} providers "
            f"on zdr.dev score ZDR 1.0 or better ({len(arch_eps)} at architectural ZDR 0.5 or lower, and "
            f"{len(contract_eps)} at contractual ZDR 1.0). ZDR applies per endpoint and lane, not across an entire company.",
        ),
        (
            "What is the difference between ZDR 0.5 and ZDR 1.0?",
            "ZDR 0.5 (Architectural ZDR) means prompts and outputs are not written to durable storage by default or under "
            "an API-enforced mode, with zero operator access. ZDR 1.0 (Contractual ZDR) means the provider commits by "
            "contract or policy not to retain prompts and outputs on eligible stateless endpoints, usually after approval "
            "or enterprise configuration.",
        ),
        (
            "Why do some AI tools still retain data even with ZDR enabled?",
            "Stateful features (files, assistants, batch jobs, conversation storage, grounding, or observability traces) "
            "and covered frontier models often sit outside ZDR scope. On zdr.dev, exception flags (s, f, h, r, x) mark "
            "those exact carve-outs.",
        ),
    ]
    canon = f"{SITE_URL}/zero-data-retention-ai-tools"
    title = "Which AI Tools Offer Zero Data Retention (ZDR)? | zdr.dev"
    desc = trim_meta(
        f"Verified list of {len(zdr_eps)} AI APIs, clouds, gateways, coding tools, and voice/search endpoints "
        f"offering Zero Data Retention (ZDR 1.0 or better) as of {ver_full}.",
        158,
    )
    extra_head = (
        f'  <link rel="canonical" href="{canon}">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        f'  <meta property="og:url" content="{canon}">\n'
        f'  <meta property="og:type" content="article">\n'
        + ld_script([
            org_node(),
            breadcrumb_ld([("Home", "/"), ("Which AI tools offer ZDR?", "/zero-data-retention-ai-tools")]),
            faq_ld(faqs),
        ])
    )

    body = f"""    <article class="prose-page">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">Home</a>
        <span aria-hidden="true">/</span>
        <a href="/what-is-zdr">What is ZDR?</a>
        <span aria-hidden="true">/</span>
        <span>AI tools with ZDR</span>
      </nav>
      <h1>Which AI tools offer zero data retention (ZDR) for company data?</h1>
      <p class="lede"><strong>Short answer:</strong> As of {esc(ver_full)}, <strong>{len(zdr_eps)} endpoints</strong> across <strong>{len(zdr_providers)} providers</strong> in the zdr.dev registry meet Zero Data Retention (score <code>1.0</code> or lower): {len(arch_eps)} at architectural ZDR (<code>0.5</code> or lower) and {len(contract_eps)} at contractual ZDR (<code>1.0</code>). Always verify the exact endpoint, tier, and feature flags, because ZDR applies per endpoint rather than per company.</p>
      <p class="dim">Related guides: <a href="/what-is-zdr">What is ZDR?</a> &middot; <a href="/crosswalk">ZDR Program Crosswalk</a> &middot; <a href="/check">Self-serve Coverage Check</a> &middot; <a href="/compare/ai-gateways-zdr">AI Gateways ZDR</a> &middot; <a href="/compare/ai-coding-tools-zdr">AI Coding Tools ZDR</a> &middot; <a href="/compare/deepseek-qwen-kimi-zdr-hosts">Open-Weights ZDR Hosts</a> &middot; <a href="/kit">Reviewer Kits</a></p>

      <h2>Architectural ZDR (Score 0.5 or lower) &middot; {len(arch_eps)} endpoints</h2>
      <p>No durable storage of prompts or outputs on the listed lane, with zero operator access by default or via an enforceable API mode.</p>
{render_table(arch_eps)}

      <h2>Contractual ZDR (Score 1.0) &middot; {len(contract_eps)} endpoints</h2>
      <p>Contractual or policy-backed zero data retention, typically requiring enterprise tier, account approval, or explicit configuration. Check each dossier for feature and model carve-outs.</p>
{render_table(contract_eps)}

      <h2>How to verify ZDR for your company stack</h2>
      <ol>
        <li><strong>Check the exact lane, not the vendor logo.</strong> Default API tiers at OpenAI, Anthropic, Mistral, and Together AI retain logs (score 2.0 to 3.0) until ZDR is approved and enabled.</li>
        <li><strong>Watch the exception flags.</strong> Flags <code>f</code> (stateful features), <code>s</code> (scope exclusions), <code>h</code> (human review), <code>r</code> (revocable), and <code>x</code> (subprocessor hops) show where data can still be stored.</li>
        <li><strong>Verify your full vendor list.</strong> Paste your stack into the <a href="/check">Coverage Check</a> or download per-provider <a href="/kit">Reviewer Kits</a> with primary policy quotes.</li>
      </ol>
    </article>"""

    return page_fn(
        title,
        body,
        current="rankings",
        verified=verified,
        prefix="",
        description=desc,
        extra_head=extra_head,
    )
