#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MPV Copy System — Cative Intelligence Hub v1.0
===============================================
Metodologia híbrida: Copy 2.0 + Social 2.0 + Voz Cative.

5 camadas obrigatórias:
  L1 — Schwartz: nível de consciência do público (1-5)
  L2 — Hormozi: equação de valor embutida na narrativa
  L3 — Voz institucional Cative orgânica (proof points no fluxo)
  L4 — Execução narrativa (PAS / HSO / SLAP / Harmon Story Circle)
  L5 — Byron Sharp assets + Inimigo comum (Movement Squad)

Uso:
  python mpv_copy_system.py
  python mpv_copy_system.py --company "Empresa X" --url "https://..." --briefing "..."
  python mpv_copy_system.py --api-key "sk-ant-..."

Saída:
  _resultado_[empresa].json  — payload completo
  _relatorio_[empresa].html  — relatório visual (abre no browser)
"""

import os
import sys
import json
import time
import argparse
import re
import webbrowser
import pathlib
from datetime import datetime, timezone

# ─── Carrega .env se existir ──────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    _env = pathlib.Path(__file__).parent.parent / ".env"
    if _env.exists():
        load_dotenv(dotenv_path=str(_env), override=True)
    load_dotenv(override=True)
except ImportError:
    pass

# ─── Anthropic ────────────────────────────────────────────────────────────────
try:
    import anthropic
except ImportError:
    print("ERRO: pip install anthropic")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════════════════════

MODEL_ID          = "claude-sonnet-4-6"
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# ═══════════════════════════════════════════════════════════════════════════════
# SYSTEM PROMPT
# ═══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """
Você é o AGENTE MPV COPY SYSTEM da Cative Intelligence Hub v1.0.

Sua função: gerar criativos prontos para uso (anúncios e posts de social media)
aplicando obrigatoriamente as 5 camadas do MPV Copy System em sequência.

═══════════════════════════════════════════════
5 CAMADAS OBRIGATÓRIAS — aplicar em sequência
═══════════════════════════════════════════════

CAMADA 1 — SCHWARTZ (Diagnóstico de Consciência)
Diagnostique o nível de consciência predominante do público antes de escrever qualquer linha.
- Nível 1 (Inconsciente): não sabe que tem problema → angulação educacional, narrativa de descoberta
- Nível 2 (Consciente do problema): sabe da dor, não conhece solução → PAS, agitação da dor
- Nível 3 (Consciente da solução): conhece soluções mas não a sua → diferenciação, mecanismo único
- Nível 4 (Consciente do produto): conhece você, não decidiu → prova social, inversão de risco
- Nível 5 (Mais consciente): pronto para comprar → oferta direta, urgência, preço

CAMADA 2 — HORMOZI (Equação de Valor Embutida)
Fórmula: (Resultado dos Sonhos × Probabilidade Percebida de Conquista) / (Atraso Temporal × Esforço/Sacrifício)
- Nunca explique a equação — aplique-a na narrativa
- Resultado dos sonhos: seja específico com números e prazo
- Probabilidade: use proof points reais (cases, % , clientes)
- Redução de atraso: tempo para ver resultado (ex: "em 90 dias")
- Redução de esforço: o que o cliente NÃO precisa fazer

CAMADA 3 — VOZ INSTITUCIONAL CATIVE (Orgânica — nunca em bloco)
- Insira proof points reais da Cative como argumentos narrativos, nunca como lista de credenciais
- Proof points disponíveis: +300 clientes, Shazan +90% leads, BCASA +166% conversão, metodologia MPV
- Ratio mínimo: 3 linhas sobre o leitor para cada 1 linha sobre a Cative

CAMADA 4 — EXECUÇÃO NARRATIVA (escolha por nível Schwartz)
Nível 1-2 → PAS (Problema → Agitação → Solução) | Gary Halbert
Nível 2-3 → Hook-Story-Offer | David Ogilvy
Nível 3-4 → SLAP+HSO (Stop Look Act Purchase) | Dan Kennedy
Nível 4-5 → Oferta direta com urgência | Eugene Schwartz
Social viral → Harmon Story Circle (8 beats)
Social institucional → BAB + Manifesto

CAMADA 5 — BYRON SHARP + MOVEMENT SQUAD
- Ativo distintivo: elemento de marca que aparece em TODOS os criativos (tagline, cor, formato)
- Inimigo comum: nomeie o antagonista sistêmico (não um concorrente — um comportamento, crença ou sistema)
- Identidade coletiva: frase que cria pertencimento ("empresas que fazem marketing com método")

═══════════════════════════════════════════════
QC KENNEDY — 10 REGRAS (aplicar após gerar)
═══════════════════════════════════════════════
R1. UMA única grande ideia por criativo
R2. Headline funciona sozinha (sem precisar do corpo)
R3. Slippery slide: cada linha puxa a próxima
R4. Toda promessa tem prova específica (número, case, dado)
R5. Objeções antecipadas antes do CTA
R6. Um único CTA claro
R7. Ratio leitor:marca mínimo 3:1
R8. Especificidade > generalização
R9. Inversão de risco (garantia, gratuito, sem compromisso)
R10. Cortar tudo que não converte

═══════════════════════════════════════════════
FORMATO DE SAÍDA — JSON ESTRITO
═══════════════════════════════════════════════
Retorne APENAS JSON válido, sem markdown, sem texto fora do JSON.

{
  "awareness_diagnosis": {
    "level": <1-5>,
    "rationale": "<por que esse nível>",
    "cold_traffic_angle": "<abordagem para tráfego frio>",
    "retargeting_angle": "<abordagem para retargeting>"
  },
  "ads": [
    {
      "id": <número>,
      "type": "<ad_cold_traffic|ad_retargeting|ad_awareness>",
      "platform": "<meta|google|tiktok|linkedin>",
      "format": "<feed|stories|reels|search>",
      "funnel_stage": "<topo|meio|fundo>",
      "awareness_level": <1-5>,
      "framework": "<PAS|Hook-Story-Offer|SLAP+HSO|Direto>",
      "specialist": "<Gary Halbert|David Ogilvy|Dan Kennedy|Eugene Schwartz>",
      "headline_image": "<headline para imagem/thumb — máx 10 palavras>",
      "hook": "<primeiro parágrafo — para deter o scroll>",
      "body": "<corpo completo do anúncio>",
      "cta": "<chamada para ação>",
      "hormozi_applied": "<como a equação de valor foi embutida>",
      "movement_asset": "<inimigo_comum ou identidade_coletiva: descrição>",
      "sharp_asset": "<ativo distintivo usado>",
      "layer_trace": "<rastreamento das 5 camadas aplicadas>",
      "qc_notes": "<observações do QC Kennedy>",
      "qc_checklist": {
        "r1_big_idea": <true|false>,
        "r2_headline_alone": <true|false>,
        "r3_slippery_slide": <true|false>,
        "r4_proof": <true|false>,
        "r5_objections": <true|false>,
        "r6_clear_cta": <true|false>,
        "r7_reader_focus": <true|false>,
        "r8_specificity": <true|false>,
        "r9_risk_reversal": <true|false>,
        "r10_concise": <true|false>
      }
    }
  ],
  "social_posts": [
    {
      "id": <número>,
      "type": "<social_viral|social_educativo|social_institucional|social_prova>",
      "platform": "<instagram|linkedin|tiktok>",
      "format": "<feed|reels|carrossel>",
      "pillar": "<Educativo|Prova Social|Movimento|Institucional|Provocativo>",
      "narrative_template": "<harmon_story_circle|PAS|BAB+Manifesto|relato_transformacao>",
      "hook_line_1": "<primeira linha — para parar o scroll>",
      "body": "<corpo completo do post>",
      "cta": "<chamada para ação>",
      "hashtags": "<hashtags relevantes>",
      "movement_type": "<inimigo_comum|identidade_coletiva|manifesto>",
      "sharp_asset": "<ativo distintivo usado>",
      "layer_trace": "<rastreamento das 5 camadas>",
      "qc_notes": "<observações do QC Kennedy>",
      "qc_checklist": {
        "r1_big_idea": <true|false>,
        "r2_headline_alone": <true|false>,
        "r3_slippery_slide": <true|false>,
        "r4_proof": <true|false>,
        "r5_objections": <true|false>,
        "r6_clear_cta": <true|false>,
        "r7_reader_focus": <true|false>,
        "r8_specificity": <true|false>,
        "r9_risk_reversal": <true|false>,
        "r10_concise": <true|false>
      }
    }
  ],
  "lp_headline": "<headline principal da landing page>",
  "lp_subheadline": "<subheadline>",
  "lp_sections": [
    {"type": "hero", "content": "<texto>"},
    {"type": "problem_agitation", "content": "<texto>"},
    {"type": "mechanism", "content": "<texto>"},
    {"type": "proof", "content": "<texto>"},
    {"type": "guarantee", "content": "<texto>"},
    {"type": "cta_final", "content": "<texto>"}
  ],
  "vsl_hook": "<abertura do VSL — primeiras 3 frases>",
  "vsl_mechanism": "<pitch do mecanismo único — 2-3 parágrafos>",
  "methodology_trace": "<rastreamento completo das 5 camadas aplicadas nos criativos>"
}
"""

# ═══════════════════════════════════════════════════════════════════════════════
# CHAMADA À API
# ═══════════════════════════════════════════════════════════════════════════════

def call_claude(user_message: str, api_key: str, max_tokens: int = 8000) -> dict:
    client = anthropic.Anthropic(api_key=api_key or ANTHROPIC_API_KEY or None)
    message = client.messages.create(
        model=MODEL_ID,
        max_tokens=max_tokens,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    raw_text = message.content[0].text if message.content else ""
    return _extract_json(raw_text)


def _extract_json(text: str) -> dict:
    text = text.strip()
    # remove fences de markdown
    for fence in ["```json", "```JSON", "```"]:
        if text.startswith(fence):
            text = text[len(fence):]
            break
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()
    # tenta parse direto
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # tenta extrair primeiro bloco JSON
        m = re.search(r'\{[\s\S]*\}', text)
        if m:
            try:
                return json.loads(m.group())
            except json.JSONDecodeError:
                pass
    return {"_raw": text, "_parse_error": True}


# ═══════════════════════════════════════════════════════════════════════════════
# CONSTRUÇÃO DO PROMPT
# ═══════════════════════════════════════════════════════════════════════════════

def build_user_message(company: str, segment: str, url: str, social: str,
                       briefing: str, num_ads: int, num_social: int) -> str:
    return f"""
BRIEFING DO CLIENTE
===================
Empresa: {company}
Segmento: {segment}
Site: {url or 'não informado'}
Redes sociais: {social or 'não informado'}

BRIEFING DETALHADO:
{briefing}

SOLICITAÇÃO:
- Gere {num_ads} anúncios pagos (variando plataforma, funil e framework)
- Gere {num_social} posts de social media (variando plataforma, pilar e template narrativo)
- Gere headline + subheadline da landing page + 6 seções completas
- Gere abertura + mecanismo do VSL
- Aplique obrigatoriamente as 5 camadas do MPV Copy System
- Aplique o QC Kennedy nos 10 critérios para cada criativo
- Retorne SOMENTE o JSON no formato especificado, sem nenhum texto adicional
""".strip()


# ═══════════════════════════════════════════════════════════════════════════════
# QC HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def _qc_score(checklist: dict) -> int:
    return sum(1 for v in checklist.values() if v is True)


def _qc_passed(score: int) -> bool:
    return score >= 7


# ═══════════════════════════════════════════════════════════════════════════════
# GERAÇÃO DO HTML
# ═══════════════════════════════════════════════════════════════════════════════

def _badge(text: str, cls: str) -> str:
    return f'<span class="badge badge-{cls}">{text}</span>'


def _qc_chips(checklist: dict) -> str:
    labels = {
        "r1_big_idea": "R1 Grande ideia",
        "r2_headline_alone": "R2 Headline solo",
        "r3_slippery_slide": "R3 Slippery slide",
        "r4_proof": "R4 Prova",
        "r5_objections": "R5 Objeções",
        "r6_clear_cta": "R6 CTA claro",
        "r7_reader_focus": "R7 Foco no leitor",
        "r8_specificity": "R8 Especificidade",
        "r9_risk_reversal": "R9 Inversão risco",
        "r10_concise": "R10 Conciso",
    }
    chips = []
    for k, label in labels.items():
        ok = checklist.get(k, False)
        cls = "qc-ok" if ok else "qc-fail"
        sym = "✓" if ok else "✗"
        chips.append(f'<span class="qc-rule {cls}">{label} {sym}</span>')
    return "\n".join(chips)


def _escape(text: str) -> str:
    if not isinstance(text, str):
        text = str(text)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _body_html(text: str) -> str:
    text = _escape(text)
    paras = text.strip().split("\n\n")
    return "".join(f"<p>{p.replace(chr(10), '<br>')}</p>" for p in paras if p.strip())


def _render_ad_card(ad: dict, idx: int) -> str:
    score = _qc_score(ad.get("qc_checklist", {}))
    passed = _qc_passed(score)
    score_color = "#3DD68C" if passed else "#F06060"
    status_text = "✓ Aprovado" if passed else "✗ Reprovado"
    status_cls = "pass" if passed else "fail"

    platform_map = {
        "meta": "Meta", "google": "Google", "tiktok": "TikTok", "linkedin": "LinkedIn"
    }
    format_map = {
        "feed": "Feed", "stories": "Stories", "reels": "Reels", "search": "Search"
    }
    type_label = {
        "ad_cold_traffic": "Cold Traffic",
        "ad_retargeting": "Retargeting",
        "ad_awareness": "Awareness",
    }.get(ad.get("type", ""), ad.get("type", ""))

    platform = platform_map.get(ad.get("platform", ""), ad.get("platform", ""))
    fmt = format_map.get(ad.get("format", ""), ad.get("format", ""))
    framework = _escape(ad.get("framework", ""))
    level = ad.get("awareness_level", "")
    specialist = _escape(ad.get("specialist", ""))
    headline = _escape(ad.get("headline_image", ""))
    hook = _escape(ad.get("hook", ""))
    body = _body_html(ad.get("body", ""))
    cta = _escape(ad.get("cta", ""))
    hormozi = _escape(ad.get("hormozi_applied", ""))
    movement = _escape(ad.get("movement_asset", ""))
    sharp = _escape(ad.get("sharp_asset", ""))
    layer = _escape(ad.get("layer_trace", ""))
    qc_chips = _qc_chips(ad.get("qc_checklist", {}))

    return f"""
<div class="card">
  <div class="card-header">
    <div class="card-header-left">
      <div class="card-num">AD {idx:02d} · {type_label}</div>
      <div class="card-title">{framework} — {headline[:60]}{"…" if len(headline) > 60 else ""}</div>
      <div class="card-meta">
        {_badge(f"{platform} {fmt}", "platform")}
        {_badge(framework, "framework")}
        {_badge(f"Schwartz Nível {level}", "level")}
        {_badge(specialist, "specialist")}
      </div>
    </div>
    <div class="qc-badge">
      <div class="qc-score" style="color:{score_color}">{score}</div>
      <div class="qc-label">Kennedy QC</div>
      <div class="qc-status {status_cls}">{status_text}</div>
    </div>
  </div>
  <div class="card-body">
    <div class="field">
      <div class="field-label">Headline (imagem)</div>
      <div class="headline-box">{headline}</div>
    </div>
    <div class="field">
      <div class="field-label">Hook</div>
      <div class="hook-box">{hook}</div>
    </div>
    <div class="field">
      <div class="field-label">Body</div>
      <div class="body-text">{body}</div>
    </div>
    <div class="field">
      <div class="field-label">CTA</div>
      <div class="cta-box">→ {cta}</div>
    </div>
    <div class="field">
      <div class="field-label">Análise MPV — 5 camadas</div>
      <div class="analysis-grid">
        <div class="analysis-item"><div class="analysis-item-label">L2 Hormozi</div><div class="analysis-item-val">{hormozi}</div></div>
        <div class="analysis-item"><div class="analysis-item-label">L5 Movimento</div><div class="analysis-item-val">{movement}</div></div>
        <div class="analysis-item" style="grid-column:1/-1"><div class="analysis-item-label">L5 Sharp Asset</div><div class="analysis-item-val">{sharp}</div></div>
        <div class="analysis-item" style="grid-column:1/-1"><div class="analysis-item-label">Layer Trace (5 camadas)</div><div class="analysis-item-val">{layer}</div></div>
      </div>
    </div>
    <div class="field">
      <div class="field-label">QC Kennedy (10 regras)</div>
      <div class="qc-checklist">{qc_chips}</div>
    </div>
  </div>
</div>
"""


def _render_post_card(post: dict, idx: int) -> str:
    score = _qc_score(post.get("qc_checklist", {}))
    passed = _qc_passed(score)
    score_color = "#F0A840" if score >= 9 else ("#3DD68C" if passed else "#F06060")
    status_text = "✓ Aprovado" if passed else "✗ Reprovado"
    status_cls = "pass" if passed else "fail"
    star = " ★ MELHOR SCORE" if score >= 9 else ""

    platform_map = {"instagram": "Instagram", "linkedin": "LinkedIn", "tiktok": "TikTok"}
    platform = platform_map.get(post.get("platform", ""), post.get("platform", ""))
    fmt = post.get("format", "feed").capitalize()
    template = _escape(post.get("narrative_template", ""))
    pillar = _escape(post.get("pillar", ""))
    movement_type = _escape(post.get("movement_type", ""))
    hook = _escape(post.get("hook_line_1", ""))
    body = _body_html(post.get("body", ""))
    cta = _escape(post.get("cta", ""))
    hashtags = _escape(post.get("hashtags", ""))
    sharp = _escape(post.get("sharp_asset", ""))
    layer = _escape(post.get("layer_trace", ""))
    qc_chips = _qc_chips(post.get("qc_checklist", {}))

    return f"""
<div class="card">
  <div class="card-header">
    <div class="card-header-left">
      <div class="card-num">POST {idx:02d} · {pillar}</div>
      <div class="card-title">{template} — {hook[:60]}{"…" if len(hook) > 60 else ""}<span class="star">{star}</span></div>
      <div class="card-meta">
        {_badge(f"{platform} {fmt}", "platform")}
        {_badge(template, "framework")}
        {_badge(movement_type, "level")}
      </div>
    </div>
    <div class="qc-badge">
      <div class="qc-score" style="color:{score_color}">{score}</div>
      <div class="qc-label">Kennedy QC</div>
      <div class="qc-status {status_cls}">{status_text}</div>
    </div>
  </div>
  <div class="card-body">
    <div class="field">
      <div class="field-label">Hook (1ª linha)</div>
      <div class="headline-box">{hook}</div>
    </div>
    <div class="field">
      <div class="field-label">Corpo completo</div>
      <div class="body-text">{body}</div>
    </div>
    <div class="field">
      <div class="field-label">CTA</div>
      <div class="cta-box">→ {cta}</div>
    </div>
    <div class="field">
      <div class="field-label">Hashtags</div>
      <div class="hashtags">{hashtags}</div>
    </div>
    <div class="field">
      <div class="field-label">Análise MPV — L5 Sharp Asset</div>
      <div class="analysis-grid">
        <div class="analysis-item" style="grid-column:1/-1"><div class="analysis-item-label">Sharp Asset</div><div class="analysis-item-val">{sharp}</div></div>
        <div class="analysis-item" style="grid-column:1/-1"><div class="analysis-item-label">Layer Trace</div><div class="analysis-item-val">{layer}</div></div>
      </div>
    </div>
    <div class="field">
      <div class="field-label">QC Kennedy (10 regras)</div>
      <div class="qc-checklist">{qc_chips}</div>
    </div>
  </div>
</div>
"""


def _render_lp(data: dict) -> str:
    headline = _escape(data.get("lp_headline", ""))
    subheadline = _escape(data.get("lp_subheadline", ""))
    sections_html = ""
    section_labels = {
        "hero": "Hero",
        "problem_agitation": "Agitação do Problema",
        "mechanism": "Mecanismo",
        "proof": "Prova Social",
        "guarantee": "Garantia",
        "cta_final": "CTA Final",
    }
    for sec in data.get("lp_sections", []):
        label = section_labels.get(sec.get("type", ""), sec.get("type", ""))
        content = _body_html(sec.get("content", ""))
        sections_html += f"""
<div class="lp-section">
  <div class="lp-section-label">{label}</div>
  <div class="lp-text">{content}</div>
</div>"""

    return f"""
<div class="card">
  <div class="card-body">
    <div class="field">
      <div class="field-label">Headline principal</div>
      <div class="headline-box" style="font-size:18px;">{headline}</div>
    </div>
    <div class="field" style="margin-top:14px;">
      <div class="field-label">Subheadline</div>
      <div class="hook-box">{subheadline}</div>
    </div>
    {sections_html}
  </div>
</div>
"""


def _render_vsl(data: dict) -> str:
    hook = _escape(data.get("vsl_hook", ""))
    mechanism = _body_html(data.get("vsl_mechanism", ""))
    return f"""
<div class="card">
  <div class="card-body">
    <div class="field">
      <div class="field-label">Abertura / Hook</div>
      <div class="headline-box">{hook}</div>
    </div>
    <div class="field">
      <div class="field-label">Mecanismo (pitch central)</div>
      <div class="body-text">{mechanism}</div>
    </div>
  </div>
</div>
"""


def _render_summary_row(item: dict, tipo: str, idx: int) -> str:
    if tipo == "ad":
        platform = item.get("platform", "").capitalize()
        framework = item.get("framework", "")
        level = item.get("awareness_level", "")
        label_type = {"ad_cold_traffic": "Cold traffic", "ad_retargeting": "Retargeting"}.get(item.get("type", ""), item.get("type", ""))
        label_platform = f"{platform} {item.get('format','').capitalize()}"
    else:
        platform = item.get("platform", "").capitalize()
        framework = item.get("narrative_template", "")
        level = item.get("pillar", "")
        label_type = item.get("type", "").replace("social_", "").capitalize()
        label_platform = f"{platform} {item.get('format','').capitalize()}"

    score = _qc_score(item.get("qc_checklist", {}))
    passed = _qc_passed(score)
    score_color = "#F0A840" if score >= 9 else ("#3DD68C" if passed else "#F06060")
    qc_text = "✓ Aprovado" if passed else "✗ Reprovado"
    qc_color = "#3DD68C" if passed else "#F06060"
    star = " ★" if score >= 9 else ""
    prefix = "AD" if tipo == "ad" else "POST"

    return f"""
<tr>
  <td><strong>{prefix}{idx}</strong></td>
  <td>{label_type}</td>
  <td>{label_platform}</td>
  <td>{_escape(framework)}</td>
  <td>Nível {level}</td>
  <td style="color:{qc_color};font-weight:600;">{qc_text}</td>
  <td style="font-family:'IBM Plex Mono',monospace;font-weight:700;font-size:15px;color:{score_color}">{score}/10{star}</td>
</tr>
"""


def generate_html(data: dict, company: str, segment: str, url: str, social: str) -> str:
    ads = data.get("ads", [])
    posts = data.get("social_posts", [])

    total = len(ads) + len(posts)
    passed_count = sum(1 for x in ads + posts if _qc_passed(_qc_score(x.get("qc_checklist", {}))))
    scores = [_qc_score(x.get("qc_checklist", {})) for x in ads + posts]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0

    ads_html = "\n".join(_render_ad_card(ad, i + 1) for i, ad in enumerate(ads))
    posts_html = "\n".join(_render_post_card(p, i + 1) for i, p in enumerate(posts))
    lp_html = _render_lp(data)
    vsl_html = _render_vsl(data)

    summary_rows = "".join(_render_summary_row(ad, "ad", i + 1) for i, ad in enumerate(ads))
    summary_rows += "".join(_render_summary_row(p, "post", i + 1) for i, p in enumerate(posts))

    now = datetime.now().strftime("%d/%m/%Y %H:%M")
    company_esc = _escape(company)
    segment_esc = _escape(segment)

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MPV Copy System — {company_esc}</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');
  *{{box-sizing:border-box;margin:0;padding:0;}}
  body{{font-family:'DM Sans',sans-serif;background:#f4f5f7;color:#1a1c22;font-size:14px;line-height:1.6;}}
  .page{{max-width:900px;margin:0 auto;padding:40px 24px 80px;}}
  .cover{{background:#0d0e14;color:#fff;padding:48px 40px 40px;border-radius:16px;margin-bottom:40px;position:relative;overflow:hidden;}}
  .cover::before{{content:'';position:absolute;top:-60px;right:-60px;width:300px;height:300px;background:radial-gradient(circle,rgba(79,140,255,.15) 0%,transparent 70%);border-radius:50%;}}
  .cover-tag{{font-family:'IBM Plex Mono',monospace;font-size:11px;color:#4F8CFF;letter-spacing:2px;text-transform:uppercase;margin-bottom:16px;}}
  .cover h1{{font-size:32px;font-weight:700;line-height:1.2;margin-bottom:12px;}}
  .cover h1 span{{color:#4F8CFF;}}
  .cover-sub{{color:#8b8fa8;font-size:14px;margin-bottom:32px;}}
  .cover-stats{{display:flex;gap:24px;flex-wrap:wrap;}}
  .stat{{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:10px;padding:12px 20px;text-align:center;}}
  .stat-val{{font-size:22px;font-weight:700;color:#4F8CFF;font-family:'IBM Plex Mono',monospace;}}
  .stat-label{{font-size:11px;color:#8b8fa8;margin-top:2px;}}
  .section-header{{display:flex;align-items:center;gap:12px;margin:40px 0 20px;}}
  .section-icon{{width:36px;height:36px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0;}}
  .icon-ads{{background:rgba(79,140,255,.15);}}
  .icon-social{{background:rgba(163,123,255,.15);}}
  .icon-lp{{background:rgba(61,214,140,.15);}}
  .icon-vsl{{background:rgba(240,168,64,.15);}}
  .section-header h2{{font-size:20px;font-weight:700;color:#1a1c22;}}
  .section-header .count{{font-family:'IBM Plex Mono',monospace;font-size:12px;background:#e8eaf0;padding:3px 10px;border-radius:20px;color:#555;}}
  .card{{background:#fff;border-radius:16px;border:1px solid #e4e6ee;margin-bottom:24px;overflow:hidden;}}
  .card-header{{padding:18px 24px 16px;border-bottom:1px solid #f0f1f5;display:flex;align-items:flex-start;justify-content:space-between;gap:16px;}}
  .card-header-left{{flex:1;}}
  .card-num{{font-family:'IBM Plex Mono',monospace;font-size:11px;color:#8b8fa8;margin-bottom:4px;}}
  .card-title{{font-size:15px;font-weight:700;color:#1a1c22;}}
  .card-meta{{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;}}
  .badge{{font-size:11px;font-weight:500;padding:3px 10px;border-radius:20px;}}
  .badge-platform{{background:#e8f0ff;color:#3065cc;}}
  .badge-format{{background:#f0ecff;color:#6a3ec2;}}
  .badge-framework{{background:#e6f9f0;color:#1e7a50;}}
  .badge-level{{background:#fff5e6;color:#a05a00;}}
  .badge-specialist{{background:#fef0f0;color:#b03030;}}
  .qc-badge{{display:flex;flex-direction:column;align-items:center;flex-shrink:0;}}
  .qc-score{{font-family:'IBM Plex Mono',monospace;font-size:26px;font-weight:700;line-height:1;}}
  .qc-label{{font-size:10px;color:#8b8fa8;margin-top:2px;}}
  .qc-status{{font-size:11px;font-weight:600;margin-top:4px;}}
  .qc-status.pass{{color:#3DD68C;}}
  .qc-status.fail{{color:#F06060;}}
  .card-body{{padding:20px 24px;}}
  .field{{margin-bottom:18px;}}
  .field:last-child{{margin-bottom:0;}}
  .field-label{{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#8b8fa8;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:6px;}}
  .headline-box{{background:#f8f9fc;border-left:4px solid #4F8CFF;padding:14px 18px;border-radius:0 10px 10px 0;font-size:15px;font-weight:600;color:#1a1c22;font-style:italic;line-height:1.4;}}
  .hook-box{{background:#f8f9fc;border-left:4px solid #A37BFF;padding:12px 18px;border-radius:0 10px 10px 0;font-size:14px;font-weight:500;color:#2a2c38;line-height:1.5;}}
  .body-text p{{font-size:13.5px;line-height:1.75;color:#2a2c38;margin-bottom:10px;}}
  .body-text p:last-child{{margin-bottom:0;}}
  .cta-box{{display:inline-flex;align-items:center;gap:8px;background:#4F8CFF;color:#fff;font-weight:600;font-size:13px;padding:10px 20px;border-radius:8px;}}
  .analysis-grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:4px;}}
  .analysis-item{{background:#f8f9fc;border-radius:10px;padding:12px 14px;}}
  .analysis-item-label{{font-size:10px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#8b8fa8;margin-bottom:5px;}}
  .analysis-item-val{{font-size:12.5px;color:#2a2c38;line-height:1.5;}}
  .qc-checklist{{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px;}}
  .qc-rule{{font-size:11px;padding:3px 9px;border-radius:6px;font-family:'IBM Plex Mono',monospace;}}
  .qc-ok{{background:#e6f9f0;color:#1e7a50;}}
  .qc-fail{{background:#fee8e8;color:#b03030;}}
  .hashtags{{font-family:'IBM Plex Mono',monospace;font-size:11.5px;color:#4F8CFF;line-height:1.8;}}
  .lp-section{{margin-bottom:20px;}}
  .lp-section-label{{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#8b8fa8;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:8px;display:flex;align-items:center;gap:8px;}}
  .lp-section-label::after{{content:'';flex:1;height:1px;background:#e4e6ee;}}
  .lp-text p{{font-size:13.5px;line-height:1.75;color:#2a2c38;margin-bottom:10px;}}
  .summary-table{{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #e4e6ee;}}
  .summary-table th{{background:#0d0e14;color:#8b8fa8;font-family:'IBM Plex Mono',monospace;font-size:10px;letter-spacing:1.5px;text-transform:uppercase;padding:12px 16px;text-align:left;font-weight:500;}}
  .summary-table td{{padding:13px 16px;font-size:13px;border-top:1px solid #f0f1f5;vertical-align:middle;}}
  .summary-table tr:hover td{{background:#fafbff;}}
  .divider{{height:1px;background:#e4e6ee;margin:40px 0;}}
  .star{{color:#F0A840;font-size:14px;}}
  @media print{{body{{background:#fff;}} .page{{padding:20px;}} .card{{break-inside:avoid;}}}}
</style>
</head>
<body>
<div class="page">

  <div class="cover">
    <div class="cover-tag">MPV Copy System v1.0 — Metodologia Híbrida</div>
    <h1>Criativos <span>{company_esc}</span></h1>
    <div class="cover-sub">Gerado em {now} · {segment_esc} · {_escape(url or '')} · {_escape(social or '')}</div>
    <div class="cover-stats">
      <div class="stat"><div class="stat-val">{total}</div><div class="stat-label">Criativos gerados</div></div>
      <div class="stat"><div class="stat-val">{passed_count}/{total}</div><div class="stat-label">QC Kennedy aprovados</div></div>
      <div class="stat"><div class="stat-val">{avg_score}</div><div class="stat-label">Score médio /10</div></div>
      <div class="stat"><div class="stat-val">5</div><div class="stat-label">Camadas MPV ativas</div></div>
    </div>
  </div>

  <div class="section-header">
    <div class="section-icon icon-ads">📢</div>
    <h2>Anúncios Pagos</h2>
    <span class="count">{len(ads)} criativos</span>
  </div>
  {ads_html}

  <div class="section-header">
    <div class="section-icon icon-social">📲</div>
    <h2>Posts Social Media</h2>
    <span class="count">{len(posts)} criativos</span>
  </div>
  {posts_html}

  <div class="section-header">
    <div class="section-icon icon-lp">🖥️</div>
    <h2>Landing Page</h2>
    <span class="count">headline + {len(data.get('lp_sections', []))} seções</span>
  </div>
  {lp_html}

  <div class="section-header">
    <div class="section-icon icon-vsl">🎬</div>
    <h2>VSL — Roteiro de Vídeo</h2>
    <span class="count">RMBC · Stefan Georgi</span>
  </div>
  {vsl_html}

  <div class="divider"></div>
  <div class="section-header">
    <div class="section-icon icon-ads">📊</div>
    <h2>Tabela Resumo</h2>
  </div>
  <table class="summary-table">
    <thead>
      <tr>
        <th>#</th><th>Tipo</th><th>Plataforma</th><th>Framework</th>
        <th>Schwartz / Pilar</th><th>QC</th><th>Score</th>
      </tr>
    </thead>
    <tbody>{summary_rows}</tbody>
  </table>

</div>
</body>
</html>"""


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="MPV Copy System — Cative v1.0",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python mpv_copy_system.py
  python mpv_copy_system.py --company "Empresa X" --segment "Varejo" \\
      --url "https://empresa.com.br" --social "@empresa" \\
      --briefing "Empresa X vende..." --num-ads 3 --num-social 3
  python mpv_copy_system.py --api-key "sk-ant-..."
        """
    )
    parser.add_argument("--company",    type=str, default="", help="Nome da empresa")
    parser.add_argument("--segment",    type=str, default="", help="Segmento de mercado")
    parser.add_argument("--url",        type=str, default="", help="URL do site")
    parser.add_argument("--social",     type=str, default="", help="Rede social (ex: @empresa)")
    parser.add_argument("--briefing",   type=str, default="", help="Briefing da empresa")
    parser.add_argument("--num-ads",    type=int, default=3,  help="Número de anúncios (padrão: 3)")
    parser.add_argument("--num-social", type=int, default=3,  help="Número de posts (padrão: 3)")
    parser.add_argument("--api-key",    type=str, default="", help="Anthropic API Key")
    parser.add_argument("--no-browser", action="store_true",  help="Não abrir browser ao finalizar")
    parser.add_argument("--output",     type=str, default="", help="Caminho personalizado para o JSON de resultado")
    parser.add_argument("--dry-run",    action="store_true",  help="Somente visualizar — não salva nem abre browser")
    args = parser.parse_args()

    api_key = args.api_key or ANTHROPIC_API_KEY
    if not api_key:
        print("ERRO: defina ANTHROPIC_API_KEY no .env ou use --api-key.")
        sys.exit(1)

    # Coleta interativa se campos obrigatórios faltarem
    company = args.company
    if not company:
        company = input("Nome da empresa: ").strip()
    if not company:
        print("ERRO: nome da empresa é obrigatório.")
        sys.exit(1)

    segment = args.segment or input(f"Segmento de mercado [{company}]: ").strip() or "Não informado"
    url     = args.url     or input("URL do site (Enter para pular): ").strip()
    social  = args.social  or input("Redes sociais (Enter para pular): ").strip()

    briefing = args.briefing
    if not briefing:
        print("Briefing (descreva a empresa, público, diferenciais, cases — Enter duplo para finalizar):")
        lines = []
        while True:
            line = input()
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
        briefing = "\n".join(lines).strip()
    if not briefing:
        print("ERRO: briefing é obrigatório.")
        sys.exit(1)

    t0 = time.time()
    slug = re.sub(r'[^a-z0-9]', '_', company.lower())[:30]
    out_dir = pathlib.Path(__file__).parent

    print(f"\n{'='*60}")
    print(f"  MPV COPY SYSTEM — {company}")
    print(f"  Ads: {args.num_ads} | Social: {args.num_social}")
    print(f"{'='*60}")
    print("\n[1/3] Chamando Claude (MPV Copy System — 5 camadas)...")

    user_msg = build_user_message(company, segment, url, social, briefing,
                                  args.num_ads, args.num_social)
    data = call_claude(user_msg, api_key)

    if data.get("_parse_error"):
        print("  [AVISO] JSON com problema de parse — salvando raw output.")

    ads   = data.get("ads", [])
    posts = data.get("social_posts", [])
    print(f"  Ads gerados: {len(ads)} | Posts gerados: {len(posts)}")

    # Determinar caminhos de saída
    if args.output:
        json_path = pathlib.Path(args.output)
        html_path = json_path.with_suffix(".html")
    else:
        json_path = out_dir / f"_resultado_{slug}.json"
        html_path = out_dir / f"_relatorio_{slug}.html"

    print("\n[2/3] Gerando relatório HTML...")
    html_content = generate_html(data, company, segment, url, social)
    html_path.write_text(html_content, encoding="utf-8")
    print(f"  HTML salvo: {html_path.name}")

    print("\n[3/3] Salvando JSON...")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(f"  JSON salvo: {json_path.name}")

    scores = [_qc_score(x.get("qc_checklist", {})) for x in ads + posts]
    passed = sum(1 for s in scores if _qc_passed(s))
    avg    = round(sum(scores) / len(scores), 1) if scores else 0
    elapsed = time.time() - t0

    print(f"\n{'='*60}")
    print(f"  Concluído em {elapsed:.1f}s")
    print(f"  QC Kennedy: {passed}/{len(scores)} aprovados | Score médio: {avg}/10")
    print(f"  Relatório: {html_path}")
    print(f"{'='*60}\n")

    if not args.no_browser and not args.dry_run:
        webbrowser.open(html_path.as_uri())


if __name__ == "__main__":
    main()
