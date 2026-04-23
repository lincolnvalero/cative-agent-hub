"""
Agente Blueprint — Cative Intelligence Hub v3.0
================================================
Planta baixa estrategica do cliente. Unifica metricas historicas,
briefing, metas e concorrencia em um diagnostico SWOT numerico.

Squad Knowledge Injected:
  - Brand Squad: Kapferer Identity Prism auto-detection
  - Brand Squad: Byron Sharp Distinctive Assets suggestions
  - Brand Squad: Brand Archetype Detection (enhanced keyword mapping)
  - Advisory Board: Enhanced SWOT with platform diversification & positioning
  - Enhanced payload: brand_identity_prism, brand_archetypes,
    distinctive_assets_suggestions, positioning_assessment,
    awareness_level_estimate (Schwartz)

Execucao sob demanda pelo estrategista (nao roda via cron).

Uso:
    python blueprint_agent.py                        # todos os clientes ativos
    python blueprint_agent.py --client-id UUID       # um cliente especifico
    python blueprint_agent.py --dry-run              # simula sem escrever
"""

import argparse
import os
import re
import sys
import json
import statistics
from datetime import datetime, timezone, date, timedelta
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
except ImportError:
    pass

try:
    from supabase import create_client, Client
except ImportError:
    print("ERRO: pip install supabase")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════════

_AI_URL_DEFAULT = "https://zuivephnbtnmgoydcwws.supabase.co"
_AI_KEY_DEFAULT = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inp1aXZlcGhuYnRubWdveWRjd3dzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzM4MDA3ODAsImV4cCI6MjA4OTM3Njc4MH0.JsjgaLvldu-kAvEqds553u5ryR-vqQqYR6WJcDe3bpQ"

SUPABASE_URL = os.environ.get("SUPABASE_URL",
               os.environ.get("ADINSIGHTS_SUPABASE_URL", _AI_URL_DEFAULT))
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY",
               os.environ.get("ADINSIGHTS_SUPABASE_KEY", _AI_KEY_DEFAULT))
AGENT_NAME = "Blueprint"
AGENT_VERSION = "3.0.0"
GOLD_TABLE = "client_blueprints"

# Conexão lazy — validada em main() se não for dry-run
supabase: Client | None = None
if SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as _e:
        print(f"AVISO: Supabase indisponível: {_e}")


# ═══════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def safe_div(a: float, b: float, default: float = 0.0) -> float:
    return a / b if b != 0 else default


def pct_change(old: float, new: float) -> float:
    """Retorna variacao percentual entre dois valores."""
    if old == 0:
        return 0.0
    return round(((new - old) / abs(old)) * 100, 1)


def count_filled_fields(row: dict, fields: list[str]) -> tuple[int, int]:
    """Conta quantos campos de uma lista estao preenchidos."""
    filled = sum(1 for f in fields if row.get(f) not in (None, "", [], {}))
    return filled, len(fields)


def _text_lower(value) -> str:
    """Normaliza qualquer campo para string minuscula para keyword matching."""
    if value is None:
        return ""
    if isinstance(value, list):
        return " ".join(str(v) for v in value).lower()
    return str(value).lower()


def _keyword_score(text: str, keywords: list[str]) -> int:
    """Conta quantas keywords aparecem no texto."""
    return sum(1 for kw in keywords if kw in text)


# ═══════════════════════════════════════════════════════════════════
# LOGGING (agent_execution_logs)
# ═══════════════════════════════════════════════════════════════════

def log_agent_start(client_id: Optional[str], client_name: Optional[str], layers: list[str]) -> str:
    if supabase is None: return "no-db"
    try:
        row = {
            "agent_name": AGENT_NAME, "agent_type": AGENT_NAME,
            "agent_version": AGENT_VERSION, "status": "running",
            "client_id": client_id, "client_name": client_name,
            "gold_table": GOLD_TABLE, "records_inserted": 0,
            "layers_read": layers,
            "input_summary": f"Gerando Blueprint para {client_name or 'batch'} — {date.today().isoformat()}",
            "output_summary": None, "error": None, "metadata": {},
            "started_at": now_iso(), "finished_at": None,
        }
        result = supabase.table("agent_execution_logs").insert(row).execute()
        return result.data[0]["id"] if result.data else "no-id"
    except Exception:
        return "no-db"


def log_agent_complete(log_id: str, records: int, summary: str):
    if supabase is None or log_id in ("no-db", "no-id"): return
    try:
        supabase.table("agent_execution_logs").update({
            "status": "completed", "finished_at": now_iso(),
            "records_inserted": records, "output_summary": summary,
        }).eq("id", log_id).execute()
    except Exception:
        pass


def log_agent_fail(log_id: str, error: str):
    if supabase is None or log_id in ("no-db", "no-id"): return
    try:
        supabase.table("agent_execution_logs").update({
            "status": "failed", "finished_at": now_iso(), "error": error,
        }).eq("id", log_id).execute()
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════════════
# DATA READERS
# ═══════════════════════════════════════════════════════════════════

def _sb_read(table: str, query_fn):
    if supabase is None: return []
    try:
        result = query_fn(supabase.table(table))
        return result.data or []
    except Exception as _e:
        print(f"  [AVISO] Leitura {table}: {_e}")
        return []


def get_active_clients() -> list[dict]:
    return _sb_read("clients", lambda t: t.select("id, company_name, segment, status").eq("status", "ativo").execute())


def read_briefing(client_id: str) -> Optional[dict]:
    rows = _sb_read("client_briefings", lambda t: t.select("*").eq("client_id", client_id).order("updated_at", desc=True).limit(1).execute())
    return rows[0] if rows else None


def read_metrics(client_id: str) -> list[dict]:
    return _sb_read("platform_metrics", lambda t: t.select("*").eq("client_id", client_id).order("period_date", desc=False).execute())


def read_campaign_metrics(client_id: str) -> list[dict]:
    return _sb_read("campaign_custom_metrics", lambda t: t.select("*").eq("client_id", client_id).order("created_at", desc=True).limit(100).execute())


def read_metas(client_id: str) -> Optional[dict]:
    rows = _sb_read("mpv_simulations", lambda t: t.select("*").eq("client_id", client_id).order("created_at", desc=True).limit(1).execute())
    return rows[0] if rows else None


def read_funnel(client_id: str) -> list[dict]:
    return _sb_read("client_logbook_entries", lambda t: t.select("*").eq("client_id", client_id).order("created_at", desc=True).limit(5).execute())


def read_competitors(client_id: str) -> list[dict]:
    # competitor_channels uses competitor_id FK; fetch via competitors table
    try:
        if not supabase:
            return []
        comp_rows = supabase.table("competitors").select("id").eq("client_id", client_id).execute()
        comp_ids = [r["id"] for r in (comp_rows.data or [])]
        if not comp_ids:
            return []
        rows = supabase.table("competitor_channels").select("*").in_("competitor_id", comp_ids).limit(10).execute()
        return rows.data or []
    except Exception:
        return []


def read_analyst_insights(client_id: str) -> list[dict]:
    return _sb_read("analyst_weekly_insights", lambda t: t.select("*").eq("client_id", client_id).order("created_at", desc=True).limit(5).execute())


def read_previous_blueprints(client_id: str) -> list[dict]:
    return _sb_read("client_blueprints", lambda t: t.select("*").eq("client_id", client_id).order("created_at", desc=True).execute())


# ═══════════════════════════════════════════════════════════════════
# BRAND SQUAD — Kapferer Identity Prism
# ═══════════════════════════════════════════════════════════════════

def detect_brand_identity(briefing: Optional[dict]) -> dict:
    """
    Auto-detects the 6 facets of Kapferer's Identity Prism from briefing fields.

    Facets:
      Physique     — tangible/visual brand characteristics
      Personality  — brand character derived from tone and differentials
      Culture      — values and mission that drive the brand
      Relationship — how the brand connects with its customers
      Reflection   — aspirational image of the target audience
      Self-Image   — how the customer feels when using the brand
    """
    prism = {
        "physique": "Nao identificado — preencher descricao visual da marca no briefing.",
        "personality": "Nao identificado — preencher diferenciais no briefing.",
        "culture": "Nao identificado — preencher missao e valores no briefing.",
        "relationship": "Nao identificado — preencher como resolve e canais de venda no briefing.",
        "reflection": "Nao identificado — preencher descricao do publico-alvo no briefing.",
        "self_image": "Nao identificado — preencher problemas resolvidos no briefing.",
    }

    if not briefing:
        return prism

    # --- Physique: visual/tangible brand traits ---
    # Derive from market_position, differentials, main_products
    physique_parts = []
    market_pos = briefing.get("market_position", "")
    if market_pos:
        physique_parts.append(f"Posicionamento: {market_pos}")
    products = briefing.get("main_products", "")
    if products:
        prod_text = products if isinstance(products, str) else ", ".join(products)
        physique_parts.append(f"Produtos principais: {prod_text}")
    if physique_parts:
        prism["physique"] = ". ".join(physique_parts) + "."

    # --- Personality: tone derived from differentials keywords ---
    differentials = _text_lower(briefing.get("differentials", ""))
    if differentials:
        tone_map = {
            "inovacao": "inovadora", "tecnologia": "tecnologica",
            "premium": "sofisticada", "exclusiv": "exclusiva",
            "acessivel": "acessivel", "popular": "popular",
            "rapido": "agil", "eficien": "eficiente",
            "criativ": "criativa", "modern": "moderna",
            "tradic": "tradicional", "confi": "confiavel",
            "humano": "humanizada", "proximo": "proxima",
        }
        detected_traits = []
        for keyword, trait in tone_map.items():
            if keyword in differentials:
                detected_traits.append(trait)
        if detected_traits:
            prism["personality"] = f"Tom de marca: {', '.join(detected_traits[:4])}."
        else:
            prism["personality"] = f"Diferenciais declarados: {briefing.get('differentials', '')}."

    # --- Culture: mission + values ---
    mission = briefing.get("mission", "")
    values = briefing.get("values", "")
    culture_parts = []
    if mission:
        culture_parts.append(f"Missao: {mission}")
    if values:
        val_text = values if isinstance(values, str) else ", ".join(values)
        culture_parts.append(f"Valores: {val_text}")
    if culture_parts:
        prism["culture"] = ". ".join(culture_parts) + "."

    # --- Relationship: how_solves + sales_channels ---
    how_solves = briefing.get("how_solves", "")
    sales_channels = briefing.get("sales_channels", "")
    rel_parts = []
    if how_solves:
        rel_parts.append(f"Entrega de valor: {how_solves}")
    if sales_channels:
        ch_text = sales_channels if isinstance(sales_channels, str) else ", ".join(sales_channels)
        rel_parts.append(f"Canais: {ch_text}")
    if rel_parts:
        prism["relationship"] = ". ".join(rel_parts) + "."

    # --- Reflection: aspirational image from target_audience_description ---
    audience = briefing.get("target_audience_description", "")
    if audience:
        prism["reflection"] = f"Publico aspiracional: {audience}"

    # --- Self-Image: emotional state from problems_solved ---
    problems = briefing.get("problems_solved", "")
    if problems:
        prism["self_image"] = f"O cliente se ve como alguem que supera: {problems}"

    return prism


# ═══════════════════════════════════════════════════════════════════
# BRAND SQUAD — Byron Sharp Distinctive Assets
# ═══════════════════════════════════════════════════════════════════

def suggest_distinctive_assets(briefing: Optional[dict], segment: Optional[str]) -> list[dict]:
    """
    Suggests distinctive brand assets the brand should develop or reinforce,
    following Byron Sharp's 'How Brands Grow' framework.

    Categories: color, tagline, visual_style, audio, mascot, typography, pattern.
    """
    suggestions = []

    # Universal suggestions applicable to all brands
    suggestions.append({
        "category": "color",
        "suggestion": "Definir 1-2 cores proprietarias que sejam distintas dos concorrentes do segmento.",
        "priority": "alta",
        "rationale": "Cores sao o ativo distintivo mais rapido de construir e mais facil de manter consistente.",
    })

    suggestions.append({
        "category": "typography",
        "suggestion": "Adotar uma tipografia display proprietaria ou customizada para headlines.",
        "priority": "media",
        "rationale": "Tipografia consistente aumenta reconhecimento em 15-20% segundo estudos de brand tracking.",
    })

    # Segment-specific suggestions
    segment_lower = _text_lower(segment)

    if any(kw in segment_lower for kw in ["saude", "clinica", "medic", "odonto", "estetica"]):
        suggestions.append({
            "category": "visual_style",
            "suggestion": "Usar fotografia real de resultados (antes/depois) com tratamento visual padronizado.",
            "priority": "alta",
            "rationale": "Segmento saude depende de prova social visual — padronizar o tratamento cria ativo.",
        })
        suggestions.append({
            "category": "tagline",
            "suggestion": "Criar tagline focada em transformacao pessoal (nao em procedimento tecnico).",
            "priority": "media",
            "rationale": "Pacientes compram resultado emocional, nao procedimento.",
        })

    elif any(kw in segment_lower for kw in ["imobili", "constru", "engenharia", "arquitet"]):
        suggestions.append({
            "category": "visual_style",
            "suggestion": "Padronizar renders/fotos de empreendimentos com identidade visual fixa (cores, tipografia overlay).",
            "priority": "alta",
            "rationale": "Imobiliario depende de reconhecimento visual em portais e redes sociais.",
        })

    elif any(kw in segment_lower for kw in ["educa", "escola", "curso", "treinamento"]):
        suggestions.append({
            "category": "mascot",
            "suggestion": "Considerar personagem/avatar educacional que represente a marca.",
            "priority": "media",
            "rationale": "Educacao tem alta retencao de mascotes — facilita reconhecimento em conteudo.",
        })

    elif any(kw in segment_lower for kw in ["tecnologia", "saas", "software", "app"]):
        suggestions.append({
            "category": "pattern",
            "suggestion": "Criar pattern/motivo geometrico unico para uso em backgrounds e materiais.",
            "priority": "media",
            "rationale": "Tech brands se diferenciam por linguagem visual abstrata e consistente.",
        })

    elif any(kw in segment_lower for kw in ["aliment", "restaur", "gastronomia", "food"]):
        suggestions.append({
            "category": "audio",
            "suggestion": "Desenvolver sonic branding (som curto de 3-5s para reels e videos).",
            "priority": "media",
            "rationale": "Food content e altamente audiovisual — sonic branding aumenta recall em video.",
        })

    # Briefing-driven suggestions
    if briefing:
        differentials = _text_lower(briefing.get("differentials", ""))
        if "premium" in differentials or "luxo" in differentials or "exclusiv" in differentials:
            suggestions.append({
                "category": "visual_style",
                "suggestion": "Adotar fotografia dark/moody com alta producao — reforcar premium.",
                "priority": "alta",
                "rationale": "Posicionamento premium exige codigos visuais de luxo consistentes.",
            })

        how_solves = _text_lower(briefing.get("how_solves", ""))
        if "atendimento" in how_solves or "suporte" in how_solves or "consultoria" in how_solves:
            suggestions.append({
                "category": "tagline",
                "suggestion": "Criar tagline que destaque o relacionamento proximo e personalizado.",
                "priority": "media",
                "rationale": "Se o diferencial e atendimento, a tagline deve refletir isso.",
            })

    return suggestions


# ═══════════════════════════════════════════════════════════════════
# BRAND SQUAD — Brand Archetype Detection (Enhanced)
# ═══════════════════════════════════════════════════════════════════

# Archetype keyword mapping with Portuguese terms
ARCHETYPE_KEYWORDS = {
    "Mago": ["inovacao", "tecnologia", "transformacao", "transformar", "revolucion",
             "disrupt", "futuro", "digital", "inteligencia", "solucao"],
    "Sabio": ["conhecimento", "educacao", "dados", "informacao", "aprendizado",
              "pesquisa", "ciencia", "analise", "consultoria", "metodologia"],
    "Cuidador": ["cuidado", "saude", "bem-estar", "protecao", "seguranca",
                 "acolhimento", "empatia", "paciente", "familia", "qualidade de vida"],
    "Heroi": ["resultado", "performance", "conquista", "superacao", "meta",
              "desempenho", "lider", "competitiv", "vencer", "crescimento"],
    "Criador": ["criativ", "design", "arte", "personaliz", "original",
                "exclusiv", "handmade", "artesanal", "autoral", "customiz"],
    "Explorador": ["liberdade", "aventura", "explorar", "descobrir", "viagem",
                   "experiencia", "autonomia", "independen", "novo", "desbrav"],
    "Amante": ["luxo", "premium", "exclusiv", "desejo", "prazer",
               "sensorial", "elegancia", "sofistic", "charme", "beleza"],
    "Colega": ["comunidade", "familia", "igualdade", "pertencimento", "grupo",
               "time", "colabor", "junto", "parceria", "acessivel"],
    "Inocente": ["simpl", "puro", "natural", "organic", "honest",
                 "transparen", "genuino", "autentic", "verdade", "limpo"],
    "Bobo da Corte": ["divertido", "humor", "alegria", "entretenimento", "leve",
                      "descontraid", "irreverente", "engracad", "piada", "festa"],
    "Governante": ["control", "autorid", "poder", "status", "tradicao",
                   "estabilidade", "prestig", "referencia", "lideranc", "institucional"],
    "Rebelde": ["rebel", "quebr", "regra", "revolucion", "diferente",
                "ousadia", "contra", "ruptura", "provocat", "disrupt"],
}


def detect_archetypes(briefing: Optional[dict]) -> list[dict]:
    """
    Detects brand archetypes based on keyword matching across briefing fields.
    Returns a ranked list of archetypes with scores.
    Default fallback: [Heroi, Sabio] if no keywords match.
    """
    if not briefing:
        return [
            {"archetype": "Heroi", "score": 0, "reason": "Default — sem briefing disponivel."},
            {"archetype": "Sabio", "score": 0, "reason": "Default — sem briefing disponivel."},
        ]

    # Build combined text from all relevant briefing fields
    search_fields = [
        "differentials", "mission", "vision", "values", "market_position",
        "how_solves", "problems_solved", "main_products", "company_history",
        "target_audience_description", "main_reason", "growth_status",
    ]
    combined_text = " ".join(_text_lower(briefing.get(f, "")) for f in search_fields)

    # Score each archetype
    scores: dict[str, int] = {}
    for archetype, keywords in ARCHETYPE_KEYWORDS.items():
        score = _keyword_score(combined_text, keywords)
        if score > 0:
            scores[archetype] = score

    if not scores:
        return [
            {"archetype": "Heroi", "score": 0, "reason": "Default — nenhuma keyword detectada."},
            {"archetype": "Sabio", "score": 0, "reason": "Default — nenhuma keyword detectada."},
        ]

    # Sort by score descending, take top 2-3
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    result = []
    for archetype, score in ranked[:3]:
        matched_kws = [kw for kw in ARCHETYPE_KEYWORDS[archetype] if kw in combined_text]
        result.append({
            "archetype": archetype,
            "score": score,
            "reason": f"Keywords detectadas: {', '.join(matched_kws[:5])}",
        })

    return result


# ═══════════════════════════════════════════════════════════════════
# ADVISORY BOARD — Positioning Assessment
# ═══════════════════════════════════════════════════════════════════

def assess_positioning(briefing: Optional[dict], competitors: list[dict],
                       kpis: dict, segment: Optional[str]) -> str:
    """
    Brief positioning analysis combining brand data with competitive landscape.
    """
    parts = []

    if not briefing:
        return "Posicionamento nao avaliavel — briefing ausente."

    differentials = briefing.get("differentials", "")
    market_pos = briefing.get("market_position", "")
    audience = briefing.get("target_audience_description", "")

    # 1. Positioning clarity
    if differentials and market_pos and audience:
        parts.append("Triangulo de posicionamento completo (diferencial + mercado + publico).")
    elif differentials:
        missing = []
        if not market_pos:
            missing.append("posicao de mercado")
        if not audience:
            missing.append("publico-alvo")
        parts.append(f"Posicionamento parcial — falta definir: {', '.join(missing)}.")
    else:
        parts.append("Posicionamento fragilizado — diferenciais nao declarados no briefing.")

    # 2. Competitive density
    if competitors:
        parts.append(f"{len(competitors)} concorrente(s) mapeados — pressao competitiva {'alta' if len(competitors) > 5 else 'moderada'}.")
    else:
        parts.append("Nenhum concorrente mapeado — risco de desconhecer ameacas.")

    # 3. Platform diversification
    platforms = kpis.get("platforms", [])
    if len(platforms) == 1:
        parts.append(f"Concentracao em {platforms[0]} — risco de dependencia de plataforma unica.")
    elif len(platforms) >= 3:
        parts.append(f"Boa diversificacao ({', '.join(platforms)}) — reduz risco de plataforma.")

    return " ".join(parts)


# ═══════════════════════════════════════════════════════════════════
# ADVISORY BOARD — Schwartz Awareness Level Estimate
# ═══════════════════════════════════════════════════════════════════

def estimate_awareness_level(briefing: Optional[dict], kpis: dict,
                              monthly_data: list[dict]) -> dict:
    """
    Estimates the Eugene Schwartz awareness level of the brand's audience.

    Levels (1-5):
      1 - Unaware: audience doesn't know they have a problem
      2 - Problem-Aware: knows the problem, not the solution
      3 - Solution-Aware: knows solutions exist, not the brand
      4 - Product-Aware: knows the brand, hasn't decided
      5 - Most Aware: knows and trusts the brand

    Estimation uses: CTR (high = more aware), conversion rates, brand
    search data if available, maturity phase, and briefing signals.
    """
    level = 2  # Default: problem-aware (most common in paid media)
    signals = []

    avg_ctr = kpis.get("avg_ctr", 0)
    avg_cpl = kpis.get("avg_cpl", 0)
    total_conversions = kpis.get("total_conversions", 0)
    months = kpis.get("months_analyzed", 0)

    # High CTR suggests audience recognizes the brand or solution
    if avg_ctr > 3.0:
        level = max(level, 4)
        signals.append(f"CTR alto ({avg_ctr:.1f}%) indica reconhecimento de marca.")
    elif avg_ctr > 1.5:
        level = max(level, 3)
        signals.append(f"CTR moderado ({avg_ctr:.1f}%) indica awareness de solucao.")

    # Long history with growing conversions suggests product/brand awareness
    if months > 6 and total_conversions > 100:
        level = max(level, 3)
        signals.append(f"{total_conversions} conversoes em {months} meses — base ja conhece a marca.")

    # Briefing signals
    if briefing:
        market_pos = _text_lower(briefing.get("market_position", ""))
        growth = _text_lower(briefing.get("growth_status", ""))
        if "lider" in market_pos or "referencia" in market_pos:
            level = max(level, 4)
            signals.append("Posicionamento de lideranca declarado no briefing.")
        if "inicial" in growth or "lanc" in growth or "novo" in growth:
            level = min(level, 2)
            signals.append("Operacao em fase inicial — audiencia provavelmente problem-aware.")

    level_names = {
        1: "Unaware",
        2: "Problem-Aware",
        3: "Solution-Aware",
        4: "Product-Aware",
        5: "Most Aware",
    }

    level_descriptions = {
        1: "Publico nao sabe que tem o problema. Comunicacao deve educar sobre a dor.",
        2: "Publico reconhece o problema mas nao conhece solucoes. Comunicacao deve apresentar a solucao.",
        3: "Publico conhece solucoes genericas mas nao a marca. Comunicacao deve diferenciar.",
        4: "Publico conhece a marca mas ainda nao decidiu. Comunicacao deve converter com prova social.",
        5: "Publico conhece e confia na marca. Comunicacao deve reter e upsell.",
    }

    return {
        "level": level,
        "name": level_names.get(level, "Unknown"),
        "description": level_descriptions.get(level, ""),
        "signals": signals,
    }


# ═══════════════════════════════════════════════════════════════════
# ANALYSIS ENGINE
# ═══════════════════════════════════════════════════════════════════

BRIEFING_FIELDS = [
    "company_history", "mission", "vision", "values", "market_position",
    "growth_status", "main_reason", "differentials", "target_audience_description",
    "main_products", "problems_solved", "how_solves", "campaign_segments",
    "campaign_locations", "average_ticket", "current_monthly_revenue",
    "ideal_monthly_revenue", "annual_sales_dates", "worst_periods",
]


def compute_confidence(briefing: Optional[dict], metrics: list[dict],
                       metas: Optional[dict], funnel: list[dict]) -> float:
    """Calcula score de confianca da blueprint (0.00 — 1.00)."""
    score = 0.50

    # +0.20 se briefing existe e >= 60% preenchido
    if briefing:
        filled, total = count_filled_fields(briefing, BRIEFING_FIELDS)
        if total > 0 and (filled / total) >= 0.60:
            score += 0.20
        else:
            score += 0.10  # briefing existe mas incompleto

    # +0.20 se > 3 meses de metricas
    unique_months = set()
    for m in metrics:
        ps = m.get("period_date", "")
        if ps:
            unique_months.add(ps[:7])  # YYYY-MM
    if len(unique_months) > 3:
        score += 0.20
    elif len(unique_months) > 0:
        score += 0.10

    # +0.05 se metas existem
    if metas:
        score += 0.05

    # +0.05 se funil existe
    if funnel:
        score += 0.05

    return round(min(score, 1.00), 3)


def aggregate_monthly(metrics: list[dict]) -> list[dict]:
    """Agrega metricas por mes (YYYY-MM)."""
    monthly: dict[str, dict] = {}

    for m in metrics:
        ps = m.get("period_date", "")
        if not ps:
            continue
        month_key = ps[:7]  # "YYYY-MM"

        if month_key not in monthly:
            monthly[month_key] = {"spend": 0, "conversions": 0, "clicks": 0, "impressions": 0}

        monthly[month_key]["spend"] += float(m.get("spend", m.get("total_spend", 0)) or 0)
        monthly[month_key]["conversions"] += int(m.get("conversions", m.get("total_conversions", 0)) or 0)
        monthly[month_key]["clicks"] += int(m.get("clicks", m.get("total_clicks", 0)) or 0)
        monthly[month_key]["impressions"] += int(m.get("impressions", m.get("total_impressions", 0)) or 0)
        # also track leads and roas from raw rows for better CPL calc
        monthly[month_key].setdefault("leads", 0)
        monthly[month_key]["leads"] += int(m.get("leads", 0) or 0)
        monthly[month_key].setdefault("roas_sum", 0.0)
        monthly[month_key].setdefault("roas_count", 0)
        roas_val = float(m.get("roas", 0) or 0)
        if roas_val > 0:
            monthly[month_key]["roas_sum"] += roas_val
            monthly[month_key]["roas_count"] += 1

    result = []
    for month_key in sorted(monthly.keys()):
        d = monthly[month_key]
        leads_or_conv = d["leads"] if d["leads"] > 0 else d["conversions"]
        cpl = safe_div(d["spend"], leads_or_conv)
        ctr = safe_div(d["clicks"], d["impressions"]) * 100
        roas = safe_div(d["roas_sum"], d["roas_count"]) if d.get("roas_count", 0) > 0 else safe_div(d["conversions"] * 100, d["spend"])
        result.append({
            "month": month_key,
            "spend": round(d["spend"], 2),
            "conversions": leads_or_conv,
            "cpl": round(cpl, 2),
            "roas": round(roas, 2),
            "ctr": round(ctr, 2),
        })

    return result


def detect_maturity_phase(monthly_data: list[dict]) -> str:
    """Classifica fase de maturidade do cliente."""
    if len(monthly_data) < 2:
        return "startup"

    # Analisar ultimos 6 meses (ou todo historico se < 6)
    recent = monthly_data[-min(6, len(monthly_data)):]
    cpls = [m["cpl"] for m in recent if m["cpl"] > 0]

    if len(cpls) < 2:
        return "startup"

    # Calcular tendencia via regressao linear simples
    n = len(cpls)
    x_mean = (n - 1) / 2
    y_mean = statistics.mean(cpls)
    numerator = sum((i - x_mean) * (cpls[i] - y_mean) for i in range(n))
    denominator = sum((i - x_mean) ** 2 for i in range(n))
    slope = safe_div(numerator, denominator)

    # Variacao percentual da tendencia
    pct = safe_div(slope * n, y_mean) * 100

    if pct < -5:
        return "growth"    # CPL caindo = crescimento
    elif pct > 5:
        return "decline"   # CPL subindo = declinio
    else:
        return "plateau"   # Estavel


def build_swot(monthly_data: list[dict], metas: Optional[dict],
               briefing: Optional[dict], competitors: list[dict],
               metrics: list[dict]) -> dict:
    """Monta SWOT numerica com analise de diversificacao e posicionamento."""
    strengths = []
    weaknesses = []
    opportunities = []
    threats = []

    if not monthly_data:
        return {"strengths": strengths, "weaknesses": weaknesses,
                "opportunities": opportunities, "threats": threats}

    # KPIs recentes (ultimo mes)
    last = monthly_data[-1]
    avg_cpl = statistics.mean([m["cpl"] for m in monthly_data if m["cpl"] > 0]) if monthly_data else 0
    avg_ctr = statistics.mean([m["ctr"] for m in monthly_data if m["ctr"] > 0]) if monthly_data else 0

    # --- STRENGTHS ---
    if avg_ctr > 1.5:
        strengths.append({
            "text": f"CTR medio de {avg_ctr:.1f}% — acima da media de mercado",
            "metric": "ctr", "value": round(avg_ctr, 2)
        })

    if metas:
        cpl_meta = float(metas.get("cpl_meta", 0) or 0)
        if cpl_meta > 0 and avg_cpl < cpl_meta:
            strengths.append({
                "text": f"CPL R${avg_cpl:.0f} abaixo da meta R${cpl_meta:.0f}",
                "metric": "cpl", "value": round(avg_cpl, 2)
            })

    # Tendencia positiva nos ultimos 3 meses
    if len(monthly_data) >= 3:
        last3 = monthly_data[-3:]
        if last3[-1]["conversions"] > last3[0]["conversions"]:
            growth = pct_change(last3[0]["conversions"], last3[-1]["conversions"])
            if growth > 10:
                strengths.append({
                    "text": f"Conversoes crescendo {growth:.0f}% nos ultimos 3 meses",
                    "metric": "conversions", "value": last3[-1]["conversions"], "trend": "up", "pct": growth
                })

    # Brand strength: briefing completeness
    if briefing:
        filled, total = count_filled_fields(briefing, BRIEFING_FIELDS)
        fill_pct = round((filled / total) * 100) if total > 0 else 0
        if fill_pct >= 80:
            strengths.append({
                "text": f"Briefing {fill_pct}% preenchido — base solida para estrategia",
                "metric": "briefing_completeness", "value": fill_pct
            })

    # --- WEAKNESSES ---
    if metas:
        cpl_meta = float(metas.get("cpl_meta", 0) or 0)
        if cpl_meta > 0 and avg_cpl > cpl_meta:
            gap = pct_change(cpl_meta, avg_cpl)
            weaknesses.append({
                "text": f"CPL R${avg_cpl:.0f} esta {gap:.0f}% acima da meta R${cpl_meta:.0f}",
                "metric": "cpl", "value": round(avg_cpl, 2), "trend": "up", "pct": gap
            })

    # CPL subindo nos ultimos 3 meses
    if len(monthly_data) >= 3:
        last3 = monthly_data[-3:]
        cpls = [m["cpl"] for m in last3 if m["cpl"] > 0]
        if len(cpls) >= 2 and cpls[-1] > cpls[0]:
            pct_up = pct_change(cpls[0], cpls[-1])
            if pct_up > 10:
                weaknesses.append({
                    "text": f"CPL crescendo {pct_up:.0f}% nos ultimos 3 meses",
                    "metric": "cpl", "trend": "up", "pct": pct_up
                })

    # Brand weakness: no differentials defined
    if briefing and not briefing.get("differentials"):
        weaknesses.append({
            "text": "Diferenciais da marca nao definidos no briefing — risco de comunicacao generica",
            "metric": "brand_clarity", "value": 0
        })

    # Platform concentration weakness
    platforms_used = set()
    for m in metrics:
        p = m.get("platform", "")
        if p:
            platforms_used.add(p.lower())
    if len(platforms_used) == 1:
        weaknesses.append({
            "text": f"100% do investimento em {list(platforms_used)[0]} — alto risco de dependencia",
            "metric": "platform_concentration", "value": 1
        })

    # --- OPPORTUNITIES --- (Enhanced platform universe)
    all_platforms = {"meta", "google", "tiktok", "pinterest", "linkedin", "youtube"}
    unused = all_platforms - platforms_used
    for p in sorted(unused):
        opportunities.append({
            "text": f"{p.capitalize()} nao explorado — oportunidade de diversificacao",
            "platform": p
        })

    # Brand positioning opportunity
    if briefing:
        audience = briefing.get("target_audience_description", "")
        if audience and len(platforms_used) <= 2:
            opportunities.append({
                "text": "Publico-alvo definido + poucas plataformas = potencial de expansao multicanal",
                "metric": "multichannel_potential"
            })

    # --- THREATS ---
    # Frequencia alta (se disponivel nos dados de campanha)
    for m in metrics:
        freq = m.get("frequency")
        if freq and float(freq) > 3.5:
            threats.append({
                "text": f"Frequencia media em {float(freq):.1f} — audiencias saturando",
                "metric": "frequency", "value": float(freq)
            })
            break  # apenas um alerta de frequencia

    # Concorrentes agressivos
    if competitors:
        threats.append({
            "text": f"{len(competitors)} concorrente(s) mapeados — monitorar movimentacoes",
            "metric": "competitors", "value": len(competitors)
        })

    # Platform algorithm dependency
    if len(platforms_used) <= 1 and any(m.get("total_spend", 0) for m in metrics):
        threats.append({
            "text": "Dependencia de algoritmo unico — mudancas de plataforma impactam diretamente",
            "metric": "algorithm_risk",
        })

    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "opportunities": opportunities,
        "threats": threats,
    }


def build_meta_comparison(monthly_data: list[dict], metas: Optional[dict]) -> Optional[dict]:
    """Compara metricas reais vs metas do MPV."""
    if not metas or not monthly_data:
        return None

    cpls = [m["cpl"] for m in monthly_data if m["cpl"] > 0]
    roas_vals = [m["roas"] for m in monthly_data if m["roas"] > 0]

    cpl_actual = statistics.mean(cpls) if cpls else 0
    roas_actual = statistics.mean(roas_vals) if roas_vals else 0

    cpl_meta = float(metas.get("cpl_meta", 0) or 0)
    roas_meta = float(metas.get("roas_meta", 0) or 0)

    return {
        "cpl_meta": cpl_meta,
        "cpl_actual": round(cpl_actual, 2),
        "cpl_gap_pct": round(pct_change(cpl_meta, cpl_actual), 1) if cpl_meta > 0 else 0,
        "roas_meta": roas_meta,
        "roas_actual": round(roas_actual, 2),
        "roas_gap_pct": round(pct_change(roas_meta, roas_actual), 1) if roas_meta > 0 else 0,
    }


def build_evolution_notes(previous_blueprints: list[dict], current_kpis: dict) -> tuple[Optional[str], Optional[str]]:
    """Gera notas de evolucao comparando com blueprint anterior."""
    if not previous_blueprints:
        return None, None

    prev = previous_blueprints[0]
    prev_id = prev["id"]
    prev_payload = prev.get("content", {})
    prev_kpis = prev_payload.get("kpis", {})

    notes = []

    # Comparar CPL
    prev_cpl = prev_kpis.get("avg_cpl", 0)
    curr_cpl = current_kpis.get("avg_cpl", 0)
    if prev_cpl > 0 and curr_cpl > 0:
        delta = pct_change(prev_cpl, curr_cpl)
        direction = "caiu" if delta < 0 else "subiu"
        notes.append(f"CPL {direction} {abs(delta):.0f}% vs blueprint anterior (R${prev_cpl:.0f} → R${curr_cpl:.0f})")

    # Comparar ROAS
    prev_roas = prev_kpis.get("avg_roas", 0)
    curr_roas = current_kpis.get("avg_roas", 0)
    if prev_roas > 0 and curr_roas > 0:
        delta = pct_change(prev_roas, curr_roas)
        direction = "subiu" if delta > 0 else "caiu"
        notes.append(f"ROAS {direction} {abs(delta):.0f}% vs blueprint anterior ({prev_roas:.1f}x → {curr_roas:.1f}x)")

    # Comparar fase de maturidade
    prev_phase = prev_payload.get("maturity_phase", "")
    # nota: fase atual sera comparada no caller

    evolution_text = " | ".join(notes) if notes else "Sem mudancas significativas vs blueprint anterior."
    return prev_id, evolution_text


# ═══════════════════════════════════════════════════════════════════
# DIAGNOSIS GENERATOR
# ═══════════════════════════════════════════════════════════════════

def generate_diagnosis(maturity_phase: str, monthly_data: list[dict],
                       metas: Optional[dict], briefing: Optional[dict],
                       evolution_notes: Optional[str]) -> str:
    """Gera texto de diagnostico em portugues."""
    months = len(monthly_data)

    phase_names = {
        "growth": "crescimento",
        "plateau": "plato (estabilidade)",
        "decline": "declinio",
        "startup": "fase inicial",
    }
    phase_label = phase_names.get(maturity_phase, maturity_phase)

    total_spend = sum(m["spend"] for m in monthly_data)
    total_conv = sum(m["conversions"] for m in monthly_data)
    avg_cpl = safe_div(total_spend, total_conv)

    parts = [
        f"Cliente em fase de {phase_label} com {months} meses de historico analisado.",
        f"Investimento total no periodo: R${total_spend:,.0f} com {total_conv:,} conversoes (CPL medio R${avg_cpl:.0f}).",
    ]

    if metas:
        cpl_meta = float(metas.get("cpl_meta", 0) or 0)
        if cpl_meta > 0:
            gap = pct_change(cpl_meta, avg_cpl)
            if avg_cpl <= cpl_meta:
                parts.append(f"CPL dentro da meta (R${avg_cpl:.0f} vs meta R${cpl_meta:.0f} — {abs(gap):.0f}% abaixo).")
            else:
                parts.append(f"CPL acima da meta em {gap:.0f}% (R${avg_cpl:.0f} vs meta R${cpl_meta:.0f}).")

    if evolution_notes:
        parts.append(f"Evolucao: {evolution_notes}")

    if not briefing:
        parts.append("ATENCAO: Briefing nao preenchido — diagnostico baseado apenas em metricas.")

    return " ".join(parts)


def generate_summary_for_client(maturity_phase: str, monthly_data: list[dict],
                                 metas: Optional[dict]) -> str:
    """Gera versao simplificada para apresentar ao cliente."""
    if not monthly_data:
        return "Ainda nao ha dados suficientes para gerar um resumo."

    total_conv = sum(m["conversions"] for m in monthly_data)
    total_spend = sum(m["spend"] for m in monthly_data)
    avg_cpl = safe_div(total_spend, total_conv)
    months = len(monthly_data)

    phase_msgs = {
        "growth": "Sua operacao esta em crescimento consistente.",
        "plateau": "Sua operacao esta estavel — momento ideal para otimizar e escalar.",
        "decline": "Identificamos pontos de atencao que precisam de ajustes na estrategia.",
        "startup": "Operacao em fase inicial — estamos construindo a base de dados.",
    }

    msg = phase_msgs.get(maturity_phase, "")
    msg += f" Nos ultimos {months} meses, geramos {total_conv:,} conversoes com um custo medio de R${avg_cpl:.0f} por lead."

    if metas:
        cpl_meta = float(metas.get("cpl_meta", 0) or 0)
        if cpl_meta > 0:
            if avg_cpl <= cpl_meta:
                msg += " Os resultados estao dentro da meta estabelecida."
            else:
                msg += " Estamos trabalhando para trazer o custo por lead de volta para a meta."

    return msg


# ═══════════════════════════════════════════════════════════════════
# MAIN BLUEPRINT BUILDER
# ═══════════════════════════════════════════════════════════════════

def build_blueprint(client_id: str, client_name: str,
                    segment: Optional[str] = None, dry_run: bool = False) -> dict:
    """Constroi a Blueprint completa para um cliente, com squad knowledge."""

    # --- 1. Ler todas as fontes ---
    layers_read = []

    briefing = read_briefing(client_id)
    if briefing:
        layers_read.append("L1")

    funnel = read_funnel(client_id)
    if funnel:
        layers_read.append("L2")

    metrics = read_metrics(client_id)
    campaigns = read_campaign_metrics(client_id)
    if metrics or campaigns:
        layers_read.append("L3")

    competitors = read_competitors(client_id)
    if competitors:
        layers_read.append("L7")

    insights = read_analyst_insights(client_id)
    if insights:
        layers_read.append("L10")

    metas = read_metas(client_id)
    if metas:
        layers_read.append("CRM")

    previous_blueprints = read_previous_blueprints(client_id)

    # --- 2. Core Processing ---
    monthly_data = aggregate_monthly(metrics)
    maturity_phase = detect_maturity_phase(monthly_data)
    confidence = compute_confidence(briefing, metrics, metas, funnel)

    # KPIs agregados
    total_spend = sum(m["spend"] for m in monthly_data)
    total_conv = sum(m["conversions"] for m in monthly_data)
    avg_cpl = safe_div(total_spend, total_conv)
    cpls = [m["cpl"] for m in monthly_data if m["cpl"] > 0]
    roas_vals = [m["roas"] for m in monthly_data if m["roas"] > 0]
    ctrs = [m["ctr"] for m in monthly_data if m["ctr"] > 0]

    platforms_used = set()
    for m in metrics:
        p = m.get("platform", "")
        if p:
            platforms_used.add(p.lower())

    kpis = {
        "avg_cpl": round(statistics.mean(cpls), 2) if cpls else 0,
        "avg_roas": round(statistics.mean(roas_vals), 2) if roas_vals else 0,
        "avg_ctr": round(statistics.mean(ctrs), 2) if ctrs else 0,
        "total_spend": round(total_spend, 2),
        "total_conversions": total_conv,
        "months_analyzed": len(monthly_data),
        "platforms": sorted(platforms_used),
    }

    # Per-platform breakdown (similar to Intelligence360 Performance page)
    _pb: dict = {}
    for m in metrics:
        p = (m.get("platform") or "").lower().strip()
        if not p:
            continue
        if p not in _pb:
            _pb[p] = {"spend": 0.0, "leads": 0, "clicks": 0, "impressions": 0,
                      "roas_sum": 0.0, "roas_count": 0}
        _pb[p]["spend"] += float(m.get("spend", 0) or 0)
        _leads = int(m.get("leads", 0) or 0) or int(m.get("conversions", 0) or 0)
        _pb[p]["leads"] += _leads
        _pb[p]["clicks"] += int(m.get("clicks", 0) or 0)
        _pb[p]["impressions"] += int(m.get("impressions", 0) or 0)
        _roas = float(m.get("roas", 0) or 0)
        if _roas > 0:
            _pb[p]["roas_sum"] += _roas
            _pb[p]["roas_count"] += 1

    platform_breakdown = {}
    for p, d in _pb.items():
        platform_breakdown[p] = {
            "spend": round(d["spend"], 2),
            "total_leads": d["leads"],
            "clicks": d["clicks"],
            "impressions": d["impressions"],
            "cpl": round(safe_div(d["spend"], d["leads"]), 2) if d["leads"] > 0 else 0,
            "ctr": round(safe_div(d["clicks"], d["impressions"]) * 100, 2) if d["impressions"] > 0 else 0,
            "avg_roas": round(safe_div(d["roas_sum"], d["roas_count"]), 2) if d["roas_count"] > 0 else 0,
        }
    kpis["platform_breakdown"] = platform_breakdown

    # SWOT (enhanced with brand + platform diversification)
    swot = build_swot(monthly_data, metas, briefing, competitors, metrics)
    meta_comparison = build_meta_comparison(monthly_data, metas)

    # Evolucao
    prev_id, evolution_notes = build_evolution_notes(previous_blueprints, kpis)

    # Diagnostico textual
    diagnosis = generate_diagnosis(maturity_phase, monthly_data, metas, briefing, evolution_notes)
    summary_for_client = generate_summary_for_client(maturity_phase, monthly_data, metas)

    # Data range
    dates = [m.get("period_date", "") for m in metrics if m.get("period_date")]
    data_range = {
        "from": min(dates) if dates else None,
        "to": max(dates) if dates else None,
    }

    # --- 3. Squad Knowledge Processing ---

    # Brand Squad: Kapferer Identity Prism
    brand_identity_prism = detect_brand_identity(briefing)

    # Brand Squad: Archetype Detection
    brand_archetypes = detect_archetypes(briefing)

    # Brand Squad: Byron Sharp Distinctive Assets
    distinctive_assets = suggest_distinctive_assets(briefing, segment)

    # Advisory Board: Positioning Assessment
    positioning = assess_positioning(briefing, competitors, kpis, segment)

    # Advisory Board: Schwartz Awareness Level
    awareness = estimate_awareness_level(briefing, kpis, monthly_data)

    # --- 4. Montar payload ---
    period = date.today().strftime("%Y-%m")

    payload = {
        # Core diagnostics (original)
        "diagnosis": diagnosis,
        "maturity_phase": maturity_phase,
        "strengths": swot["strengths"],
        "weaknesses": swot["weaknesses"],
        "opportunities": swot["opportunities"],
        "threats": swot["threats"],
        "kpis": kpis,
        "meta_comparison": meta_comparison,
        "monthly_trend": monthly_data,
        "summary_for_client": summary_for_client,
        "layers_analyzed": layers_read,
        "data_range": data_range,
        "previous_blueprint_id": prev_id,
        "evolution_notes": evolution_notes,
        # Squad-enhanced fields
        "brand_identity_prism": brand_identity_prism,
        "brand_archetypes": brand_archetypes,
        "distinctive_assets_suggestions": distinctive_assets,
        "positioning_assessment": positioning,
        "awareness_level_estimate": awareness,
        # Metadata
        "generated_at": now_iso(),
    }

    # Incorpora metadados dentro do content (colunas reais da tabela: content, title, version, generated_by)
    payload["period"] = period
    payload["confidence"] = confidence
    record = {
        "client_id": client_id,
        "title": f"Blueprint Estratégico — {client_name} ({period})",
        "content": payload,
        "version": len(previous_blueprints) + 1,
        "status": "draft",
        "generated_by": f"blueprint_agent v{AGENT_VERSION}",
    }

    if dry_run:
        print(f"\n[DRY-RUN] Blueprint para {client_name}:")
        print(f"  Confidence: {confidence}")
        print(f"  Fase: {maturity_phase}")
        print(f"  Layers: {layers_read}")
        print(f"  KPIs: CPL={kpis['avg_cpl']}, ROAS={kpis['avg_roas']}, Meses={kpis['months_analyzed']}")
        print(f"  Blueprints anteriores: {len(previous_blueprints)}")
        print(f"  Brand Archetypes: {[a['archetype'] for a in brand_archetypes]}")
        print(f"  Awareness Level: {awareness['name']} (L{awareness['level']})")
        print(f"  Distinctive Assets: {len(distinctive_assets)} sugestoes")
        print(f"  Positioning: {positioning[:80]}...")
        print(f"BLUEPRINT_JSON_RESULT:{json.dumps(record, ensure_ascii=False, default=str)}")
        return record

    # --- 5. Log + Escrita ---
    log_id = log_agent_start(client_id, client_name, layers_read)

    archetype_names = ", ".join(a["archetype"] for a in brand_archetypes[:2])
    summary = (
        f"Blueprint v{len(previous_blueprints) + 1} gerada para {client_name}. "
        f"Fase: {maturity_phase}, Confidence: {confidence}, "
        f"CPL: R${kpis['avg_cpl']:.0f}, ROAS: {kpis['avg_roas']:.1f}x, "
        f"{kpis['months_analyzed']} meses analisados. "
        f"Arquetipos: {archetype_names}. "
        f"Awareness: {awareness['name']}."
    )

    if supabase is None:
        print(f"  [AVISO] Supabase não conectado — blueprint gerado sem salvar no banco.")
        print(f"  [OK] {summary}")
        print(f"BLUEPRINT_JSON_RESULT:{json.dumps(record, ensure_ascii=False, default=str)}")
        return record

    try:
        result = supabase.table(GOLD_TABLE).insert(record).execute()
        blueprint_id = result.data[0]["id"] if result.data else "unknown"
        log_agent_complete(log_id, 1, summary)
        print(f"  [OK] Blueprint #{blueprint_id[:8]} — {summary}")
        print(f"BLUEPRINT_JSON_RESULT:{json.dumps(record, ensure_ascii=False, default=str)}")
        return record

    except Exception as e:
        log_agent_fail(log_id, str(e))
        print(f"  [AVISO] Não foi possível salvar no banco: {e}")
        print(f"  Blueprint gerado com sucesso (sem persistência).")
        print(f"BLUEPRINT_JSON_RESULT:{json.dumps(record, ensure_ascii=False, default=str)}")
        return record


# ═══════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Agente Blueprint — Cative Intelligence Hub")
    parser.add_argument("--client-id", type=str, help="UUID de um cliente especifico")
    parser.add_argument("--client-name", type=str, help="Nome do cliente (fallback sem banco)")
    parser.add_argument("--client-segment", type=str, help="Segmento do cliente (fallback)")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem escrever no banco")
    args = parser.parse_args()

    print("=" * 60)
    print("  AGENTE BLUEPRINT — Cative Intelligence Hub v3.0")
    print(f"  Squad Knowledge: Brand + Advisory Board")
    print(f"  {now_iso()}")
    print("=" * 60)

    if args.client_id:
        # Modo single client — tenta ler do banco; fallback usa args passados pelo hub
        clients_data = _sb_read("clients", lambda t: t.select("id, company_name, segment").eq("id", args.client_id).execute())
        if clients_data:
            clients = clients_data
        else:
            clients = [{"id": args.client_id,
                        "company_name": args.client_name or args.client_id[:8],
                        "segment": args.client_segment}]
    else:
        # Modo batch — todos os clientes ativos
        clients = get_active_clients()
        if not clients:
            print("Nenhum cliente ativo encontrado.")
            sys.exit(0)

    print(f"\nProcessando {len(clients)} cliente(s)...\n")

    success = 0
    failed = 0

    for c in clients:
        cid = c["id"]
        cname = c.get("company_name", "Sem nome")
        csegment = c.get("segment", None)
        print(f"[{success + failed + 1}/{len(clients)}] {cname}...")

        try:
            build_blueprint(cid, cname, segment=csegment, dry_run=args.dry_run)
            success += 1
        except Exception as e:
            failed += 1
            print(f"  [FALHA] {e}")

    print(f"\n{'=' * 60}")
    print(f"  Concluido: {success} sucesso, {failed} falha(s)")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
