"""Lane strip, posture ledger, and registry helpers for generate.py."""
from __future__ import annotations

LANE_LABELS = {
    "consumer": "Consumer",
    "api-default": "API default",
    "enterprise": "Enterprise",
    "zdr": "ZDR",
}

PROVIDER_LOGO = {
    "OpenAI": "openai",
    "Anthropic": "anthropic",
    "Google": "google",
    "Microsoft": "microsoft",
    "AWS": "aws",
    "Mistral": "mistral",
    "xAI": "xai",
    "Groq": "groq",
    "Together AI": "together",
    "Fireworks AI": "fireworks",
    "Cerebras": "cerebras",
    "Meta": "meta",
    "DeepSeek": "deepseek",
    "Cohere": "cohere",
    "NVIDIA": "nvidia",
    "OpenRouter": "openrouter",
    "Moonshot": "moonshot",
    "Alibaba": "alibaba",
    "Z.AI": "z-ai",
    "Perplexity": "perplexity",
    "MiniMax": "minimax",
    "Hugging Face": "huggingface",
    "Cloudflare": "cloudflare",
    "Replicate": "replicate",
}

EVIDENCE_PLAIN = {
    "V": "Cryptographically verified",
    "A": "Contractual agreement reviewed",
    "B": "Public documentation reviewed",
    "C": "Marketing or support claims",
}


def lane_label(lane: str) -> str:
    return LANE_LABELS.get(lane or "", lane or "-")


def evidence_plain(grade: str) -> str:
    return EVIDENCE_PLAIN.get(grade or "", "Evidence category not recorded")


def sentenceize(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    if text[0].islower():
        text = text[0].upper() + text[1:]
    if text[-1] not in ".!?":
        text += "."
    return text


def retention_summary(ep: dict) -> str:
    """One or two substantive sentences from existing posture fields only."""
    posture = sentenceize(ep.get("default_posture") or "")
    carve = (ep.get("carve_outs") or "").strip()
    parts = []
    if posture:
        parts.append(posture)
    if carve:
        carve_s = carve
        if carve_s[0].islower():
            carve_s = carve_s[0].upper() + carve_s[1:]
        if carve_s[-1] not in ".!?":
            carve_s += "."
        parts.append(carve_s)
    if not parts:
        return "Retention conditions are not yet summarized from published terms."
    return " ".join(parts)


def service_display(ep: dict) -> str:
    return f"{ep.get('provider') or ''} · {ep.get('scope') or ''}".strip(" ·")


def dossier_h1(ep: dict) -> str:
    provider = ep.get("provider") or ""
    scope = ep.get("scope") or ""
    return f"{provider} {scope} zero data retention: terms and exceptions"


def notation_parts(fmt_score, score, flags, evidence) -> str:
    flags = list(flags or [])
    s = fmt_score(score)
    if flags:
        return f"ZDR {s} ({','.join(flags)}) · {evidence}"
    return f"ZDR {s} · {evidence}"


def chip_parts(esc, chip_class, fmt_score, score, flags, evidence) -> str:
    return (
        f'<span class="chip {chip_class(score)}">'
        f"{esc(notation_parts(fmt_score, score, flags, evidence))}</span>"
    )


def best_endpoint_for_provider(eps: list) -> dict:
    zdr = [e for e in eps if e.get("lane") == "zdr"]
    pool = zdr or eps
    return min(pool, key=lambda e: (float(e["score"]), e["id"]))


def lane_strip(esc, chip, label_of, data: dict, ep: dict) -> str:
    siblings = [e for e in data["endpoints"] if e.get("provider") == ep.get("provider")]
    order = {"zdr": 0, "enterprise": 1, "api-default": 2, "consumer": 3}
    siblings = sorted(
        siblings,
        key=lambda e: (order.get(e.get("lane"), 9), float(e["score"]), e["id"]),
    )
    provider = ep.get("provider") or ""
    logo = provider_logo_img(esc, provider, prefix="../", size=16, cls="lane-logo")
    items = []
    for sib in siblings:
        href = f'/e/{esc(sib["id"])}'
        current = sib["id"] == ep["id"]
        cls = "lane-item is-current" if current else "lane-item"
        aria = ' aria-current="page"' if current else ""
        items.append(
            f'        <a class="{cls}" href="{href}"{aria}>'
            f'{logo}'
            f'<span class="lane-chip">{chip(sib)}</span>'
            f'<span class="lane-meta">'
            f'<span class="lane-id">{esc(label_of(sib))}</span>'
            f'<span class="lane-tag">{esc(lane_label(sib.get("lane") or ""))}</span>'
            f"</span></a>"
        )
    body = "\n".join(items) if items else (
        '        <p class="muted">No sibling lanes on the register.</p>'
    )
    return (
        f'      <section class="lane-strip" aria-label="Other lanes for {esc(provider)}">\n'
        f'        <h2 class="lane-strip-h">Other lanes for {esc(provider)}</h2>\n'
        f'        <div class="lane-strip-rail">\n{body}\n'
        f"        </div>\n"
        f"      </section>"
    )


def ledger_block(esc, chip_class, fmt_score, ep: dict) -> str:
    entries = list(ep.get("ledger") or [])
    shown = list(reversed(entries))
    if not shown:
        return (
            '      <h2>Posture ledger</h2>\n'
            '      <p class="muted">No ledger entries.</p>'
        )
    blocks = []
    for i, entry in enumerate(shown):
        date = esc(entry.get("date") or "")
        kind = esc(entry.get("kind") or "")
        note = esc(entry.get("note") or "")
        score = entry.get("score")
        flags = entry.get("flags") or []
        evidence = entry.get("evidence") or ""
        chron_idx = len(entries) - 1 - i
        prior = entries[chron_idx - 1] if chron_idx > 0 else None
        lines = [
            '        <article class="ledger-entry">',
            f'          <time datetime="{date}">{date}</time>',
            f'          <p class="ledger-kind">{kind}</p>',
        ]
        if (entry.get("kind") or "") == "seeded" or prior is None:
            lines.append(
                "          <p class=\"ledger-notation\">"
                + chip_parts(esc, chip_class, fmt_score, score, flags, evidence)
                + "</p>"
            )
        else:
            old = notation_parts(fmt_score, prior.get("score"), prior.get("flags"), prior.get("evidence"))
            new = notation_parts(fmt_score, score, flags, evidence)
            if old != new:
                lines.append(
                    '          <div class="diffline ledger-diff">'
                    f'<span class="minus">− {esc(old)}</span>\n'
                    f'<span class="plus">+ {esc(new)}</span></div>'
                )
            else:
                lines.append(
                    "          <p class=\"ledger-notation\">"
                    + chip_parts(esc, chip_class, fmt_score, score, flags, evidence)
                    + "</p>"
                )
        if note:
            lines.append(f"          <p>{note}</p>")
        lines.append("        </article>")
        blocks.append("\n".join(lines))
    return (
        '      <h2>Posture ledger</h2>\n'
        '      <div class="ledger">\n'
        + "\n".join(blocks)
        + "\n      </div>"
    )


_PROVIDERS_DIR = __import__("pathlib").Path(__file__).resolve().parent / "assets" / "providers"


def provider_logo_src(slug: str) -> str:
    d = _PROVIDERS_DIR
    for ext in ("svg", "png", "webp", "jpg"):
        if (d / f"{slug}.{ext}").exists():
            return f"assets/providers/{slug}.{ext}"
    return f"assets/providers/{slug}.svg"


def provider_slug(provider: str) -> str:
    return PROVIDER_LOGO.get(provider) or (
        (provider or "").lower().replace(" ", "-").replace(".", "")
    )


def provider_logo_img(
    esc,
    provider: str,
    *,
    prefix: str = "",
    size: int = 20,
    cls: str = "prov-logo",
) -> str:
    """Quiet provider mark; empty alt (name is adjacent text)."""
    slug = provider_slug(provider)
    src = esc(f"{prefix}{provider_logo_src(slug)}")
    return (
        f'<img class="{esc(cls)}" src="{src}" alt="" '
        f'width="{size}" height="{size}" loading="lazy" decoding="async">'
    )


def coverage_section(esc, data: dict, *, chip_class=None, fmt_score=None) -> str:
    """Provider logo + name + best-endpoint ZDR score ticker under the hero."""
    by_prov: dict = {}
    for e in data["endpoints"]:
        by_prov.setdefault(e["provider"], []).append(e)
    providers = sorted(by_prov.keys(), key=lambda p: p.lower())
    n_labs = len(providers)
    n_eps = len(data["endpoints"])

    def _fmt(score):
        if fmt_score:
            return fmt_score(score)
        return f"{float(score):.1f}"

    def _chip_cls(score):
        if chip_class:
            return chip_class(score)
        return {
            "4.0": "c40",
            "3.0": "c30",
            "2.0": "c20",
            "1.0": "c10",
            "0.5": "c05",
            "0.0": "c00",
        }.get(_fmt(score), "c40")

    items = []
    for p in providers:
        best = best_endpoint_for_provider(by_prov[p])
        href = f'/e/{esc(best["id"])}'
        src = esc(provider_logo_src(provider_slug(p)))
        score = _fmt(best["score"])
        cls = _chip_cls(best["score"])
        items.append(
            f'<a class="coverage-item" href="{href}" title="{esc(p)} · ZDR {esc(score)}">'
            f'<img src="{src}" alt="" height="28" loading="lazy" decoding="async">'
            f'<span class="coverage-name">{esc(p)}</span>'
            f'<span class="chip {cls}">ZDR {esc(score)}</span>'
            f"</a>"
        )
    set_inner = "\n          ".join(items)
    # Two identical sets side by side; CSS animates translateX(0) -> -50%.
    # padding-right on each set equals item gap so the loop seam has no blank strip.
    return (
        f'    <section class="coverage" aria-label="Labs on the register">\n'
        f'      <p class="coverage-caption">{n_eps} endpoints · {n_labs} labs on the register</p>\n'
        f'      <div class="coverage-rail">\n'
        f'        <div class="coverage-track">\n'
        f'          <div class="coverage-set">\n'
        f'          {set_inner}\n'
        f'          </div>\n'
        f'          <div class="coverage-set" aria-hidden="true">\n'
        f'          {set_inner}\n'
        f'          </div>\n'
        f'        </div>\n'
        f'      </div>\n'
        f'    </section>'
    )
