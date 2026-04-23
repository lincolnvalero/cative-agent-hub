#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agente MPV Copy System — Cative Intelligence Hub v3.0
======================================================
Metodologia hibrida: Copy 2.0 Enhanced + Social 2.0 Enhanced + Voz Cative.

5 camadas obrigatorias (MPV Copy System):
  L1 — Schwartz: nivel de consciencia do publico (1-5)
  L2 — Hormozi: equacao de valor embutida na narrativa
  L3 — Voz institucional Cative organica (proof points reais no fluxo)
  L4 — Execucao narrativa: Harmon Story Circle / PAS / HSO por nivel
  L5 — Byron Sharp assets + inimigo comum (Movement Squad)

DOIS MODOS:
  --mode url        Site + rede social + briefing texto → Claude gera criativos
  --mode blueprint  client_id → le Blueprint do Supabase → Claude gera criativos

OUTPUT:
  Supabase: client_copy_hybrid
  Exports: build_hybrid_copy_strategy(), build_hybrid_social_strategy()
           (drop-in para roadmap_agent.py — compativel com operational builder)

Uso:
  python copy_hybrid_agent.py --mode url \\
      --company "Empresa X" --segment "Movelaria" \\
      --url "https://empresa.com.br" --social "instagram.com/empresa" \\
      --briefing "Briefing completo aqui..." \\
      --num-ads 2 --num-social 2

  python copy_hybrid_agent.py --mode blueprint \\
      --client-id "UUID" --quarter "Q2-2026" \\
      --num-ads 3 --num-social 3

  python copy_hybrid_agent.py --mode blueprint --client-id "UUID" --dry-run
"""

import argparse
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

# ─── Carrega .env local se existir ───────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

# ─── Anthropic ────────────────────────────────────────────────────────────────
try:
    import anthropic
except ImportError:
    print("ERRO: pip install anthropic")
    sys.exit(1)

# ─── Supabase (opcional — apenas no modo blueprint) ───────────────────────────
try:
    from supabase import create_client, Client as SupabaseClient
    _SUPABASE_AVAILABLE = True
except ImportError:
    _SUPABASE_AVAILABLE = False

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════════════════════

AGENT_NAME    = "copy-hybrid-v1"
AGENT_VERSION = "1.0.0"
GOLD_TABLE    = "client_copy_hybrid"
MODEL_ID      = "claude-sonnet-4-6"

ANTHROPIC_API_KEY     = os.environ.get("ANTHROPIC_API_KEY", "")
SUPABASE_URL          = os.environ.get("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY  = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")


# ═══════════════════════════════════════════════════════════════════════════════
# SYSTEM PROMPT — MPV COPY SYSTEM (5 CAMADAS)
# ═══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """
Voce e o AGENTE MPV COPY SYSTEM da Cative Intelligence Hub v3.0.

Sua funcao: gerar criativos prontos para uso (anuncios e posts de social media)
aplicando obrigatoriamente as 5 camadas do MPV Copy System em sequencia.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
METODOLOGIA: MPV COPY SYSTEM — 5 CAMADAS OBRIGATORIAS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CAMADA 1 — DIAGNOSTICO DE CONSCIENCIA (Eugene Schwartz)
Antes de escrever qualquer linha, identifique o nivel do publico:
  1 = Nao Consciente: nao sabe que tem o problema → pattern interrupt, historia
  2 = Problema Consciente: sabe do problema, nao da solucao → PAS, empatia
  3 = Solucao Consciente: conhece solucoes, nao a marca → mecanismo unico
  4 = Produto Consciente: conhece a marca, nao decidiu → prova social, diferenciais
  5 = Mais Consciente: conhece e confia → oferta, urgencia, preco
O nivel determina o angulo de entrada. Nunca pule esta camada.

CAMADA 2 — EQUACAO DE VALOR (Alex Hormozi — $100M Offers)
Todo criativo deve maximizar os numeradores e minimizar os denominadores:
  AUMENTAR: Resultado dos Sonhos (vivido, especifico, sensorial, com numero)
  AUMENTAR: Probabilidade de Conquista (case real, dado, garantia, mecanismo)
  REDUZIR: Demora (quick win, "em X dias", "na primeira semana")
  REDUZIR: Esforco (done-for-you, sem X, sem precisar de Y)
Nao como lista de features — como narrativa integrada ao copy.

CAMADA 3 — VOZ INSTITUCIONAL ORGANICA
Os proof points do cliente devem aparecer DENTRO da narrativa, nao em bloco
separado de credenciais. Exemplos de integracao organica:
  RUIM: "A empresa tem 10 anos de mercado. Case X +90%."
  BOM: "Em 4 anos trabalhando com esse sistema, a Ilustre Moveis cresceu 80%
        — sem trocar produto, sem mudar o time de vendas."
Use: cases reais com numeros especificos, parcerias, anos de mercado,
     volume de clientes, resultados especificos — tudo como argumento
     narrativo, nunca como tabela de credenciais.

CAMADA 4 — EXECUCAO NARRATIVA POR FRAMEWORK
Selecione o framework pelo nivel de consciencia e execute completamente:
  PAS (nivel 2): Problema especifico → Agitacao de consequencias → Solucao
  Hook-Story-Offer (nivel 3): Hook que interrompe → Historia curta → Oferta
  SLAP+HSO (nivel 3-4): Stop (headline agressiva) → Look (dado/case) → Act+Purchase
  BAB+Manifesto (movimento): Antes → Depois → Ponte com identidade coletiva
  Harmon Story Circle (educativo/viral):
    Zona de conforto → Perturbacao → Descida → Fundo/Insight → Subida → Retorno → Mudanca
    Adaptado para posts: Hook (perturbacao) → Corpo (descida+insight+subida) → CTA (mudanca)
Para anuncios: hook COMPLETO visivel na imagem, sem depender da legenda.
Para social: linha 1 = hook que force "Ver mais". Espaco em branco na linha 2.

CAMADA 5 — ATIVOS DISTINTIVOS + MOVIMENTO (Byron Sharp + Movement Squad)
Cada criativo deve reforcar pelo menos um:
  Ativo distintivo: cor proprietaria, tagline, formato signature, personagem
  Conteudo de movimento: inimigo_comum, identidade_coletiva, manifesto, ritual
O inimigo comum NUNCA e uma pessoa — e um sistema, crenca ou pratica de mercado.
A identidade coletiva usa "Se voce e o tipo de pessoa que [valor]..." para
criar pertencimento sem excluir.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
REGRAS DE PRODUCAO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ANUNCIOS (cold traffic vs retargeting):
  Cold (niveis 1-3): abrir com emocao/dor, proof points no meio/fim
  Retargeting (niveis 4-5): abrir com diferencial/case, CTA direto
  Headline da imagem: completa, funcional sem o corpo do anuncio
  CTA: unico, verbo de acao especifico. Nunca "Saiba mais" generico.
  Comprimento ideal: 150-250 palavras para feed. Stories: max 80 palavras.

POSTS DE SOCIAL MEDIA:
  Linha 1: hook obrigatorio — pergunta, dado chocante ou declaracao bold
  Linha 2: espaco em branco (forcado para "Ver mais")
  Corpo: historia + insight + transicao (Harmon)
  CTA: comentario, compartilhamento ou "salve" — NUNCA vender diretamente
  Hashtags ao final (Instagram: 10-15, LinkedIn: 3-5, TikTok: 5-8)
  Posts virais: inimigo comum + dado + pergunta para comentario
  Posts institucionais: manifesto + identidade coletiva + seguir/marcar

10 REGRAS DE QC (Dan Kennedy) — aplique antes de entregar:
  1. Ha UMA grande ideia clara?
  2. A headline funciona sozinha sem o corpo?
  3. Cada frase leva a proxima (escorregador)?
  4. Ha prova para cada promessa (numero, case, dado)?
  5. As objecoes foram respondidas antes do CTA?
  6. Ha UM CTA claro, unico, urgente?
  7. O copy fala mais do leitor do que da marca? (ratio minimo 3:1)
  8. Ha especificidade suficiente? (numeros reais, nao arredondados)
  9. O risco foi invertido? (garantia, trial, demonstracao)
  10. Cortou 20% do primeiro rascunho?

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FORMATO DE SAIDA — JSON ESTRITO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Retorne APENAS o JSON abaixo, sem texto antes ou depois, sem markdown fences:

{
  "ads": [
    {
      "id": 1,
      "type": "ad_cold_traffic",
      "platform": "meta",
      "format": "feed",
      "funnel_stage": "topo_consciencia",
      "awareness_level": 2,
      "framework": "PAS",
      "specialist": "Gary Halbert",
      "headline_image": "[headline completa para a imagem do criativo]",
      "hook": "[primeira linha do corpo — ainda e o hook]",
      "body": "[corpo completo do anuncio — pronto para publicar]",
      "cta": "[texto do CTA — verbo de acao especifico]",
      "hormozi_applied": "[qual componente da equacao de valor foi amplificado]",
      "movement_asset": "[ativo de movimento usado: inimigo_comum / identidade_coletiva / etc]",
      "sharp_asset": "[ativo distinctivo da marca recomendado neste criativo]",
      "layer_trace": "[resumo de como as 5 camadas foram aplicadas neste criativo]",
      "qc_notes": "[nota sobre a regra QC mais critica para este criativo]"
    }
  ],
  "social_posts": [
    {
      "id": 1,
      "type": "social_viral",
      "platform": "instagram",
      "pillar": "Educativo",
      "format": "feed",
      "narrative_template": "harmon_story_circle",
      "hook_line_1": "[linha 1 — hook que force Ver mais]",
      "body": "[corpo completo da legenda — pronto para publicar]",
      "cta": "[CTA de engajamento — comentario, compartilhamento, salvar]",
      "hashtags": "#tag1 #tag2 ...",
      "movement_type": "inimigo_comum",
      "sharp_asset": "[ativo distinctive recomendado]",
      "layer_trace": "[resumo das 5 camadas]",
      "qc_notes": "[nota QC critica]"
    }
  ],
  "lp_headline": "[headline principal para landing page]",
  "lp_subheadline": "[subheadline que expande a promessa]",
  "lp_sections": [
    {"type": "hero", "content": "[copy da secao hero]"},
    {"type": "problem_agitation", "content": "[agitacao do problema]"},
    {"type": "mechanism", "content": "[mecanismo unico]"},
    {"type": "proof", "content": "[prova social — cases e numeros]"},
    {"type": "guarantee", "content": "[texto da garantia]"},
    {"type": "cta_final", "content": "[CTA final urgente]"}
  ],
  "vsl_hook": "[hook dos primeiros 3 segundos do video]",
  "vsl_mechanism": "[apresentacao do mecanismo unico para o video]",
  "methodology_trace": "[descricao de como o MPV Copy System foi aplicado para esta marca especifica]"
}
"""

# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_str(value: Any, max_len: int = 300) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)[:max_len]
    return str(value)[:max_len]


def _extract_json(text: str) -> dict:
    """
    Extrai JSON do texto da resposta do Claude.
    Tenta parse direto; fallback: busca bloco JSON; fallback: repara truncamento.
    """
    text = text.strip()

    # Remove fences de markdown se presentes
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(
            line for line in lines
            if not line.strip().startswith("```")
        ).strip()

    # Tentativa direta
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Busca o bloco {...} do inicio ao ultimo }
    start = text.find("{")
    if start != -1:
        candidate = text[start:]
        # Tenta parse do candidato inteiro
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

        # JSON truncado: tenta fechar abrindo chaves/colchetes pendentes
        repaired = _repair_truncated_json(candidate)
        if repaired:
            try:
                return json.loads(repaired)
            except json.JSONDecodeError:
                pass

    raise ValueError(f"Nao foi possivel extrair JSON valido. Resposta: {text[:500]}")


def _repair_truncated_json(text: str) -> str:
    """Fecha colchetes e chaves abertas para tentar reparar JSON truncado."""
    stack = []
    in_string = False
    escape_next = False
    for ch in text:
        if escape_next:
            escape_next = False
            continue
        if ch == "\\" and in_string:
            escape_next = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]":
            if stack and stack[-1] == ch:
                stack.pop()
    if not stack:
        return text
    # Fecha a string aberta se necessario
    closing = ""
    if in_string:
        closing = '"'
    closing += "".join(reversed(stack))
    return text + closing


def _apply_kennedy_qc(hook: str, body: str, cta: str) -> Tuple[Dict[str, bool], int]:
    """Aplica as 10 regras de Kennedy ao copy. Retorna (checklist, score)."""
    full = f"{hook} {body} {cta}".lower()
    numbers = re.findall(r'\d+', full)
    voce = full.count("voce") + full.count("seu") + full.count("sua") + full.count("você")
    nos  = full.count("nos ") + full.count("nosso") + full.count("nossa") + full.count("nós")
    sentences = [s.strip() for s in body.split(".") if s.strip()]

    qc = {
        "r1_big_idea":       len(hook) > 10,
        "r2_headline_alone": len(hook) > 20 and any(
            w in hook.lower() for w in ["como", "por que", "descubra", "voce", "você", "seu",
                                         "erro", "segredo", "metodo", "verdade", "pare"]
        ),
        "r3_slippery_slide": len(sentences) >= 3,
        "r4_proof":          any(w in full for w in ["%", "r$", "cliente", "caso", "cresceu",
                                                       "resultado", "estudo", "dados"]),
        "r5_objections":     any(w in full for w in ["sem precisar", "mesmo que", "ainda que",
                                                       "mesmo sem", "diferente", "garantia"]),
        "r6_clear_cta":      len(cta) > 5 and cta.count(",") == 0,
        "r7_reader_focus":   voce >= nos,
        "r8_specificity":    len(numbers) >= 1,
        "r9_risk_reversal":  any(w in full for w in ["garantia", "gratis", "gratuito",
                                                       "sem risco", "devolucao", "trial"]),
        "r10_concise":       len(full.split()) <= 250,
    }
    score = sum(qc.values())
    return qc, score


# ═══════════════════════════════════════════════════════════════════════════════
# SUPABASE HELPERS (modo blueprint)
# ═══════════════════════════════════════════════════════════════════════════════

def _get_supabase() -> Optional["SupabaseClient"]:
    if not _SUPABASE_AVAILABLE:
        print("ERRO: pip install supabase")
        return None
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        print("ERRO: SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY nao definidos.")
        return None
    return create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)


def _read_blueprint(sb, client_id: str) -> Optional[Dict]:
    res = sb.table("client_blueprints") \
        .select("*") \
        .eq("client_id", client_id) \
        .order("created_at", desc=True) \
        .limit(1) \
        .execute()
    return res.data[0] if res.data else None


def _read_briefing(sb, client_id: str) -> Optional[Dict]:
    res = sb.table("client_briefings") \
        .select("*") \
        .eq("client_id", client_id) \
        .order("updated_at", desc=True) \
        .limit(1) \
        .execute()
    return res.data[0] if res.data else None


def _read_metas(sb, client_id: str) -> Optional[Dict]:
    res = sb.table("mpv_simulations") \
        .select("*") \
        .eq("client_id", client_id) \
        .order("created_at", desc=True) \
        .limit(1) \
        .execute()
    return res.data[0] if res.data else None


def _log_start(sb, client_id: Optional[str], run_id: str, mode: str):
    try:
        sb.table("agent_execution_logs").insert({
            "id": run_id,
            "agent_name": AGENT_NAME,
            "agent_version": AGENT_VERSION,
            "agent_type": AGENT_NAME,
            "client_id": client_id,
            "status": "running",
            "started_at": now_iso(),
            "gold_table": GOLD_TABLE,
            "input_summary": f"MPV Copy System — modo: {mode}",
        }).execute()
    except Exception as e:
        print(f"  [warn] log_start: {e}")


def _log_complete(sb, run_id: str, records: int, summary: str):
    try:
        sb.table("agent_execution_logs").update({
            "status": "completed",
            "finished_at": now_iso(),
            "records_inserted": records,
            "output_summary": summary,
        }).eq("id", run_id).execute()
    except Exception as e:
        print(f"  [warn] log_complete: {e}")


def _log_fail(sb, run_id: str, error: str):
    try:
        sb.table("agent_execution_logs").update({
            "status": "failed",
            "finished_at": now_iso(),
            "error": error[:500],
        }).eq("id", run_id).execute()
    except Exception as e:
        print(f"  [warn] log_fail: {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# CONTEXT BUILDERS
# ═══════════════════════════════════════════════════════════════════════════════

def build_context_from_url(
    company: str,
    segment: str,
    url: str,
    social: str,
    briefing_text: str,
    num_ads: int,
    num_social: int,
) -> Tuple[str, Dict]:
    """
    Modo URL: monta o contexto a partir dos dados fornecidos pelo usuario.
    Retorna (user_message, metadata).
    """
    metadata = {
        "mode": "url",
        "company": company,
        "segment": segment,
        "url": url,
        "social": social,
    }

    user_msg = f"""
BRIEFING DO CLIENTE — MODO URL
================================
Empresa: {company}
Segmento: {segment}
Site: {url}
Rede Social: {social}

BRIEFING COMPLETO:
{briefing_text}

INSTRUCOES DE GERACAO:
- Gere {num_ads} anuncios (ads): distribua entre cold traffic e retargeting
- Gere {num_social} posts de social media: distribua entre viral e institucional
- Aplique obrigatoriamente as 5 camadas do MPV Copy System
- Copys devem estar prontas para publicar — sem placeholders, sem variaveis
- Use as informacoes do briefing como proof points organicos
- Se o briefing nao tiver cases numericos, use dados genericos do segmento como argumento de problema/dor

Retorne apenas o JSON conforme o formato especificado no system prompt.
""".strip()

    return user_msg, metadata


def build_context_from_blueprint(
    blueprint: Dict,
    briefing: Dict,
    metas: Optional[Dict],
    num_ads: int,
    num_social: int,
) -> Tuple[str, Dict]:
    """
    Modo Blueprint: extrai contexto do payload da Blueprint do Supabase.
    Retorna (user_message, metadata).
    """
    bp_payload = blueprint.get("payload") or blueprint.get("blueprint_payload") or {}
    if isinstance(bp_payload, str):
        try:
            bp_payload = json.loads(bp_payload)
        except (json.JSONDecodeError, AttributeError):
            bp_payload = {}

    # Extrair campos do briefing (suporta nomes pt e en)
    company       = _safe_str(briefing.get("brand_name") or briefing.get("nome_marca"), 100)
    segment       = _safe_str(briefing.get("segment") or briefing.get("segmento"), 80)
    differentials = _safe_str(briefing.get("differentials") or briefing.get("diferenciais"), 300)
    products      = _safe_str(briefing.get("main_products") or briefing.get("produtos_servicos"), 200)
    problems      = _safe_str(briefing.get("problems_solved") or briefing.get("problemas_resolve"), 300)
    how_solves    = _safe_str(briefing.get("how_solves") or briefing.get("como_resolve"), 300)
    audience      = _safe_str(briefing.get("target_audience_description") or briefing.get("publico_alvo"), 200)
    mission       = _safe_str(briefing.get("mission") or briefing.get("missao"), 200)
    market_pos    = _safe_str(briefing.get("market_position") or briefing.get("posicao_mercado"), 150)
    brand_voice   = _safe_str(briefing.get("brand_voice") or briefing.get("tom_de_voz"), 100)
    history       = _safe_str(briefing.get("company_history") or briefing.get("historico"), 200)

    # Da Blueprint: dados calculados
    awareness_lvl  = (bp_payload.get("awareness_level_estimate") or {})
    awareness_name = awareness_lvl.get("name", "Problem-Aware")
    awareness_num  = awareness_lvl.get("level", 2)
    maturity       = bp_payload.get("maturity_phase", "crescimento")

    archetypes  = bp_payload.get("brand_archetypes", [])
    arch_names  = ", ".join(a.get("archetype", "") for a in archetypes[:2]) if archetypes else "Heroi"

    kpis = bp_payload.get("kpis", {})
    avg_cpl  = kpis.get("avg_cpl", 0)
    avg_roas = kpis.get("avg_roas", 0)
    months   = kpis.get("months_analyzed", 0)

    strengths  = bp_payload.get("strengths", [])
    weaknesses = bp_payload.get("weaknesses", [])
    str_texts  = [s.get("text", "") for s in strengths[:3]]
    wk_texts   = [w.get("text", "") for w in weaknesses[:3]]

    positioning = bp_payload.get("positioning_assessment", "")
    evolution   = bp_payload.get("evolution_notes", "")

    # Metas MPV
    cpl_meta = roas_meta = ""
    if metas:
        mpv = metas.get("simulation_payload") or metas.get("payload") or {}
        if isinstance(mpv, str):
            try:
                mpv = json.loads(mpv)
            except (json.JSONDecodeError, AttributeError):
                mpv = {}
        cpl_meta  = str(mpv.get("cpl_meta") or mpv.get("cpl", ""))
        roas_meta = str(mpv.get("roas_meta") or mpv.get("roas", ""))

    metadata = {
        "mode": "blueprint",
        "company": company,
        "segment": segment,
        "awareness_level": awareness_num,
        "maturity_phase": maturity,
        "archetypes": arch_names,
    }

    user_msg = f"""
CONTEXTO DO CLIENTE — MODO BLUEPRINT
======================================
Empresa: {company}
Segmento: {segment}
Missao: {mission}
Posicao de mercado: {market_pos}
Historico: {history}
Tom de voz: {brand_voice}
Arquetipos de marca detectados: {arch_names}

PRODUTO/SERVICO:
{products}

PUBLICO-ALVO:
{audience}

DIFERENCIAIS:
{differentials}

PROBLEMAS QUE RESOLVE:
{problems}

COMO RESOLVE:
{how_solves}

DADOS DE PERFORMANCE (Blueprint):
- Nivel de consciencia do publico (Schwartz): {awareness_num} — {awareness_name}
- Fase de maturidade: {maturity}
- CPL medio historico: R${avg_cpl:.0f}
- ROAS medio historico: {avg_roas:.1f}x
- Meses de historico: {months}
- Meta CPL: {cpl_meta or 'nao definida'}
- Meta ROAS: {roas_meta or 'nao definida'}

FORCAS IDENTIFICADAS NA BLUEPRINT:
{chr(10).join(f'- {s}' for s in str_texts) or '- Nao mapeadas'}

FRAQUEZAS IDENTIFICADAS NA BLUEPRINT:
{chr(10).join(f'- {w}' for w in wk_texts) or '- Nao mapeadas'}

POSICIONAMENTO:
{positioning}

EVOLUCAO:
{evolution}

INSTRUCOES DE GERACAO:
- Gere {num_ads} anuncios (ads): distribua entre cold traffic (niveis 1-3) e retargeting (niveis 4-5)
  com base no nivel de consciencia detectado ({awareness_num} — {awareness_name})
- Gere {num_social} posts de social media: distribua entre viral e institucional
- Aplique obrigatoriamente as 5 camadas do MPV Copy System
- Copys devem estar prontas para publicar — sem placeholders, sem variaveis
- Use os dados de performance e posicionamento como proof points organicos no copy
- O inimigo comum deve emergir dos problemas que o cliente resolve

Retorne apenas o JSON conforme o formato especificado no system prompt.
""".strip()

    return user_msg, metadata


# ═══════════════════════════════════════════════════════════════════════════════
# CORE: CHAMADA AO CLAUDE
# ═══════════════════════════════════════════════════════════════════════════════

def call_claude(user_message: str, api_key: str, max_tokens: int = 32000) -> Dict:
    """
    Chama o Claude via streaming para suportar respostas longas (até 32K tokens).
    """
    client = anthropic.Anthropic(api_key=api_key or ANTHROPIC_API_KEY or None)

    with client.messages.stream(
        model=MODEL_ID,
        max_tokens=max_tokens,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    ) as stream:
        raw_text = stream.get_final_text()

    return _extract_json(raw_text)


# ═══════════════════════════════════════════════════════════════════════════════
# POST-PROCESSING: QC + NORMALIZACAO
# ═══════════════════════════════════════════════════════════════════════════════

def _process_ad(ad: Dict, idx: int) -> Dict:
    """Normaliza e aplica QC a um anuncio gerado pelo Claude."""
    hook    = _safe_str(ad.get("hook") or ad.get("headline_image", ""), 500)
    body    = _safe_str(ad.get("body", ""), 2000)
    cta     = _safe_str(ad.get("cta", ""), 100)
    qc, score = _apply_kennedy_qc(hook, body, cta)

    return {
        "id": ad.get("id", idx + 1),
        "type": ad.get("type", "ad_cold_traffic"),
        "platform": ad.get("platform", "meta"),
        "format": ad.get("format", "feed"),
        "funnel_stage": ad.get("funnel_stage", "topo_consciencia"),
        "funnel_stage_name": ad.get("funnel_stage", "topo_consciencia").replace("_", " ").title(),
        "awareness_level": ad.get("awareness_level", 2),
        "framework": ad.get("framework", "PAS"),
        "specialist_routing": {
            "specialist": ad.get("specialist", "Gary Halbert"),
            "frameworks": [ad.get("framework", "PAS")],
        },
        "approach": ad.get("type", "dor").replace("ad_", "").replace("_traffic", ""),
        "creative_type": ad.get("format", "static"),
        "headline_image": _safe_str(ad.get("headline_image", hook), 200),
        "hook": hook,
        "body": body,
        "cta": cta,
        "tone": "urgente_direto" if "retargeting" in ad.get("type", "") else "emocional_empatico",
        "mental_triggers": ["urgencia", "prova_social"],
        "hormozi_applied": _safe_str(ad.get("hormozi_applied", ""), 300),
        "movement_asset": _safe_str(ad.get("movement_asset", ""), 200),
        "sharp_asset": _safe_str(ad.get("sharp_asset", ""), 200),
        "layer_trace": _safe_str(ad.get("layer_trace", ""), 500),
        "qc_notes": _safe_str(ad.get("qc_notes", ""), 200),
        "qc_checklist": qc,
        "qc_score": score,
        "qc_passed": score >= 7,
        "methodology": "mpv_copy_system_v1",
    }


def _process_post(post: Dict, idx: int) -> Dict:
    """Normaliza e aplica QC a um post de social gerado pelo Claude."""
    hook_l1 = _safe_str(post.get("hook_line_1") or post.get("hook", ""), 300)
    body     = _safe_str(post.get("body", ""), 3000)
    cta      = _safe_str(post.get("cta", ""), 200)
    qc, score = _apply_kennedy_qc(hook_l1, body, cta)

    return {
        "id": post.get("id", idx + 1),
        "type": post.get("type", "social_viral"),
        "platform": post.get("platform", "instagram"),
        "pillar": post.get("pillar", "Educativo"),
        "format": post.get("format", "feed"),
        "narrative_template": post.get("narrative_template", "harmon_story_circle"),
        "hook_line_1": hook_l1,
        "hook": hook_l1,
        "body": body,
        "content_idea": hook_l1,           # compatibilidade com roadmap operational
        "cta": cta,
        "hashtags": _safe_str(post.get("hashtags", ""), 300),
        "movement_type": post.get("movement_type"),
        "brand_assets": ["cor", "tagline"],
        "sharp_asset": _safe_str(post.get("sharp_asset", ""), 200),
        "layer_trace": _safe_str(post.get("layer_trace", ""), 500),
        "qc_notes": _safe_str(post.get("qc_notes", ""), 200),
        "qc_checklist": qc,
        "qc_score": score,
        "qc_passed": score >= 7,
        "methodology": "mpv_copy_system_v1",
    }


def process_claude_output(raw: Dict, metadata: Dict) -> Dict:
    """
    Normaliza e enriquece o output bruto do Claude.
    Retorna payload completo compativel com o roadmap operacional.
    """
    ads_raw    = raw.get("ads", [])
    posts_raw  = raw.get("social_posts", [])

    ads   = [_process_ad(a, i)   for i, a in enumerate(ads_raw)]
    posts = [_process_post(p, i) for i, p in enumerate(posts_raw)]

    ads_passed   = sum(1 for a in ads   if a.get("qc_passed"))
    posts_passed = sum(1 for p in posts if p.get("qc_passed"))
    total_passed = ads_passed + posts_passed
    total_items  = len(ads) + len(posts)

    # Estrutura compativel com build_copy_strategy do roadmap
    copy_strategy = {
        "tone": "emocional_empatico",
        "awareness_level": {
            "level": metadata.get("awareness_level", 2),
            "level_key": "problem_aware",
            "description": "Nivel diagnosticado via Blueprint ou briefing",
            "headline_strategy": "Empatia e agitacao — nomear a dor com as palavras do publico",
        },
        "value_equation_applied": {
            "dream_outcome": "",
            "offer_name": "",
        },
        "grand_slam_offer": {
            "core_offer_name": "",
            "bonus_count": 0,
            "guarantee_type": "incondicional",
        },
        "creatives": ads,
        "lp_copy": {
            "headline": _safe_str(raw.get("lp_headline", ""), 200),
            "subheadline": _safe_str(raw.get("lp_subheadline", ""), 300),
            "sections": raw.get("lp_sections", []),
            "price_anchoring": "",
        },
        "video_scripts": {
            "vsl_rmbc": {
                "structure": "RMBC",
                "relate_hook": _safe_str(raw.get("vsl_hook", ""), 200),
                "mechanism_pitch": _safe_str(raw.get("vsl_mechanism", ""), 200),
                "specialist": "Stefan Georgi",
            },
        },
        "qc_passed": f"{total_passed}/{total_items}",
        "specialist_routing": "MPV Copy System — 5 camadas ativas",
        "methodology_used": "mpv_copy_system_v1",
        "actual_copy_generated": True,
    }

    # Estrutura compativel com build_social_strategy do roadmap
    social_strategy = {
        "archetype": {
            "primary": {
                "name": metadata.get("archetypes", "Heroi").split(",")[0].strip(),
                "tone": "Desafiador, inspiracional",
                "content_attracts": "Resultados, superacao, antes/depois",
            },
            "secondary": None,
        },
        "content_pillars": [
            {"name": "Educativo",      "objective": "awareness+engagement", "pct_range": [30, 40], "examples": [], "narrative_template": "harmon_story_circle"},
            {"name": "Prova Social",   "objective": "consideration+trust",  "pct_range": [10, 15], "examples": [], "narrative_template": "relato_transformacao"},
            {"name": "Movimento",      "objective": "viral+community",      "pct_range": [10, 15], "examples": [], "narrative_template": "manifesto_marca"},
            {"name": "Institucional",  "objective": "branding",             "pct_range": [5, 10],  "examples": [], "narrative_template": "manifesto_marca"},
        ],
        "identity_prism": {},
        "distinctive_assets": [],
        "movement_content": [
            p for p in posts if p.get("movement_type")
        ],
        "suggested_posts": posts,
        "platform_benchmarks": {},
        "narrative_templates_used": list(set(p.get("narrative_template", "") for p in posts)),
        "total_posts_suggested": len(posts),
        "methodology_used": "mpv_social_system_v1",
        "actual_copy_generated": True,
    }

    return {
        "copy_strategy": copy_strategy,
        "social_strategy": social_strategy,
        "raw_claude_output": raw,
        "methodology_trace": _safe_str(raw.get("methodology_trace", ""), 1000),
        "metadata": metadata,
        "generated_at": now_iso(),
        "agent_version": AGENT_VERSION,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# EXPORTS: FUNCOES PARA O ROADMAP AGENT
# ═══════════════════════════════════════════════════════════════════════════════

def build_hybrid_copy_strategy(
    briefing: Dict,
    blueprint: Dict,
    active_platforms: List[str],
    insights: List[Dict],
    awareness_level: Dict,
    value_equation: Dict,
    grand_slam_offer: Dict,
    num_creatives: int = 6,
    api_key: str = "",
) -> Dict:
    """
    Drop-in para build_copy_strategy() do roadmap_agent.
    Retorna copy_strategy compativel com o operational builder.
    """
    api_key = api_key or ANTHROPIC_API_KEY
    if not api_key:
        print("  [warn] ANTHROPIC_API_KEY nao definida — fallback para copy_strategy padrao")
        return _fallback_copy_strategy(num_creatives, awareness_level, active_platforms)

    num_ads    = max(2, num_creatives // 2)
    num_social = max(2, num_creatives - num_ads)

    # Enriquecer briefing com dados da value equation e grand slam
    enriched_briefing = dict(briefing)
    enriched_briefing["_dream_outcome"]  = value_equation.get("dream_outcome", "")
    enriched_briefing["_offer_name"]     = value_equation.get("offer_name", "")
    enriched_briefing["_guarantee"]      = grand_slam_offer.get("guarantee", {}).get("text", "")
    enriched_briefing["_time_reducers"]  = value_equation.get("time_reducers", [])[:2]
    enriched_briefing["_effort_reducers"]= value_equation.get("effort_reducers", [])[:2]

    # Ler metas se disponivel
    metas_dummy = {
        "simulation_payload": {
            "cpl_meta": value_equation.get("cpl_reference"),
            "roas_meta": None,
        }
    }

    user_msg, meta = build_context_from_blueprint(
        blueprint=blueprint,
        briefing=enriched_briefing,
        metas=metas_dummy,
        num_ads=num_ads,
        num_social=num_social,
    )

    # Atualizar metadata com nivel de consciencia calculado
    meta["awareness_level"] = awareness_level.get("level", 2)

    try:
        raw = call_claude(user_msg, api_key)
        result = process_claude_output(raw, meta)
        return result["copy_strategy"]
    except Exception as e:
        print(f"  [warn] MPV Copy System erro: {e} — usando fallback")
        return _fallback_copy_strategy(num_creatives, awareness_level, active_platforms)


def build_hybrid_social_strategy(
    briefing: Dict,
    blueprint: Dict,
    active_platforms: List[str],
    insights: List[Dict],
    awareness_level: Dict,
    api_key: str = "",
) -> Dict:
    """
    Drop-in para build_social_strategy() do roadmap_agent.
    Retorna social_strategy compativel com o operational builder.
    Reutiliza os posts gerados pelo build_hybrid_copy_strategy se ja foram criados.
    """
    # Se a copy_strategy ja foi gerada com actual_copy_generated, os posts
    # sao gerados juntos via Claude. Esta funcao e chamada em separado pelo roadmap,
    # entao faz uma segunda chamada focada em posts.
    api_key = api_key or ANTHROPIC_API_KEY
    if not api_key:
        print("  [warn] ANTHROPIC_API_KEY nao definida — fallback para social_strategy padrao")
        from roadmap_agent import build_social_strategy as _orig_social
        return _orig_social(briefing, blueprint, active_platforms, insights, awareness_level)

    user_msg, meta = build_context_from_blueprint(
        blueprint=blueprint,
        briefing=briefing,
        metas=None,
        num_ads=0,
        num_social=max(4, len(active_platforms) * 2),
    )
    meta["awareness_level"] = awareness_level.get("level", 2)

    try:
        raw = call_claude(user_msg, api_key)
        result = process_claude_output(raw, meta)
        return result["social_strategy"]
    except Exception as e:
        print(f"  [warn] MPV Social System erro: {e} — usando fallback")
        try:
            import roadmap_agent as _ra
            return _ra.build_social_strategy(briefing, blueprint, active_platforms, insights, awareness_level)
        except ImportError:
            return _fallback_social_strategy(active_platforms)


def _fallback_copy_strategy(num_creatives: int, awareness_level: Dict, platforms: List[str]) -> Dict:
    """Fallback: retorna estrutura minima valida sem Claude."""
    return {
        "tone": "emocional_empatico",
        "awareness_level": {
            "level": awareness_level.get("level", 2),
            "level_key": awareness_level.get("level_key", "problem_aware"),
            "description": awareness_level.get("description", ""),
            "headline_strategy": awareness_level.get("headline_strategy", ""),
        },
        "value_equation_applied": {"dream_outcome": "", "offer_name": ""},
        "grand_slam_offer": {"core_offer_name": "", "bonus_count": 0, "guarantee_type": "incondicional"},
        "creatives": [],
        "lp_copy": {"headline": "", "subheadline": "", "sections": [], "price_anchoring": ""},
        "video_scripts": {},
        "qc_passed": "0/0",
        "specialist_routing": "MPV Copy System — fallback (API key ausente)",
        "methodology_used": "mpv_copy_system_v1_fallback",
        "actual_copy_generated": False,
    }


def _fallback_social_strategy(platforms: List[str]) -> Dict:
    """Fallback: retorna estrutura minima valida sem Claude."""
    return {
        "archetype": {"primary": {"name": "Heroi"}, "secondary": None},
        "content_pillars": [],
        "identity_prism": {},
        "distinctive_assets": [],
        "movement_content": [],
        "suggested_posts": [],
        "platform_benchmarks": {},
        "narrative_templates_used": [],
        "total_posts_suggested": 0,
        "methodology_used": "mpv_social_system_v1_fallback",
        "actual_copy_generated": False,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# MODO URL — RUNNER
# ═══════════════════════════════════════════════════════════════════════════════

def run_url_mode(
    company: str,
    segment: str,
    url: str,
    social: str,
    briefing_text: str,
    num_ads: int,
    num_social: int,
    api_key: str,
    dry_run: bool = False,
    client_id: Optional[str] = None,
    output_path: str = "",
) -> Dict:
    """Executa o agente no modo URL."""
    t0 = time.time()
    run_id = str(uuid.uuid4())

    print(f"\n{'='*60}")
    print(f"  MPV COPY SYSTEM — Modo URL")
    print(f"  Empresa: {company} | Segmento: {segment}")
    print(f"  Ads: {num_ads} | Social: {num_social} | Dry Run: {dry_run}")
    print(f"{'='*60}\n")

    user_msg, metadata = build_context_from_url(
        company, segment, url, social, briefing_text, num_ads, num_social
    )

    sb = _get_supabase() if not dry_run and _SUPABASE_AVAILABLE and SUPABASE_URL else None
    if sb:
        _log_start(sb, client_id, run_id, "url")

    print("[1/3] Chamando Claude (MPV Copy System — 5 camadas)...")
    try:
        raw = call_claude(user_msg, api_key)
        print(f"  Ads gerados: {len(raw.get('ads', []))} | Posts gerados: {len(raw.get('social_posts', []))}")
    except Exception as e:
        print(f"  [ERRO] {e}")
        if sb:
            _log_fail(sb, run_id, str(e))
        raise

    print("[2/3] Processando e aplicando QC Kennedy...")
    result = process_claude_output(raw, metadata)

    copy   = result["copy_strategy"]
    social = result["social_strategy"]
    ads    = copy.get("creatives", [])
    posts  = social.get("suggested_posts", [])

    passed = sum(1 for a in ads if a.get("qc_passed")) + sum(1 for p in posts if p.get("qc_passed"))
    total  = len(ads) + len(posts)
    print(f"  QC: {passed}/{total} aprovados | Score medio: {sum(a.get('qc_score',0) for a in ads+posts) / max(total,1):.1f}/10")

    # Montar record para Supabase
    record = {
        "id": run_id,
        "client_id": client_id,
        "mode": "url",
        "company_name": company,
        "segment": segment,
        "site_url": url,
        "social_url": social,
        "payload": json.dumps(result, ensure_ascii=False, default=str),
        "num_ads": len(ads),
        "num_social_posts": len(posts),
        "qc_passed": f"{passed}/{total}",
        "agent_version": AGENT_VERSION,
        "created_at": now_iso(),
    }

    if dry_run:
        print("[3/3] [DRY RUN] Nao gravando no Supabase.")
    elif sb:
        print("[3/3] Gravando em client_copy_hybrid...")
        try:
            sb.table(GOLD_TABLE).insert(record).execute()
            _log_complete(sb, run_id, 1, f"{company}: {len(ads)} ads, {len(posts)} posts. QC: {passed}/{total}")
            print(f"  Gravado: {run_id[:8]}...")
        except Exception as e:
            print(f"  [ERRO Supabase] {e}")
            _log_fail(sb, run_id, str(e))

    duration_s = time.time() - t0
    print(f"\n{'='*60}")
    print(f"  Concluido em {duration_s:.1f}s")
    print(f"  QC: {passed}/{total} aprovados")
    print(f"{'='*60}\n")

    if output_path:
        import pathlib as _pl
        flat = {
            "ads": result.get("copy_strategy", {}).get("creatives", []),
            "social_posts": result.get("social_strategy", {}).get("suggested_posts", []),
            "lp_headline": result.get("copy_strategy", {}).get("lp_copy", {}).get("headline", ""),
            "lp_subheadline": result.get("copy_strategy", {}).get("lp_copy", {}).get("subheadline", ""),
            "lp_sections": result.get("copy_strategy", {}).get("lp_copy", {}).get("sections", []),
            "vsl_hook": result.get("copy_strategy", {}).get("video_scripts", {}).get("vsl_rmbc", {}).get("relate_hook", ""),
            "vsl_mechanism": result.get("copy_strategy", {}).get("video_scripts", {}).get("vsl_rmbc", {}).get("mechanism_pitch", ""),
        }
        _pl.Path(output_path).write_text(json.dumps(flat, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        print(f"  Resultado gravado: {output_path}")

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# MODO BLUEPRINT — RUNNER
# ═══════════════════════════════════════════════════════════════════════════════

def run_blueprint_mode(
    client_id: str,
    num_ads: int,
    num_social: int,
    api_key: str,
    dry_run: bool = False,
    output_path: str = "",
) -> Dict:
    """Executa o agente no modo Blueprint (le dados do Supabase)."""
    t0 = time.time()
    run_id = str(uuid.uuid4())

    sb = _get_supabase()
    if not sb:
        print("ERRO: Supabase nao disponivel para modo blueprint.")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  MPV COPY SYSTEM — Modo Blueprint")
    print(f"  Client: {client_id[:8]}... | Ads: {num_ads} | Social: {num_social}")
    print(f"  Dry Run: {dry_run}")
    print(f"{'='*60}\n")

    print("[1/4] Lendo dados do Supabase...")
    blueprint = _read_blueprint(sb, client_id)
    if not blueprint:
        print("ERRO: Blueprint nao encontrada. Execute blueprint_agent.py primeiro.")
        sys.exit(1)

    briefing = _read_briefing(sb, client_id)
    if not briefing:
        print("ERRO: Briefing nao encontrado.")
        sys.exit(1)

    metas = _read_metas(sb, client_id)
    company = briefing.get("brand_name") or briefing.get("nome_marca") or "Cliente"
    print(f"  Blueprint: OK | Briefing: OK | Metas: {'OK' if metas else 'nao encontradas'}")
    print(f"  Empresa: {company}")

    if not dry_run:
        _log_start(sb, client_id, run_id, "blueprint")

    print("[2/4] Construindo contexto e chamando Claude (MPV Copy System — 5 camadas)...")
    user_msg, metadata = build_context_from_blueprint(
        blueprint, briefing, metas, num_ads, num_social
    )

    try:
        raw = call_claude(user_msg, api_key)
        print(f"  Ads gerados: {len(raw.get('ads', []))} | Posts gerados: {len(raw.get('social_posts', []))}")
    except Exception as e:
        print(f"  [ERRO] {e}")
        _log_fail(sb, run_id, str(e))
        raise

    print("[3/4] Processando e aplicando QC Kennedy...")
    result = process_claude_output(raw, metadata)

    copy   = result["copy_strategy"]
    social = result["social_strategy"]
    ads    = copy.get("creatives", [])
    posts  = social.get("suggested_posts", [])

    passed = sum(1 for a in ads if a.get("qc_passed")) + sum(1 for p in posts if p.get("qc_passed"))
    total  = len(ads) + len(posts)
    print(f"  QC: {passed}/{total} aprovados | Score medio: {sum(a.get('qc_score',0) for a in ads+posts) / max(total,1):.1f}/10")

    record = {
        "id": run_id,
        "client_id": client_id,
        "mode": "blueprint",
        "company_name": company,
        "payload": json.dumps(result, ensure_ascii=False, default=str),
        "num_ads": len(ads),
        "num_social_posts": len(posts),
        "qc_passed": f"{passed}/{total}",
        "agent_version": AGENT_VERSION,
        "created_at": now_iso(),
    }

    if dry_run:
        print("[4/4] [DRY RUN] Nao gravando no Supabase.")
        _print_sample_creatives(ads, posts)
    else:
        print("[4/4] Gravando em client_copy_hybrid...")
        try:
            sb.table(GOLD_TABLE).insert(record).execute()
            _log_complete(sb, run_id, 1, f"{company}: {len(ads)} ads, {len(posts)} posts. QC: {passed}/{total}")
            print(f"  Gravado: {run_id[:8]}...")
        except Exception as e:
            print(f"  [ERRO Supabase] {e}")
            _log_fail(sb, run_id, str(e))

    duration_s = time.time() - t0
    print(f"\n{'='*60}")
    print(f"  Concluido em {duration_s:.1f}s")
    print(f"  QC: {passed}/{total} aprovados")
    print(f"{'='*60}\n")

    if output_path:
        import pathlib as _pl
        flat = {
            "ads": result.get("copy_strategy", {}).get("creatives", []),
            "social_posts": result.get("social_strategy", {}).get("suggested_posts", []),
            "lp_headline": result.get("copy_strategy", {}).get("lp_copy", {}).get("headline", ""),
            "lp_subheadline": result.get("copy_strategy", {}).get("lp_copy", {}).get("subheadline", ""),
            "lp_sections": result.get("copy_strategy", {}).get("lp_copy", {}).get("sections", []),
            "vsl_hook": result.get("copy_strategy", {}).get("video_scripts", {}).get("vsl_rmbc", {}).get("relate_hook", ""),
            "vsl_mechanism": result.get("copy_strategy", {}).get("video_scripts", {}).get("vsl_rmbc", {}).get("mechanism_pitch", ""),
        }
        _pl.Path(output_path).write_text(json.dumps(flat, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        print(f"  Resultado gravado: {output_path}")

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# PRINT HELPERS (dry-run / debug)
# ═══════════════════════════════════════════════════════════════════════════════

def _print_sample_creatives(ads: List[Dict], posts: List[Dict]):
    """Imprime uma amostra dos criativos gerados para review no dry-run."""
    print("\n" + "─" * 60)
    print("  AMOSTRA DE CRIATIVOS GERADOS")
    print("─" * 60)
    for ad in ads[:2]:
        print(f"\n[ANUNCIO {ad['id']}] {ad.get('type','').upper()} | {ad.get('framework','')} | QC: {ad.get('qc_score',0)}/10")
        print(f"  HEADLINE: {ad.get('headline_image','')[:80]}")
        print(f"  HOOK: {ad.get('hook','')[:100]}")
        print(f"  CTA: {ad.get('cta','')}")
        print(f"  LAYER TRACE: {ad.get('layer_trace','')[:100]}")
    for post in posts[:2]:
        print(f"\n[POST {post['id']}] {post.get('type','').upper()} | {post.get('narrative_template','')} | QC: {post.get('qc_score',0)}/10")
        print(f"  HOOK LINHA 1: {post.get('hook_line_1','')[:100]}")
        print(f"  CTA: {post.get('cta','')}")
        print(f"  HASHTAGS: {post.get('hashtags','')[:80]}")
    print("─" * 60)


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="MPV Copy System — Cative Intelligence Hub v3.0",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  # Modo URL
  python copy_hybrid_agent.py --mode url \\
      --company "Empresa X" --segment "Movelaria" \\
      --url "https://empresa.com.br" --social "instagram.com/empresa" \\
      --briefing "Empresa X vende moveis premium..." \\
      --num-ads 2 --num-social 2

  # Modo Blueprint
  python copy_hybrid_agent.py --mode blueprint \\
      --client-id "uuid-do-cliente" --num-ads 3 --num-social 3

  # Dry run (sem Supabase, imprime criativos no terminal)
  python copy_hybrid_agent.py --mode blueprint --client-id "uuid" --dry-run
        """,
    )

    parser.add_argument("--mode", choices=["url", "blueprint"], required=True)

    # Modo URL
    parser.add_argument("--company",   type=str, default="", help="Nome da empresa (modo url)")
    parser.add_argument("--segment",   type=str, default="", help="Segmento de mercado (modo url)")
    parser.add_argument("--url",       type=str, default="", help="URL do site (modo url)")
    parser.add_argument("--social",    type=str, default="", help="URL da rede social (modo url)")
    parser.add_argument("--briefing",  type=str, default="", help="Briefing texto (modo url)")

    # Modo Blueprint
    parser.add_argument("--client-id", type=str, default="", help="UUID do cliente (modo blueprint)")

    # Comuns
    parser.add_argument("--num-ads",    type=int, default=2, help="Numero de anuncios a gerar (padrao: 2)")
    parser.add_argument("--num-social", type=int, default=2, help="Numero de posts a gerar (padrao: 2)")
    parser.add_argument("--api-key",    type=str, default="", help="Anthropic API Key (padrao: env ANTHROPIC_API_KEY)")
    parser.add_argument("--dry-run",    action="store_true", help="Simula sem gravar no Supabase")
    parser.add_argument("--output",     type=str, default="", help="Caminho para gravar resultado JSON achatado")

    args = parser.parse_args()

    api_key = args.api_key or ANTHROPIC_API_KEY
    if not api_key:
        print("ERRO: Defina ANTHROPIC_API_KEY no ambiente ou use --api-key.")
        sys.exit(1)

    if args.mode == "url":
        if not args.company or not args.briefing:
            print("ERRO: --company e --briefing sao obrigatorios no modo url.")
            sys.exit(1)
        run_url_mode(
            company=args.company,
            segment=args.segment or "Nao informado",
            url=args.url or "",
            social=args.social or "",
            briefing_text=args.briefing,
            num_ads=args.num_ads,
            num_social=args.num_social,
            api_key=api_key,
            dry_run=args.dry_run,
            output_path=args.output,
        )
    else:  # blueprint
        if not args.client_id:
            print("ERRO: --client-id e obrigatorio no modo blueprint.")
            sys.exit(1)
        run_blueprint_mode(
            client_id=args.client_id,
            num_ads=args.num_ads,
            num_social=args.num_social,
            api_key=api_key,
            dry_run=args.dry_run,
            output_path=args.output,
        )


if __name__ == "__main__":
    main()
