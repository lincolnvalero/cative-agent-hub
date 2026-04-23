#!/usr/bin/env python3
"""
Agente Roadmap v3.0 — Cative Intelligence Hub
==============================================
Squad-Enhanced: Copy Squad + Hormozi Squad + Brand Squad + Storytelling Squad + Traffic Masters + Movement Squad

Dois outputs encadeados:
  1. Roadmap Estrategico -> client_roadmaps_estrategicos
  2. Roadmap Operacional -> client_roadmaps_operacionais

Requer Blueprint existente.

Uso:
  python roadmap_agent.py --client-id "UUID" --quarter "Q2-2026"
  python roadmap_agent.py --client-id "UUID"
  python roadmap_agent.py
  python roadmap_agent.py --dry-run
"""

import argparse
import json
import math
import os
import sys
import time
import uuid
from datetime import datetime, date, timedelta
from typing import Any, Dict, List, Optional, Tuple

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
except ImportError:
    pass

# ─── Supabase ────────────────────────────────────────────────────────────────
try:
    from supabase import create_client, Client
except ImportError:
    print("ERRO: pip install supabase")
    sys.exit(1)

# ─── Carrega .env local se existir ───────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

_AI_URL_DEFAULT = "https://zuivephnbtnmgoydcwws.supabase.co"
_AI_KEY_DEFAULT = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inp1aXZlcGhuYnRubWdveWRjd3dzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzM4MDA3ODAsImV4cCI6MjA4OTM3Njc4MH0.JsjgaLvldu-kAvEqds553u5ryR-vqQqYR6WJcDe3bpQ"

SUPABASE_URL              = os.environ.get("SUPABASE_URL",
                            os.environ.get("ADINSIGHTS_SUPABASE_URL", _AI_URL_DEFAULT))
SUPABASE_SERVICE_ROLE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY",
                            os.environ.get("ADINSIGHTS_SUPABASE_KEY", _AI_KEY_DEFAULT))
ANTHROPIC_API_KEY         = os.environ.get("ANTHROPIC_API_KEY", "")

# Conexão lazy — não bloqueia em dry-run nem sem service role key
sb: Client | None = None
if SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY:
    try:
        sb = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)
    except Exception as _e:
        print(f"AVISO: Supabase indisponível: {_e}")

# ─── MPV Copy System — importa o agente hibrido se disponivel ────────────────
try:
    from copy_hybrid_agent import (
        build_hybrid_copy_strategy,
        build_hybrid_social_strategy,
    )
    _HYBRID_AVAILABLE = True
except ImportError:
    _HYBRID_AVAILABLE = False
    print("[warn] copy_hybrid_agent nao encontrado — usando metodologia padrao Copy 2.0 / Social 2.0")

# ═══════════════════════════════════════════════════════════════════════════════
# CONSTANTS — v3.0 Squad-Enhanced
# ═══════════════════════════════════════════════════════════════════════════════

AGENT_NAME_ESTRATEGICO = "roadmap-estrategico-v3"
AGENT_NAME_OPERACIONAL = "roadmap-operacional-v3"
AGENT_VERSION = "3.0.0"
LAYERS_ESTRATEGICO = ["Blueprint", "L1", "L3", "L10", "CRM"]
LAYERS_OPERACIONAL = ["Roadmap Estrategico", "L1"]

# ─── Niveis de Consciencia — Eugene Schwartz (Copy Squad) ─────────────────────

SCHWARTZ_AWARENESS_LEVELS = {
    "unaware": {
        "description": "Nao sabe que tem o problema. Precisa de pattern interrupt e historia envolvente.",
        "headline_strategy": "Historia, curiosidade, pattern interrupt — nunca mencionar produto diretamente",
        "frameworks": ["Hook-Story-Offer", "PASTOR"],
        "specialists": ["Eugene Schwartz", "Jim Rutz"],
        "copy_approach": "Abrir com narrativa que espelha a vida do leitor, revelar o problema gradualmente, criar 'aha moment' antes de qualquer oferta.",
    },
    "problem_aware": {
        "description": "Sabe do problema, nao da solucao. Precisa de empatia e agitacao.",
        "headline_strategy": "Empatia e agitacao — nomear a dor com as palavras do publico",
        "frameworks": ["PAS", "BAB", "PASTOR", "SPIN"],
        "specialists": ["Gary Halbert", "John Carlton"],
        "copy_approach": "Validar o sentimento, amplificar consequencias de nao agir, introduzir a categoria de solucao sem vender.",
    },
    "solution_aware": {
        "description": "Sabe que solucoes existem, nao conhece seu produto. Precisa de mecanismo unico.",
        "headline_strategy": "Mecanismo unico ou big idea — diferenciar-se pela abordagem, nao pelo resultado",
        "frameworks": ["AIDA", "StoryBrand", "QUEST"],
        "specialists": ["David Ogilvy", "Todd Brown"],
        "copy_approach": "Apresentar o mecanismo unico que torna sua solucao diferente, provar com dados e logica, posicionar contra alternativas.",
    },
    "product_aware": {
        "description": "Conhece o produto, nao esta convencido. Precisa de diferenciacao e prova.",
        "headline_strategy": "Diferenciacao e prova — resultados especificos, cases reais, comparativos",
        "frameworks": ["FAB", "4Ps", "PPCS", "StoryBrand"],
        "specialists": ["Joe Sugarman", "Gary Bencivenga"],
        "copy_approach": "Empilhar provas (cases, numeros, depoimentos), demolir objecoes uma a uma, criar senso de 'porque agora'.",
    },
    "most_aware": {
        "description": "Conhece o produto, so quer a oferta certa. Precisa de preco, urgencia, deal.",
        "headline_strategy": "Preco, oferta, urgencia — ir direto ao ponto com escassez real",
        "frameworks": ["Hook-Story-Offer", "4Ps", "SLAP"],
        "specialists": ["Dan Kennedy", "Russell Brunson"],
        "copy_approach": "Headline direta com oferta, stack de valor visivel, deadline real, bonus exclusivo, garantia agressiva.",
    },
}

# ─── Copy Chief Routing — por Meio de Distribuicao (Copy Squad) ───────────────

COPY_CHIEF_ROUTING = {
    "sales_letter": {
        "frameworks": ["PASTOR", "RMBC", "StoryBrand"],
        "specialists": ["Gary Halbert", "Stefan Georgi", "Dan Kennedy"],
    },
    "vsl": {
        "frameworks": ["RMBC", "Hook-Story-Offer", "PASTOR"],
        "specialists": ["Stefan Georgi", "Todd Brown", "Frank Kern"],
    },
    "email_sequence": {
        "frameworks": ["PASTOR", "PAS", "Hook-Story-Offer"],
        "specialists": ["Andre Chaperon", "Ben Settle", "Gary Halbert"],
    },
    "landing_page": {
        "frameworks": ["StoryBrand", "4Ps", "PPCS"],
        "specialists": ["Dan Kennedy", "Russell Brunson", "Joe Sugarman"],
    },
    "ad_copy": {
        "frameworks": ["PAS", "SLAP", "Hook-Story-Offer"],
        "specialists": ["Gary Halbert", "Dan Kennedy", "John Carlton"],
    },
    "social_post": {
        "frameworks": ["Hook-Story-Offer", "BAB", "PAS"],
        "specialists": ["Dan Koe", "Ben Settle", "Russell Brunson"],
    },
}

# ─── Copy Frameworks — 12 Originais + 3 Novos (Copy Squad + Hormozi Squad) ───

COPY_FRAMEWORKS = {
    "AIDA": {
        "name": "AIDA",
        "structure": "Atencao -> Interesse -> Desejo -> Acao",
        "best_for": "qualquer estagio, versatil",
    },
    "PAS": {
        "name": "PAS",
        "structure": "Problema -> Agitacao -> Solucao",
        "best_for": "conversao, remocao de objecoes",
    },
    "BAB": {
        "name": "BAB",
        "structure": "Antes -> Depois -> Ponte",
        "best_for": "transformacao, resultados",
    },
    "FAB": {
        "name": "FAB",
        "structure": "Caracteristicas -> Vantagens -> Beneficios",
        "best_for": "produtos com features",
    },
    "4Ps": {
        "name": "4Ps",
        "structure": "Promessa -> Prova -> Proposta -> Push",
        "best_for": "high-involvement purchases",
    },
    "PASTOR": {
        "name": "PASTOR",
        "structure": "Problema -> Amplificar -> Story -> Transformacao -> Oferta -> Response",
        "best_for": "storytelling longo",
    },
    "QUEST": {
        "name": "QUEST",
        "structure": "Qualificar -> Entender -> Educar -> Estimular -> Transicao",
        "best_for": "lead gen, educacao",
    },
    "SLAP": {
        "name": "SLAP",
        "structure": "Stop -> Look -> Act -> Purchase",
        "best_for": "atencao rapida, ads",
    },
    "Hook-Story-Offer": {
        "name": "Hook-Story-Offer",
        "structure": "Gancho -> Historia -> Oferta",
        "best_for": "social media, retargeting",
    },
    "PPCS": {
        "name": "PPCS",
        "structure": "Problema -> Promessa -> Credibilidade -> Solucao",
        "best_for": "posicionamento",
    },
    "StoryBrand": {
        "name": "StoryBrand",
        "structure": "Heroi (cliente) -> Problema -> Guia (marca) -> Plano -> CTA -> Sucesso/Fracasso",
        "best_for": "brand messaging, LPs",
    },
    "SPIN": {
        "name": "SPIN",
        "structure": "Situacao -> Problema -> Implicacao -> Necessidade-payoff",
        "best_for": "B2B, high-ticket",
    },
    # === NOVOS — Copy Squad + Hormozi Squad ===
    "RMBC": {
        "name": "RMBC",
        "structure": "Relate (2-4min) -> Mechanism (3-5min) -> Benefits (4-6min) -> Close (3-5min)",
        "best_for": "VSL, video sales letter, webinar pitch",
    },
    "Grand_Slam_Offer_Copy": {
        "name": "Grand Slam Offer Copy",
        "structure": "Listar obstaculos -> Criar solucao por obstaculo -> Stack de valor -> Engenharia de garantia -> Nomear oferta",
        "best_for": "oferta irresistivel, high-ticket, lancamento",
    },
    "Save_the_Cat": {
        "name": "Save the Cat",
        "structure": "Abertura -> Tema declarado -> Setup -> Catalisador -> Debate -> Break into Two -> Diversao -> Midpoint -> Bad guys close in -> All is lost -> Dark night -> Break into Three -> Finale -> Imagem final",
        "best_for": "narrativa longa, branded content, VSL emocional",
    },
}

# ─── Equacao de Valor — Hormozi (Hormozi Squad) ──────────────────────────────

VALUE_EQUATION = {
    "formula": "Valor = (Resultado dos Sonhos x Probabilidade de Conquista) / (Demora x Esforco)",
    "components": {
        "dream_outcome": {
            "direction": "aumentar",
            "description": "O cenario ideal que o cliente alcanca — quanto mais vivido e especifico, maior o valor percebido.",
            "tactics": [
                "Descrever resultado em detalhes sensoriais (ver, sentir, ouvir)",
                "Usar numeros concretos (R$, %, kg, dias)",
                "Mostrar status social resultante (o que os outros vao pensar/dizer)",
                "Contrastar com a realidade atual para amplificar o gap",
                "Usar linguagem do cliente, nao jargao tecnico",
            ],
        },
        "perceived_likelihood": {
            "direction": "aumentar",
            "description": "A probabilidade percebida de que o resultado vai acontecer com ESTA solucao.",
            "tactics": [
                "Cases com numeros reais e nomes (com autorizacao)",
                "Garantia que remove risco (devolvemos se nao X em Y dias)",
                "Credenciais e autoridade do especialista",
                "Mecanismo unico explicado (por QUE funciona, nao so O QUE faz)",
                "Demonstracao ao vivo ou prova visual (antes/depois)",
            ],
        },
        "time_delay": {
            "direction": "reduzir",
            "description": "O tempo percebido entre a compra e o resultado. Quanto menor, maior o valor.",
            "tactics": [
                "Quick wins nos primeiros 24-72h (resultado parcial imediato)",
                "Marcos intermediarios visiveis (dia 7, dia 14, dia 30)",
                "Linguagem temporal agressiva ('na primeira sessao', 'em 3 dias')",
                "Eliminar etapas desnecessarias do processo",
                "Onboarding instantaneo (acesso imediato, sem espera)",
            ],
        },
        "effort_sacrifice": {
            "direction": "reduzir",
            "description": "O esforco e sacrificio percebido para alcancar o resultado. Quanto menor, maior o valor.",
            "tactics": [
                "Done-for-you sempre que possivel",
                "Templates, checklists, scripts prontos",
                "Linguagem 'sem X' (sem dieta, sem cirurgia, sem aprender tech)",
                "Comparar com alternativas mais trabalhosas",
                "Suporte humano que elimina friccao (concierge, grupo VIP)",
            ],
        },
    },
}

# ─── Estagios do Funil ───────────────────────────────────────────────────────

FUNNEL_STAGES = [
    {"id": "topo_consciencia", "name": "Topo - Consciencia", "focus": "awareness, alcance"},
    {"id": "topo_interesse", "name": "Topo - Interesse", "focus": "educacao, curiosidade"},
    {"id": "meio_consideracao", "name": "Meio - Consideracao", "focus": "comparativo, prova social"},
    {"id": "meio_intencao", "name": "Meio - Intencao", "focus": "urgencia, remocao de objecoes"},
    {"id": "fundo_avaliacao", "name": "Fundo - Avaliacao", "focus": "credibilidade, desconto"},
    {"id": "fundo_conversao", "name": "Fundo - Conversao", "focus": "oferta limitada, CTA direto"},
]

# ─── Tipos de Criativo ───────────────────────────────────────────────────────

CREATIVE_TYPES = [
    "static", "carousel", "video_15s", "video_30s",
    "stories", "reels", "banner", "infographic",
]

# ─── Abordagens de Copy ──────────────────────────────────────────────────────

COPY_APPROACHES = [
    "dor", "beneficio", "prova_social", "urgencia", "curiosidade",
    "autoridade", "transformacao", "exclusividade", "novidade",
    "reciprocidade", "afeicao",
]

# ─── Gatilhos Mentais ────────────────────────────────────────────────────────

MENTAL_TRIGGERS = [
    "escassez", "urgencia", "autoridade", "prova_social", "reciprocidade",
    "novidade", "exclusividade", "fomo", "curiosidade", "compromisso",
    "afeicao",
]

# ─── Tons de Voz ─────────────────────────────────────────────────────────────

TONES_OF_VOICE = [
    "formal_profissional", "informal_descontraido", "amigavel_acolhedor",
    "urgente_direto", "aspiracional_inspirador", "tecnico_educativo",
    "humoristico_leve", "emocional_empatico",
]

# ─── 10 Regras de QC — Dan Kennedy (Copy Squad) ─────────────────────────────

KENNEDY_QC_RULES = [
    {
        "rule": "1. Existe UMA grande ideia clara?",
        "check": "Se o leitor so pudesse lembrar uma coisa, qual seria? Se nao esta obvio, reescreva a headline.",
    },
    {
        "rule": "2. A headline e tao forte que funciona sozinha?",
        "check": "Teste: cole a headline sem o corpo. Gera curiosidade/desejo suficiente para clicar? Se nao, e fraca.",
    },
    {
        "rule": "3. A primeira frase leva a segunda?",
        "check": "Cada frase deve criar um 'escorregador'. Se o leitor pode parar sem perder nada, o copy esta frouxo.",
    },
    {
        "rule": "4. Tem prova suficiente para cada claim?",
        "check": "Para cada promessa, deve haver pelo menos 1 prova (numero, case, depoimento, demonstracao).",
    },
    {
        "rule": "5. As objecoes foram demolidas antes do CTA?",
        "check": "Listar top 5 objecoes do publico. Todas devem estar respondidas no corpo, nao no FAQ.",
    },
    {
        "rule": "6. O CTA e claro, unico e urgente?",
        "check": "Um unico proximo passo, com razao para agir agora. Multiplos CTAs diluem conversao.",
    },
    {
        "rule": "7. O copy fala sobre o LEITOR, nao sobre a marca?",
        "check": "Contar 'voce/seu' vs 'nos/nosso'. Proporcao minima: 3:1 a favor do leitor.",
    },
    {
        "rule": "8. Ha especificidade suficiente?",
        "check": "Numeros redondos parecem inventados. '347 clientes' > 'centenas de clientes'. '23 dias' > 'poucas semanas'.",
    },
    {
        "rule": "9. O risco foi invertido?",
        "check": "Garantia, trial, demonstracao gratuita — o risco deve estar na marca, nao no comprador.",
    },
    {
        "rule": "10. Voce cortou pelo menos 20% do texto?",
        "check": "Todo primeiro rascunho esta inchado. Corte adverbios, repeticoes, frases que nao empurram para o CTA.",
    },
]

# ─── Arquetipos de Marca Enhanced — Jung / Mark & Pearson (Brand Squad) ──────

BRAND_ARCHETYPES_ENHANCED = [
    {
        "name": "Heroi",
        "desire": "Dominio e conquista",
        "tone": "Desafiador, inspiracional",
        "content_attracts": "Resultados, superacao, antes/depois",
    },
    {
        "name": "Cuidador",
        "desire": "Servir e proteger",
        "tone": "Acolhedor, empatico",
        "content_attracts": "Dicas praticas, cuidado, comunidade",
    },
    {
        "name": "Amante",
        "desire": "Intimidade e conexao",
        "tone": "Sensorial, emocional",
        "content_attracts": "Estetica, experiencia, bastidores premium",
    },
    {
        "name": "Mago",
        "desire": "Transformacao",
        "tone": "Misterioso, visionario",
        "content_attracts": "Revelacoes, metodologias, 'o segredo'",
    },
    {
        "name": "Sabio",
        "desire": "Entendimento e verdade",
        "tone": "Educativo, analitico",
        "content_attracts": "Dados, estudos, explicacoes profundas",
    },
    {
        "name": "Inocente",
        "desire": "Felicidade e pureza",
        "tone": "Otimista, simples",
        "content_attracts": "Cotidiano, alegria, valores simples",
    },
    {
        "name": "Explorador",
        "desire": "Liberdade e descoberta",
        "tone": "Aventureiro, curioso",
        "content_attracts": "Novidades, bastidores, experimentos",
    },
    {
        "name": "Criador",
        "desire": "Inovar e deixar legado",
        "tone": "Expressivo, artistico",
        "content_attracts": "Processo criativo, design, craftsmanship",
    },
    {
        "name": "Governante",
        "desire": "Controle e ordem",
        "tone": "Autoritativo, premium",
        "content_attracts": "Lideranca, padrao, benchmark do setor",
    },
    {
        "name": "Colega",
        "desire": "Pertencimento",
        "tone": "Igualitario, inclusivo",
        "content_attracts": "Comunidade, humor, conteudo colaborativo",
    },
    {
        "name": "Bobo",
        "desire": "Leveza e diversao",
        "tone": "Humoristico, irreverente",
        "content_attracts": "Memes, entretenimento, criatividade leve",
    },
    {
        "name": "Sagrado",
        "desire": "Conexao espiritual",
        "tone": "Profundo, simbolico",
        "content_attracts": "Proposito, legado, impacto",
    },
]

# ─── Pilares de Conteudo com Template Narrativo (Storytelling Squad) ─────────

CONTENT_PILLARS_TEMPLATES = [
    {
        "name": "Educativo",
        "objective": "awareness+engagement",
        "pct_range": [30, 45],
        "narrative_template": "story_circle",
    },
    {
        "name": "Inspiracional",
        "objective": "engagement+retention",
        "pct_range": [15, 25],
        "narrative_template": "hero_journey",
    },
    {
        "name": "Promocional",
        "objective": "conversion",
        "pct_range": [10, 20],
        "narrative_template": "hook_story_offer",
    },
    {
        "name": "Bastidores",
        "objective": "engagement+community",
        "pct_range": [10, 20],
        "narrative_template": "story_real",
    },
    {
        "name": "Prova Social",
        "objective": "consideration+trust",
        "pct_range": [10, 15],
        "narrative_template": "relato_transformacao",
    },
    {
        "name": "Entretenimento",
        "objective": "awareness+viral",
        "pct_range": [5, 15],
        "narrative_template": "pattern_interrupt",
    },
    {
        "name": "Institucional",
        "objective": "branding",
        "pct_range": [5, 10],
        "narrative_template": "manifesto_marca",
    },
]

# ─── Conteudo de Movimento — Russell Brunson / Movement Squad ────────────────

MOVEMENT_CONTENT = [
    {
        "type": "manifesto",
        "frequency": "1x por quarter",
        "description": "Declaracao de crenca e missao da marca. Define contra o que a marca luta e pelo que existe. Publicado como carrossel, video ou artigo longo.",
    },
    {
        "type": "identidade_coletiva",
        "frequency": "2x por mes",
        "description": "Conteudo que reforça pertencimento: 'Nos somos [identidade]'. Cria linguagem propria, inside jokes, rituais do grupo. Faz o seguidor se identificar como parte de algo.",
    },
    {
        "type": "inimigo_comum",
        "frequency": "2x por mes",
        "description": "Nao e uma pessoa — e um sistema, uma crenca limitante, uma pratica ultrapassada. Une a audiencia CONTRA algo. Ex: 'O mito de que voce precisa de X para conseguir Y'.",
    },
    {
        "type": "ritual",
        "frequency": "semanal",
        "description": "Formato recorrente que a audiencia espera e reconhece. Ex: 'Dica de segunda', 'Review de sexta', 'Pergunta do dia'. Cria habito e antecipacao.",
    },
]

# ─── Plataformas Sociais com Benchmarks (Traffic Masters) ────────────────────

SOCIAL_PLATFORMS = {
    "instagram": {
        "formats": ["feed", "stories", "reels", "carrossel"],
        "posts_week": 3,
        "hashtags": "10-20",
        "benchmarks": {"ctr_avg": 0.8, "cpm_avg_brl": 25.0, "fatigue_signal": "queda de 20% no alcance em 7 dias"},
    },
    "facebook": {
        "formats": ["feed", "stories", "video"],
        "posts_week": 2,
        "hashtags": "5-10",
        "benchmarks": {"ctr_avg": 1.0, "cpm_avg_brl": 18.0, "fatigue_signal": "frequencia > 2.5 na mesma semana"},
    },
    "linkedin": {
        "formats": ["feed", "article", "carousel"],
        "posts_week": 2,
        "hashtags": "3-5",
        "benchmarks": {"ctr_avg": 0.5, "cpm_avg_brl": 45.0, "fatigue_signal": "engagement rate < 1.5% por 3 posts seguidos"},
    },
    "tiktok": {
        "formats": ["video_curto", "video_longo"],
        "posts_week": 3,
        "hashtags": "5-8",
        "benchmarks": {"ctr_avg": 1.2, "cpm_avg_brl": 12.0, "fatigue_signal": "views caem 50% vs media dos ultimos 10"},
    },
    "youtube": {
        "formats": ["video", "shorts"],
        "posts_week": 1,
        "hashtags": "5-10",
        "benchmarks": {"ctr_avg": 4.0, "cpm_avg_brl": 8.0, "fatigue_signal": "CTR de thumbnail < 3% por 3 videos"},
    },
    "pinterest": {
        "formats": ["pin", "idea_pin"],
        "posts_week": 3,
        "hashtags": "5-15",
        "benchmarks": {"ctr_avg": 0.7, "cpm_avg_brl": 10.0, "fatigue_signal": "saves/impressoes < 0.5% por 7 dias"},
    },
    "twitter": {
        "formats": ["tweet", "thread"],
        "posts_week": 5,
        "hashtags": "2-3",
        "benchmarks": {"ctr_avg": 0.9, "cpm_avg_brl": 20.0, "fatigue_signal": "engagement < 0.5% por 5 tweets seguidos"},
    },
}

# ─── Benchmarks de Performance por Plataforma (Traffic Masters) ──────────────

PLATFORM_BENCHMARKS = {
    "meta": {
        "ctr_good": 1.0,
        "ctr_great": 2.0,
        "cpc_avg_brl": 1.50,
        "cvr": 3.0,
        "cpa_reference": "varia por nicho — usar MPV como referencia",
        "roas_min": 3.0,
        "frequency_max": 3.0,
    },
    "google_search": {
        "ctr_good": 3.0,
        "ctr_great": 6.0,
        "cpc_avg_brl": 2.50,
        "cvr": 5.0,
        "cpa_reference": "varia por nicho — usar MPV como referencia",
        "roas_min": 4.0,
        "frequency_max": None,
    },
    "google_display": {
        "ctr_good": 0.5,
        "ctr_great": 1.0,
        "cpc_avg_brl": 0.80,
        "cvr": 1.0,
        "cpa_reference": "varia por nicho — usar MPV como referencia",
        "roas_min": 2.0,
        "frequency_max": 5.0,
    },
    "tiktok": {
        "ctr_good": 1.0,
        "ctr_great": 2.5,
        "cpc_avg_brl": 0.60,
        "cvr": 2.0,
        "cpa_reference": "varia por nicho — usar MPV como referencia",
        "roas_min": 2.5,
        "frequency_max": 4.0,
    },
    "linkedin": {
        "ctr_good": 0.4,
        "ctr_great": 0.8,
        "cpc_avg_brl": 8.00,
        "cvr": 2.5,
        "cpa_reference": "varia por nicho — usar MPV como referencia",
        "roas_min": 2.0,
        "frequency_max": 2.0,
    },
}

# ─── Identity Prism de Kapferer (Brand Squad) ────────────────────────────────

IDENTITY_PRISM = [
    {
        "facet": "physique",
        "question": "Como a marca parece visualmente? Quais elementos graficos a identificam?",
        "social_application": "Cores, fontes, estilo fotografico, grid do Instagram, thumbnail padrao",
    },
    {
        "facet": "personality",
        "question": "Se a marca fosse uma pessoa, como ela falaria e se comportaria?",
        "social_application": "Tom de voz, linguagem, nivel de formalidade, emojis, giriass",
    },
    {
        "facet": "culture",
        "question": "Quais valores e crencas fundamentais definem a marca?",
        "social_application": "Conteudo de posicionamento, manifesto, causa que defende, inimigo comum",
    },
    {
        "facet": "relationship",
        "question": "Que tipo de relacao a marca estabelece com o cliente?",
        "social_application": "Como responde comentarios, tom de DMs, nivel de proximidade, comunidade",
    },
    {
        "facet": "reflection",
        "question": "Como o cliente quer ser visto pelos outros ao usar a marca?",
        "social_application": "Status, identidade aspiracional, conteudo que o cliente compartilha com orgulho",
    },
    {
        "facet": "self_image",
        "question": "Como o cliente se sente internamente ao usar a marca?",
        "social_application": "Conteudo emocional, narrativa 'voce e quem...', pertencimento, validacao",
    },
]

# ─── Distinctive Brand Assets — Byron Sharp (Brand Squad) ────────────────────

DISTINCTIVE_ASSETS_TEMPLATE = [
    {
        "type": "cor",
        "description": "Cor(es) propria(s) que so sua marca usa naquele contexto",
        "social_rule": "Presente em pelo menos 80% dos posts. Background, moldura ou acento.",
    },
    {
        "type": "personagem",
        "description": "Rosto humano ou personagem visual associado a marca",
        "social_rule": "Aparece em stories e reels. Constroi familiaridade e confianca.",
    },
    {
        "type": "tagline",
        "description": "Frase assinatura repetida consistentemente em toda comunicacao",
        "social_rule": "Presente na bio, em todo carrossel final, e como assinatura de video.",
    },
    {
        "type": "estilo_foto",
        "description": "Filtro, enquadramento e tema visual padronizado",
        "social_rule": "Presets consistentes. O feed deve parecer 'um so fotografo' tirou tudo.",
    },
    {
        "type": "som",
        "description": "Audio de 3 segundos reconhecivel (jingle, som de notificacao, intro de video)",
        "social_rule": "Intro de reels e stories. Cria reconhecimento auditivo inconsciente.",
    },
    {
        "type": "formato_signature",
        "description": "Formato proprietario que so a marca faz (carrossel com moldura unica, bordas proprias)",
        "social_rule": "Pelo menos 1 formato semanal que o seguidor identifica sem ver o nome da marca.",
    },
]


# ═══════════════════════════════════════════════════════════════════════════════
# LOGGING — mesmo padrao do Blueprint
# ═══════════════════════════════════════════════════════════════════════════════

def _sb_exec(fn):
    if sb is None: return None
    try: return fn()
    except Exception as _e: print(f"  [warn] Supabase: {_e}"); return None


def log_agent_start(agent_name: str, client_id: str, run_id: str, layers: List[str]):
    _sb_exec(lambda: sb.table("agent_execution_logs").insert({
        "id": run_id, "agent_name": agent_name, "client_id": client_id,
        "status": "running", "layers_read": layers,
        "started_at": datetime.utcnow().isoformat(), "agent_version": AGENT_VERSION,
    }).execute())


def log_agent_complete(run_id: str, output_table: str, output_id: str, duration_ms: int):
    _sb_exec(lambda: sb.table("agent_execution_logs").update({
        "status": "completed", "output_table": output_table,
        "output_id": output_id, "duration_ms": duration_ms,
        "completed_at": datetime.utcnow().isoformat(),
    }).eq("id", run_id).execute())


def log_agent_fail(run_id: str, error: str, duration_ms: int):
    _sb_exec(lambda: sb.table("agent_execution_logs").update({
        "status": "failed", "error_message": str(error)[:1000],
        "duration_ms": duration_ms, "completed_at": datetime.utcnow().isoformat(),
    }).eq("id", run_id).execute())


# ═══════════════════════════════════════════════════════════════════════════════
# DATA READERS
# ═══════════════════════════════════════════════════════════════════════════════

def read_blueprint(client_id: str) -> Optional[Dict]:
    r = _sb_exec(lambda: sb.table("client_blueprints").select("*").eq("client_id", client_id).order("created_at", desc=True).limit(1).execute())
    return (r.data[0] if r and r.data else None)


def read_briefing(client_id: str) -> Optional[Dict]:
    r = _sb_exec(lambda: sb.table("client_briefings").select("*").eq("client_id", client_id).order("updated_at", desc=True).limit(1).execute())
    return (r.data[0] if r and r.data else None)


def read_metas(client_id: str) -> Optional[Dict]:
    r = _sb_exec(lambda: sb.table("mpv_simulations").select("*").eq("client_id", client_id).order("created_at", desc=True).limit(1).execute())
    return (r.data[0] if r and r.data else None)


def read_analyst_insights(client_id: str) -> List[Dict]:
    r = _sb_exec(lambda: sb.table("analyst_weekly_insights").select("*").eq("client_id", client_id).order("created_at", desc=True).limit(5).execute())
    return (r.data or []) if r else []


def read_client_with_accounts(client_id: str) -> Optional[Dict]:
    r = _sb_exec(lambda: sb.table("clients").select("*, client_ad_accounts(*)").eq("id", client_id).single().execute())
    return (r.data if r and r.data else None)


def read_metrics(client_id: str) -> List[Dict]:
    r = _sb_exec(lambda: sb.table("platform_metrics").select("*").eq("client_id", client_id).order("period_date", desc=True).execute())
    return (r.data or []) if r else []


def read_previous_roadmaps(client_id: str) -> List[Dict]:
    r = _sb_exec(lambda: sb.table("client_roadmaps_estrategicos").select("*").eq("client_id", client_id).order("created_at", desc=True).limit(3).execute())
    return (r.data or []) if r else []


def get_active_clients() -> List[Dict]:
    r = _sb_exec(lambda: sb.table("clients").select("id, name, status").eq("status", "ativo").execute())
    return (r.data or []) if r else []


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS — Analise de Dados
# ═══════════════════════════════════════════════════════════════════════════════

def detect_quarter(dt: Optional[date] = None) -> str:
    """Auto-detecta o quarter corrente ou proximo."""
    d = dt or date.today()
    q = (d.month - 1) // 3 + 1
    # Se estamos no ultimo mes do quarter, avanca para o proximo
    if d.month % 3 == 0 and d.day > 15:
        q = q + 1 if q < 4 else 1
        year = d.year if q > 1 else d.year + 1
        return f"Q{q}-{year}"
    return f"Q{q}-{d.year}"


def get_active_platforms(client: Dict) -> List[str]:
    """Extrai plataformas ativas do cliente via ad_accounts."""
    accounts = client.get("client_ad_accounts", []) or []
    platforms = set()
    for acc in accounts:
        p = (acc.get("platform") or "").lower().strip()
        if p:
            # Normaliza nomes
            if "meta" in p or "facebook" in p or "instagram" in p:
                platforms.add("meta")
            elif "google" in p or "ga4" in p:
                platforms.add("google")
            elif "tiktok" in p:
                platforms.add("tiktok")
            elif "linkedin" in p:
                platforms.add("linkedin")
            elif "pinterest" in p:
                platforms.add("pinterest")
            elif "youtube" in p:
                platforms.add("youtube")
            else:
                platforms.add(p)
    return sorted(platforms) if platforms else ["meta"]  # fallback


def aggregate_metrics_by_platform(metrics: List[Dict]) -> Dict[str, Dict]:
    """Agrega metricas por plataforma para fast traffic analysis."""
    by_plat = {}
    for m in metrics:
        plat = (m.get("platform") or "unknown").lower()
        if plat not in by_plat:
            by_plat[plat] = {"spend": 0, "conversions": 0, "impressions": 0,
                             "clicks": 0, "months": set(), "entries": []}
        spend = float(m.get("spend") or m.get("cost") or 0)
        conv = int(m.get("conversions") or m.get("results") or 0)
        impr = int(m.get("impressions") or 0)
        clicks = int(m.get("clicks") or 0)
        month = str(m.get("date", ""))[:7]

        by_plat[plat]["spend"] += spend
        by_plat[plat]["conversions"] += conv
        by_plat[plat]["impressions"] += impr
        by_plat[plat]["clicks"] += clicks
        if month:
            by_plat[plat]["months"].add(month)
        by_plat[plat]["entries"].append(m)

    # Calcula CPL, CTR, ROAS para cada plataforma
    for plat, data in by_plat.items():
        data["months"] = sorted(data["months"])
        data["months_count"] = len(data["months"])
        data["cpl"] = round(data["spend"] / data["conversions"], 2) if data["conversions"] > 0 else 0
        data["ctr"] = round((data["clicks"] / data["impressions"]) * 100, 2) if data["impressions"] > 0 else 0
        # Identifica campanhas com CPL alto (drenos)
        data["avg_cpl"] = data["cpl"]

    return by_plat


def identify_drains(metrics: List[Dict], avg_cpl: float) -> List[Dict]:
    """Identifica campanhas/adsets que sao drenos (CPL > 2x media)."""
    drains = []
    threshold = avg_cpl * 2 if avg_cpl > 0 else 999999

    # Agrupa por campaign_name se disponivel
    by_campaign = {}
    for m in metrics:
        camp = m.get("campaign_name") or m.get("campaign_id") or "unknown"
        if camp not in by_campaign:
            by_campaign[camp] = {"spend": 0, "conversions": 0, "platform": m.get("platform", "")}
        by_campaign[camp]["spend"] += float(m.get("spend") or m.get("cost") or 0)
        by_campaign[camp]["conversions"] += int(m.get("conversions") or m.get("results") or 0)

    for camp, data in by_campaign.items():
        camp_cpl = data["spend"] / data["conversions"] if data["conversions"] > 0 else data["spend"]
        if camp_cpl > threshold and data["spend"] > 100:
            drains.append({
                "campaign": camp,
                "platform": data["platform"],
                "spend": round(data["spend"], 2),
                "conversions": data["conversions"],
                "cpl": round(camp_cpl, 2),
                "cpl_ratio": round(camp_cpl / avg_cpl, 1) if avg_cpl > 0 else 0,
                "recommendation": "pausar" if camp_cpl > threshold * 1.5 else "otimizar"
            })
    return sorted(drains, key=lambda x: x["spend"], reverse=True)[:10]


# ═══════════════════════════════════════════════════════════════════════════════
# PART 2 — STRATEGY BUILDER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════


# ─── Awareness Level Diagnosis — Schwartz (Copy Squad) ───────────────────────

def diagnose_awareness_level(
    briefing: Dict,
    metrics: List[Dict],
    blueprint: Dict,
) -> Dict:
    """
    Diagnoses the audience awareness level using Eugene Schwartz's 5 levels.
    Uses CTR from metrics + blueprint maturity to triangulate the level.

    Returns: {level: int, level_key: str, ...level_dict, rationale: str}
    """
    levels_ordered = ["unaware", "problem_aware", "solution_aware", "product_aware", "most_aware"]

    # --- Signal 1: CTR from historical metrics ---
    total_clicks = sum(int(m.get("clicks") or 0) for m in metrics)
    total_impressions = sum(int(m.get("impressions") or 0) for m in metrics)
    avg_ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0.0

    ctr_level = 2  # default: problem_aware
    if avg_ctr > 2.0:
        ctr_level = 5
    elif avg_ctr > 1.5:
        ctr_level = 4
    elif avg_ctr > 1.0:
        ctr_level = 3
    elif avg_ctr > 0:
        ctr_level = 2

    # No metrics at all → brand new
    if not metrics or total_impressions == 0:
        ctr_level = 1

    # --- Signal 2: Blueprint maturity phase ---
    bp_payload = blueprint.get("blueprint_payload") or blueprint.get("payload") or {}
    maturity_raw = ""
    if isinstance(bp_payload, dict):
        maturity_raw = (bp_payload.get("fase_maturidade") or bp_payload.get("maturity_phase") or "").lower()
    elif isinstance(bp_payload, str):
        try:
            parsed = json.loads(bp_payload)
            maturity_raw = (parsed.get("fase_maturidade") or parsed.get("maturity_phase") or "").lower()
        except (json.JSONDecodeError, AttributeError):
            pass

    maturity_level = 2
    if any(k in maturity_raw for k in ["startup", "lancamento", "inicial", "pre"]):
        maturity_level = 1
    elif any(k in maturity_raw for k in ["crescimento", "growth", "escala"]):
        maturity_level = 3
    elif any(k in maturity_raw for k in ["plateau", "maduro", "consolidado", "lider"]):
        maturity_level = 4

    # --- Triangulate: weighted average (CTR 60%, Maturity 40%) ---
    final_level = round(ctr_level * 0.6 + maturity_level * 0.4)
    final_level = max(1, min(5, final_level))

    level_key = levels_ordered[final_level - 1]
    level_data = SCHWARTZ_AWARENESS_LEVELS[level_key]

    rationale_parts = [
        f"CTR medio historico: {avg_ctr:.2f}% (sinal nivel {ctr_level})",
        f"Maturidade blueprint: '{maturity_raw or 'nao detectado'}' (sinal nivel {maturity_level})",
        f"Nivel final triangulado: {final_level} ({level_key})",
    ]

    return {
        "level": final_level,
        "level_key": level_key,
        **level_data,
        "rationale": " | ".join(rationale_parts),
        "avg_ctr_detected": round(avg_ctr, 2),
        "maturity_detected": maturity_raw or "nao detectado",
    }


# ─── Value Equation Builder — Hormozi (Hormozi Squad) ───────────────────────

def build_value_equation(briefing: Dict, metas: Optional[Dict]) -> Dict:
    """
    Builds the Hormozi Value Equation from briefing data.
    Value = (Dream Outcome x Perceived Likelihood) / (Time Delay x Effort & Sacrifice)

    Returns dict with dream_outcome, likelihood_factors, time_reducers,
    effort_reducers, offer_name, guarantee_suggestion.
    """
    # Extract briefing fields safely
    differentials = briefing.get("differentials") or briefing.get("diferenciais") or ""
    how_solves = briefing.get("how_solves") or briefing.get("como_resolve") or ""
    main_products = briefing.get("main_products") or briefing.get("produtos_servicos") or ""
    problems_solved = briefing.get("problems_solved") or briefing.get("problemas_resolve") or ""
    target_desc = briefing.get("target_audience_description") or briefing.get("publico_alvo") or ""
    brand_name = briefing.get("brand_name") or briefing.get("nome_marca") or "a marca"

    # Normalize to strings
    if isinstance(differentials, list):
        differentials = ", ".join(str(d) for d in differentials)
    if isinstance(how_solves, list):
        how_solves = ", ".join(str(h) for h in how_solves)
    if isinstance(main_products, list):
        main_products = ", ".join(str(p) for p in main_products)
    if isinstance(problems_solved, list):
        problems_solved = ", ".join(str(p) for p in problems_solved)

    # --- Dream Outcome ---
    dream_outcome = f"Transformar {target_desc[:120] if target_desc else 'o publico-alvo'}"
    if problems_solved:
        dream_outcome += f" eliminando: {problems_solved[:200]}"
    dream_outcome += f" com {main_products[:100]}" if main_products else ""

    # --- Perceived Likelihood factors ---
    likelihood_factors = []
    if differentials:
        likelihood_factors.append(f"Mecanismo unico: {differentials[:200]}")
    likelihood_factors.append("Cases e provas sociais documentados")
    likelihood_factors.append("Garantia que remove risco do comprador")
    if "certificado" in differentials.lower() or "premio" in differentials.lower():
        likelihood_factors.append("Credenciais e autoridade comprovada")

    # --- Time Reducers ---
    time_reducers = []
    if how_solves:
        # Extract time-related aspects
        time_reducers.append(f"Metodo: {how_solves[:200]}")
    time_reducers.append("Quick wins nos primeiros 7 dias")
    time_reducers.append("Marcos intermediarios visiveis (semana 1, 2, 4)")
    time_reducers.append("Onboarding simplificado e acesso imediato")

    # --- Effort Reducers ---
    effort_reducers = []
    if how_solves:
        effort_reducers.append(f"Processo facilitado: {how_solves[:150]}")
    effort_reducers.append("Templates e materiais prontos para uso")
    effort_reducers.append("Suporte dedicado para eliminar friccao")
    effort_reducers.append("Passo-a-passo simplificado")

    # --- Auto-generate offer name ---
    product_first = main_products.split(",")[0].strip() if main_products else "Solucao"
    offer_name = f"Metodo {brand_name} — {product_first}"

    # --- Guarantee suggestion ---
    guarantee_suggestion = (
        f"Garantia de resultado: se {target_desc[:60] if target_desc else 'voce'} "
        f"nao perceber progresso em 30 dias, devolvemos 100% do investimento."
    )

    # --- MPV data for pricing context ---
    cpl_ref = None
    ticket_ref = None
    if metas:
        payload = metas.get("simulation_payload") or metas.get("payload") or {}
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except (json.JSONDecodeError, AttributeError):
                payload = {}
        cpl_ref = payload.get("cpl") or payload.get("custo_por_lead")
        ticket_ref = payload.get("ticket_medio") or payload.get("avg_ticket")

    return {
        "dream_outcome": dream_outcome,
        "likelihood_factors": likelihood_factors,
        "time_reducers": time_reducers,
        "effort_reducers": effort_reducers,
        "offer_name": offer_name,
        "guarantee_suggestion": guarantee_suggestion,
        "value_equation_formula": VALUE_EQUATION["formula"],
        "cpl_reference": cpl_ref,
        "ticket_reference": ticket_ref,
    }


# ─── Grand Slam Offer Builder — Hormozi (Hormozi Squad) ─────────────────────

def build_grand_slam_offer(value_equation: Dict, briefing: Dict) -> Dict:
    """
    Builds a Grand Slam Offer from the value equation output.
    Returns: core_offer, bonus_stack, guarantee, offer_name,
    price_anchoring_suggestion.
    """
    brand_name = briefing.get("brand_name") or briefing.get("nome_marca") or "a marca"
    main_products = briefing.get("main_products") or briefing.get("produtos_servicos") or ""
    if isinstance(main_products, list):
        main_products = ", ".join(str(p) for p in main_products)

    # --- Core Offer ---
    core_offer = {
        "name": value_equation.get("offer_name", f"Metodo {brand_name}"),
        "dream_outcome": value_equation.get("dream_outcome", ""),
        "mechanism": (
            value_equation["likelihood_factors"][0]
            if value_equation.get("likelihood_factors")
            else "Mecanismo proprietario"
        ),
        "delivery": "Acesso imediato + acompanhamento personalizado",
    }

    # --- Bonus Stack (3 bonuses derived from value equation) ---
    bonus_stack = []

    # Bonus 1: Speed bonus (from time_reducers)
    if value_equation.get("time_reducers"):
        bonus_stack.append({
            "name": "Bonus 1 — Kit de Aceleracao",
            "description": f"Implementacao rapida: {value_equation['time_reducers'][0]}",
            "value_anchor": "Valor: inestimavel (economiza semanas de tentativa e erro)",
            "purpose": "Reduz Time Delay na Equacao de Valor",
        })

    # Bonus 2: Ease bonus (from effort_reducers)
    if value_equation.get("effort_reducers"):
        bonus_stack.append({
            "name": "Bonus 2 — Pack Done-For-You",
            "description": f"Facilidade total: {value_equation['effort_reducers'][0]}",
            "value_anchor": "Valor: equivalente a contratar um especialista dedicado",
            "purpose": "Reduz Effort & Sacrifice na Equacao de Valor",
        })

    # Bonus 3: Proof bonus (from likelihood_factors)
    bonus_stack.append({
        "name": "Bonus 3 — Acesso a Comunidade Exclusiva",
        "description": "Grupo VIP com cases reais, networking e suporte direto",
        "value_anchor": "Valor: pertencimento + prova social continua",
        "purpose": "Aumenta Perceived Likelihood na Equacao de Valor",
    })

    # --- Guarantee ---
    guarantee = {
        "type": "incondicional",
        "text": value_equation.get("guarantee_suggestion", "Garantia de 30 dias"),
        "engineering_note": (
            "A garantia inverte o risco: quem assume e a marca, nao o cliente. "
            "Isso aumenta Perceived Likelihood e reduz Effort & Sacrifice simultaneamente."
        ),
    }

    # --- Price Anchoring ---
    ticket_ref = value_equation.get("ticket_reference")
    if ticket_ref:
        try:
            anchor = float(ticket_ref) * 3
            price_anchoring = (
                f"Stack de valor total posicionado em R$ {anchor:,.0f}. "
                f"Preco real: R$ {float(ticket_ref):,.0f}. "
                f"Desconto percebido: {int((1 - float(ticket_ref) / anchor) * 100)}%."
            )
        except (ValueError, TypeError, ZeroDivisionError):
            price_anchoring = "Posicionar stack de valor em 3x o preco real para criar contraste."
    else:
        price_anchoring = "Posicionar stack de valor em 3x o preco real para criar contraste."

    return {
        "core_offer": core_offer,
        "bonus_stack": bonus_stack,
        "guarantee": guarantee,
        "offer_name": core_offer["name"],
        "price_anchoring_suggestion": price_anchoring,
        "methodology": "Grand Slam Offer — Alex Hormozi ($100M Offers)",
    }


# ─── Funnel Strategy Builder (Enhanced) ─────────────────────────────────────

def build_funnel_strategy(
    blueprint: Dict,
    briefing: Dict,
    metas: Optional[Dict],
    insights: List[Dict],
    active_platforms: List[str],
) -> Dict:
    """
    Builds funnel strategy based on sales channels and business model.
    Enhanced: includes awareness_level in justification and platform benchmarks.
    """
    bp_payload = blueprint.get("blueprint_payload") or blueprint.get("payload") or {}
    if isinstance(bp_payload, str):
        try:
            bp_payload = json.loads(bp_payload)
        except (json.JSONDecodeError, AttributeError):
            bp_payload = {}

    sales_channels = (
        briefing.get("sales_channels") or briefing.get("canais_venda") or ""
    )
    if isinstance(sales_channels, list):
        sales_channels = ", ".join(str(c) for c in sales_channels)
    sales_lower = sales_channels.lower()

    # --- Detect funnel type ---
    if any(kw in sales_lower for kw in ["ecommerce", "loja virtual", "shopify", "nuvemshop", "woocommerce"]):
        funnel_type = "ecommerce"
        journey = [
            {"stage": "topo_consciencia", "action": "Ad de descoberta / Reels viral", "kpi": "Alcance, CPM"},
            {"stage": "topo_interesse", "action": "Carrossel educativo / Video demo", "kpi": "Engajamento, CTR"},
            {"stage": "meio_consideracao", "action": "Retargeting com social proof", "kpi": "CTR, Add to Cart"},
            {"stage": "meio_intencao", "action": "Abandono de carrinho + desconto", "kpi": "Recovery Rate"},
            {"stage": "fundo_conversao", "action": "Oferta direta + urgencia", "kpi": "ROAS, CPA"},
        ]
    elif any(kw in sales_lower for kw in ["whatsapp", "telefone", "consultoria", "reuniao", "call"]):
        funnel_type = "lead_gen"
        journey = [
            {"stage": "topo_consciencia", "action": "Conteudo educativo (dor do mercado)", "kpi": "Alcance, CPM"},
            {"stage": "topo_interesse", "action": "Lead magnet / Material rico", "kpi": "Downloads, CPL"},
            {"stage": "meio_consideracao", "action": "Sequencia de emails / Nutricao", "kpi": "Open Rate, CTR"},
            {"stage": "meio_intencao", "action": "Webinar / Demonstracao", "kpi": "Show-up Rate"},
            {"stage": "fundo_avaliacao", "action": "Case study + comparativo", "kpi": "SQL Rate"},
            {"stage": "fundo_conversao", "action": "Proposta personalizada + follow-up", "kpi": "Close Rate, CAC"},
        ]
    elif any(kw in sales_lower for kw in ["lancamento", "launch", "infoproduto", "curso", "membership"]):
        funnel_type = "launch"
        journey = [
            {"stage": "topo_consciencia", "action": "Pre-lancamento: conteudo polarizador", "kpi": "Alcance, Seguidores"},
            {"stage": "topo_interesse", "action": "Abertura de lista de espera", "kpi": "Leads capturados"},
            {"stage": "meio_consideracao", "action": "CPL / Sequencia de videos", "kpi": "Engajamento, Retention"},
            {"stage": "meio_intencao", "action": "Live de abertura do carrinho", "kpi": "Show-up, Hot Leads"},
            {"stage": "fundo_conversao", "action": "Carrinho aberto + escassez real", "kpi": "Vendas, ROAS"},
        ]
    else:
        funnel_type = "hibrido"
        journey = [
            {"stage": "topo_consciencia", "action": "Conteudo de awareness multi-formato", "kpi": "Alcance, CPM"},
            {"stage": "topo_interesse", "action": "Engajamento + lead magnet", "kpi": "Engajamento, CPL"},
            {"stage": "meio_consideracao", "action": "Retargeting + prova social", "kpi": "CTR, Engajamento"},
            {"stage": "fundo_avaliacao", "action": "Oferta + demonstracao", "kpi": "Conversoes"},
            {"stage": "fundo_conversao", "action": "CTA direto + urgencia", "kpi": "ROAS, CPA"},
        ]

    # --- CPL estimation from platform benchmarks ---
    cpl_estimates = {}
    for plat in active_platforms:
        bench = PLATFORM_BENCHMARKS.get(plat)
        if bench:
            cpl_estimates[plat] = {
                "cpc_avg_brl": bench.get("cpc_avg_brl"),
                "cvr_pct": bench.get("cvr"),
                "estimated_cpl": (
                    round(bench["cpc_avg_brl"] / (bench["cvr"] / 100), 2)
                    if bench.get("cpc_avg_brl") and bench.get("cvr")
                    else None
                ),
            }

    # --- Justification ---
    justification = (
        f"Funil tipo '{funnel_type}' selecionado com base nos canais de venda: {sales_channels}. "
        f"Plataformas ativas: {', '.join(active_platforms)}. "
        f"Jornada de {len(journey)} etapas do topo ao fundo."
    )

    # Insight enrichment
    if insights:
        top_insight = insights[0].get("content") or insights[0].get("insight") or ""
        if top_insight:
            justification += f" Insight do estrategista: {top_insight[:150]}"

    return {
        "funnel_type": funnel_type,
        "journey": journey,
        "justification": justification,
        "cpl_estimates_by_platform": cpl_estimates,
        "sales_channels_detected": sales_channels,
    }


# ─── Traffic Strategy Builder (Enhanced) ────────────────────────────────────

def build_traffic_strategy(
    active_platforms: List[str],
    briefing: Dict,
    metas: Optional[Dict],
    blueprint: Dict,
    platform_data: Dict[str, Dict],
    metrics: List[Dict],
) -> Dict:
    """
    Builds traffic strategy with budget distribution, bid strategies,
    and campaign structures per platform.
    Enhanced: includes PLATFORM_BENCHMARKS, fatigue signals, Pedro Sobral note.
    """
    bp_payload = blueprint.get("blueprint_payload") or blueprint.get("payload") or {}
    if isinstance(bp_payload, str):
        try:
            bp_payload = json.loads(bp_payload)
        except (json.JSONDecodeError, AttributeError):
            bp_payload = {}

    maturity = (bp_payload.get("fase_maturidade") or bp_payload.get("maturity_phase") or "crescimento").lower()

    # --- Budget from MPV ---
    total_budget = 0.0
    if metas:
        mpv_payload = metas.get("simulation_payload") or metas.get("payload") or {}
        if isinstance(mpv_payload, str):
            try:
                mpv_payload = json.loads(mpv_payload)
            except (json.JSONDecodeError, AttributeError):
                mpv_payload = {}
        total_budget = float(mpv_payload.get("budget_mensal") or mpv_payload.get("monthly_budget") or 0)

    if total_budget <= 0:
        total_budget = 5000.0  # fallback minimo

    # --- Platform weights ---
    PLATFORM_WEIGHTS = {
        "meta": 0.50,
        "google": 0.30,
        "tiktok": 0.10,
        "linkedin": 0.05,
        "pinterest": 0.03,
        "youtube": 0.02,
    }

    # Normalize weights for active platforms only
    active_weights = {p: PLATFORM_WEIGHTS.get(p, 0.05) for p in active_platforms}
    total_weight = sum(active_weights.values())
    if total_weight > 0:
        active_weights = {p: w / total_weight for p, w in active_weights.items()}

    # --- Bid Strategy by maturity ---
    if any(k in maturity for k in ["startup", "lancamento", "inicial"]):
        bid_strategy = "Menor custo (Volume) — fase de aprendizado"
        campaign_note = "Foco em coleta de dados e pixel learning. Nao otimizar antes de 50 conversoes."
    elif any(k in maturity for k in ["crescimento", "growth", "escala"]):
        bid_strategy = "Custo por resultado (CPA target) — otimizacao ativa"
        campaign_note = "Escalar winners, pausar losers. Regra 3x CPL = pausar."
    else:
        bid_strategy = "ROAS minimo — protecao de margem"
        campaign_note = "Consolidar campanhas vencedoras. Foco em LTV, nao so CPA."

    # --- Build per-platform strategy ---
    strategies = {}
    for plat in active_platforms:
        budget_plat = round(total_budget * active_weights.get(plat, 0.1), 2)
        bench = PLATFORM_BENCHMARKS.get(plat, {})
        social_info = SOCIAL_PLATFORMS.get(plat, {})
        fatigue = (
            social_info.get("benchmarks", {}).get("fatigue_signal", "")
            if social_info
            else bench.get("fatigue_signal", "")
        )

        # 2-3 campaigns per platform
        campaigns = []
        campaigns.append({
            "name": f"[{plat.upper()}] TOPO — Awareness & Interesse",
            "objective": "awareness" if "startup" in maturity else "engagement",
            "budget_pct": 40,
            "budget_brl": round(budget_plat * 0.4, 2),
            "targeting": "Broad / Lookalike 5-10% / Interesses amplos",
        })
        campaigns.append({
            "name": f"[{plat.upper()}] MEIO — Consideracao & Retargeting",
            "objective": "traffic" if plat != "google" else "search",
            "budget_pct": 35,
            "budget_brl": round(budget_plat * 0.35, 2),
            "targeting": "Retargeting visitantes / Engajadores / Lookalike 1-3%",
        })
        campaigns.append({
            "name": f"[{plat.upper()}] FUNDO — Conversao",
            "objective": "conversions",
            "budget_pct": 25,
            "budget_brl": round(budget_plat * 0.25, 2),
            "targeting": "Retargeting quente / Cart abandoners / Leads nao convertidos",
        })

        strategies[plat] = {
            "budget_brl": budget_plat,
            "weight_pct": round(active_weights.get(plat, 0) * 100, 1),
            "bid_strategy": bid_strategy,
            "campaigns": campaigns,
            "benchmarks_reference": bench if bench else "Sem benchmark disponivel para esta plataforma",
            "fatigue_signals": fatigue if fatigue else "Monitorar frequencia e queda de CTR",
        }

    # Pedro Sobral note for Brazilian market
    pedro_sobral_note = (
        "Nota Pedro Sobral (mercado BR): "
        "Comece com CBO (Campaign Budget Optimization), nao ABO. "
        "Use 3-5 criativos por adset para competicao saudavel. "
        "Publicos amplos funcionam melhor com pixel maduro (500+ conversoes). "
        "Regra de ouro: se CPL > 2x a meta por 3 dias seguidos, pausa e troca criativo."
    )

    return {
        "total_budget_brl": total_budget,
        "bid_strategy": bid_strategy,
        "campaign_note": campaign_note,
        "strategies_per_platform": strategies,
        "pedro_sobral_note": pedro_sobral_note,
        "benchmarks_reference": {
            p: PLATFORM_BENCHMARKS.get(p, {}) for p in active_platforms
        },
        "maturity_detected": maturity,
    }


# ─── Helper: Select CTA ────────────────────────────────────────────────────

def _select_cta(funnel_stage: str, approach: str) -> str:
    """Selects appropriate CTA based on funnel stage and approach."""
    cta_map = {
        "topo_consciencia": [
            "Saiba mais", "Descubra como", "Assista agora", "Veja o video",
        ],
        "topo_interesse": [
            "Baixe gratis", "Acesse o material", "Inscreva-se", "Receba o guia",
        ],
        "meio_consideracao": [
            "Agende uma conversa", "Veja os resultados", "Compare opcoes",
            "Solicite uma demonstracao",
        ],
        "meio_intencao": [
            "Fale com um especialista", "Garanta sua vaga", "Experimente gratis",
        ],
        "fundo_avaliacao": [
            "Solicite proposta", "Comece agora", "Veja os planos",
        ],
        "fundo_conversao": [
            "Compre agora", "Garanta o seu", "Aproveite a oferta",
            "Ultimas vagas", "Quero comecar",
        ],
    }
    options = cta_map.get(funnel_stage, cta_map["fundo_conversao"])
    # Use approach to bias selection
    idx = hash(approach) % len(options)
    return options[idx]


# ─── Helper: Generate Pillar Examples ───────────────────────────────────────

def _generate_pillar_examples(
    pillar_name: str,
    products: str,
    differentials: str,
) -> List[str]:
    """Generates 2-3 post examples for a content pillar."""
    products_short = products[:60] if products else "nossos produtos"
    diff_short = differentials[:60] if differentials else "nosso diferencial"

    examples_map = {
        "Educativo": [
            f"5 erros que voce comete ao escolher {products_short}",
            f"Como {diff_short} muda o jogo na pratica",
            f"Guia completo: tudo o que voce precisa saber sobre {products_short}",
        ],
        "Inspiracional": [
            f"A historia de quem transformou sua vida com {products_short}",
            f"De [antes] para [depois]: case real de sucesso",
        ],
        "Promocional": [
            f"Oferta exclusiva: {products_short} com condicao especial",
            f"Ultimas unidades: por que agora e o momento certo",
        ],
        "Bastidores": [
            f"Como produzimos {products_short}: processo revelado",
            f"Um dia na rotina de quem entrega {diff_short}",
        ],
        "Prova Social": [
            f"O que nossos clientes dizem sobre {products_short}",
            f"Resultado real: cliente X conseguiu Y em Z dias",
        ],
        "Entretenimento": [
            f"Expectativa vs Realidade: {products_short}",
            f"POV: quando voce descobre {diff_short}",
        ],
        "Institucional": [
            f"Por que existimos: nosso manifesto",
            f"Os valores que guiam tudo o que fazemos com {products_short}",
        ],
    }
    return examples_map.get(pillar_name, [f"Conteudo {pillar_name} sobre {products_short}"])


# ─── Helper: Apply Kennedy QC ──────────────────────────────────────────────

def _apply_kennedy_qc(creative: Dict) -> Dict[str, bool]:
    """
    Checks a creative dict against Kennedy's 10 QC rules.
    Returns dict of {rule_number: True/False}.
    """
    headline = creative.get("hook") or creative.get("headline") or ""
    body = creative.get("body") or creative.get("copy_body") or ""
    cta = creative.get("cta") or ""
    full_text = f"{headline} {body} {cta}".lower()

    qc = {}

    # 1. Exists ONE clear big idea?
    qc["rule_1_big_idea"] = len(headline) > 10 and headline.count(".") <= 1

    # 2. Headline strong enough standalone?
    qc["rule_2_strong_headline"] = len(headline) > 20 and any(
        w in headline.lower() for w in ["como", "por que", "descubra", "segredo", "metodo", "voce", "gratis", "novo"]
    )

    # 3. First sentence leads to second?
    sentences = body.split(".")
    qc["rule_3_slippery_slide"] = len(sentences) >= 2

    # 4. Proof for each claim?
    proof_words = ["case", "resultado", "cliente", "depoimento", "numero", "prova", "estudo", "%", "R$"]
    qc["rule_4_proof"] = any(w in full_text for w in proof_words)

    # 5. Objections demolished before CTA?
    objection_words = ["mas", "porem", "mesmo que", "sem precisar", "diferente", "garantia", "risco"]
    qc["rule_5_objections"] = any(w in full_text for w in objection_words)

    # 6. CTA clear, unique, urgent?
    qc["rule_6_clear_cta"] = len(cta) > 5 and cta.count(",") == 0

    # 7. Copy about reader, not brand?
    voce_count = full_text.count("voce") + full_text.count("seu") + full_text.count("sua")
    nos_count = full_text.count("nos ") + full_text.count("nosso") + full_text.count("nossa")
    qc["rule_7_reader_focused"] = voce_count >= nos_count or nos_count == 0

    # 8. Enough specificity?
    import re
    numbers = re.findall(r"\d+", full_text)
    qc["rule_8_specificity"] = len(numbers) >= 1

    # 9. Risk reversed?
    risk_words = ["garantia", "gratis", "sem risco", "devolucao", "trial", "teste", "demonstracao"]
    qc["rule_9_risk_reversal"] = any(w in full_text for w in risk_words)

    # 10. Cut 20% (heuristic: text isn't bloated)
    word_count = len(full_text.split())
    qc["rule_10_concise"] = word_count < 200

    return qc


# ─── Helper: Route Specialist ──────────────────────────────────────────────

def _route_specialist(awareness_level: int, medium: str) -> Dict:
    """
    Routes to a copywriter specialist based on awareness level and medium.
    Returns {specialist, frameworks, medium}.
    """
    levels_ordered = ["unaware", "problem_aware", "solution_aware", "product_aware", "most_aware"]
    level_key = levels_ordered[min(awareness_level - 1, 4)]

    # Get medium routing
    medium_key = medium.lower().replace(" ", "_")
    routing = COPY_CHIEF_ROUTING.get(medium_key, COPY_CHIEF_ROUTING.get("ad_copy", {}))

    # Get awareness-level specialists
    awareness_data = SCHWARTZ_AWARENESS_LEVELS.get(level_key, {})
    awareness_specialists = awareness_data.get("specialists", [])

    # Cross-reference: prefer specialist that appears in both
    specialist = routing.get("specialists", ["Dan Kennedy"])[0]
    for s in routing.get("specialists", []):
        if s in awareness_specialists:
            specialist = s
            break

    return {
        "specialist": specialist,
        "frameworks": routing.get("frameworks", ["AIDA"]),
        "medium": medium_key,
        "awareness_level_key": level_key,
    }


# ─── Helper: Generate Social Posts (Enhanced with Movement) ─────────────────

def _generate_social_posts(
    platforms: List[str],
    pillars: List[Dict],
    differentials: str,
    products: str,
    movement_content: List[Dict],
) -> List[Dict]:
    """
    Generates suggested social posts for each platform and pillar.
    Enhanced: includes movement content posts.
    """
    posts = []
    post_id = 0

    for plat in platforms:
        plat_info = SOCIAL_PLATFORMS.get(plat, {})
        formats_available = plat_info.get("formats", ["feed"])

        for pillar in pillars:
            examples = _generate_pillar_examples(
                pillar["name"], products, differentials
            )
            for ex in examples[:2]:
                post_id += 1
                fmt = formats_available[post_id % len(formats_available)]
                posts.append({
                    "id": post_id,
                    "platform": plat,
                    "pillar": pillar["name"],
                    "format": fmt,
                    "content_idea": ex,
                    "narrative_template": pillar.get("narrative_template", "story_circle"),
                    "brand_assets": ["cor", "tagline"],
                    "movement_type": None,
                })

    # Add movement posts (4 total, spread across platforms)
    for i, mv in enumerate(movement_content):
        post_id += 1
        plat = platforms[i % len(platforms)]
        plat_info = SOCIAL_PLATFORMS.get(plat, {})
        formats_available = plat_info.get("formats", ["feed"])
        posts.append({
            "id": post_id,
            "platform": plat,
            "pillar": "Movimento",
            "format": formats_available[0],
            "content_idea": f"[{mv['type'].upper()}] {mv['description'][:100]}",
            "narrative_template": "manifesto_marca" if mv["type"] == "manifesto" else "story_real",
            "brand_assets": ["cor", "tagline", "personagem"],
            "movement_type": mv["type"],
            "frequency": mv["frequency"],
        })

    return posts


# ─── Copy Strategy Builder (Heavily Enhanced) ──────────────────────────────

def build_copy_strategy(
    briefing: Dict,
    blueprint: Dict,
    active_platforms: List[str],
    insights: List[Dict],
    awareness_level: Dict,
    value_equation: Dict,
    grand_slam_offer: Dict,
    num_creatives: int = 12,
) -> Dict:
    """
    Builds comprehensive copy strategy with awareness-level routing,
    value equation integration, grand slam offer structure, and Kennedy QC.
    """
    bp_payload = blueprint.get("blueprint_payload") or blueprint.get("payload") or {}
    if isinstance(bp_payload, str):
        try:
            bp_payload = json.loads(bp_payload)
        except (json.JSONDecodeError, AttributeError):
            bp_payload = {}

    # --- Tone Detection (keyword matching from briefing) ---
    brand_voice = (
        briefing.get("brand_voice") or briefing.get("tom_de_voz") or ""
    ).lower()
    differentials = briefing.get("differentials") or briefing.get("diferenciais") or ""
    if isinstance(differentials, list):
        differentials = ", ".join(str(d) for d in differentials)

    main_products = briefing.get("main_products") or briefing.get("produtos_servicos") or ""
    if isinstance(main_products, list):
        main_products = ", ".join(str(p) for p in main_products)

    tone = "informal_descontraido"  # default
    tone_keywords = {
        "formal_profissional": ["formal", "corporativo", "institucional", "serio"],
        "informal_descontraido": ["informal", "descontraido", "leve", "casual"],
        "amigavel_acolhedor": ["amigavel", "acolhedor", "proximo", "caloroso"],
        "urgente_direto": ["urgente", "direto", "agressivo", "vendas"],
        "aspiracional_inspirador": ["aspiracional", "inspirador", "motivacional", "sonho"],
        "tecnico_educativo": ["tecnico", "educativo", "didatico", "especialista"],
        "humoristico_leve": ["humor", "divertido", "engracado", "memes"],
        "emocional_empatico": ["emocional", "empatico", "sensivel", "empatia"],
    }
    for t, keywords in tone_keywords.items():
        if any(kw in brand_voice for kw in keywords):
            tone = t
            break

    # --- Framework selection based on awareness level ---
    level_num = awareness_level.get("level", 3)
    level_frameworks = awareness_level.get("frameworks", ["AIDA", "PAS"])

    # --- Generate creatives ---
    creatives = []
    stages = FUNNEL_STAGES
    approaches = COPY_APPROACHES

    for i in range(num_creatives):
        stage = stages[i % len(stages)]
        approach = approaches[i % len(approaches)]
        creative_type = CREATIVE_TYPES[i % len(CREATIVE_TYPES)]
        framework_name = level_frameworks[i % len(level_frameworks)]
        framework = COPY_FRAMEWORKS.get(framework_name, COPY_FRAMEWORKS["AIDA"])

        # Route specialist
        medium = "ad_copy"
        if creative_type in ["video_15s", "video_30s", "reels"]:
            medium = "vsl"
        elif creative_type in ["carousel", "infographic"]:
            medium = "social_post"

        specialist_info = _route_specialist(level_num, medium)

        # Generate hook with value equation elements
        dream = value_equation.get("dream_outcome", "")[:80]
        hook_templates = {
            "dor": f"Voce esta cansado(a) de {dream.split('eliminando:')[-1][:50] if 'eliminando:' in dream else 'lutar sem resultado'}?",
            "beneficio": f"Imagine {dream[:60]}... em menos tempo do que voce pensa.",
            "prova_social": f"Mais de 100 clientes ja alcancaram {dream[:40]}. Voce e o proximo(a)?",
            "urgencia": f"Ultimas vagas para quem quer {dream[:50]}. Garanta agora.",
            "curiosidade": f"O metodo que ninguem te contou para {dream[:50]}.",
            "autoridade": f"Especialistas revelam: a chave para {dream[:50]}.",
            "transformacao": f"De [situacao atual] para {dream[:50]} em [tempo].",
            "exclusividade": f"Acesso exclusivo: {grand_slam_offer.get('offer_name', 'nossa oferta premium')}.",
            "novidade": f"NOVO: {grand_slam_offer.get('offer_name', 'metodo inedito')} agora disponivel.",
            "reciprocidade": f"Material gratuito: como alcancar {dream[:50]}.",
            "afeicao": f"Nos entendemos voce. Por isso criamos {grand_slam_offer.get('offer_name', 'isso')}.",
        }
        hook = hook_templates.get(approach, f"Descubra como {dream[:50]}")

        # Body with value equation
        body_parts = [f"Framework: {framework['structure']}."]
        if value_equation.get("likelihood_factors"):
            body_parts.append(f"Prova: {value_equation['likelihood_factors'][0][:100]}")
        if value_equation.get("time_reducers"):
            body_parts.append(f"Velocidade: {value_equation['time_reducers'][0][:100]}")
        body = " ".join(body_parts)

        cta = _select_cta(stage["id"], approach)

        creative_dict = {
            "id": i + 1,
            "funnel_stage": stage["id"],
            "funnel_stage_name": stage["name"],
            "approach": approach,
            "creative_type": creative_type,
            "framework": framework_name,
            "framework_structure": framework["structure"],
            "hook": hook,
            "body": body,
            "cta": cta,
            "tone": tone,
            "mental_triggers": [
                MENTAL_TRIGGERS[i % len(MENTAL_TRIGGERS)],
                MENTAL_TRIGGERS[(i + 3) % len(MENTAL_TRIGGERS)],
            ],
            "specialist_routing": specialist_info,
            "platform_suggestion": active_platforms[i % len(active_platforms)],
        }

        # Apply Kennedy QC
        qc = _apply_kennedy_qc(creative_dict)
        creative_dict["qc_checklist"] = qc
        creative_dict["qc_passed"] = sum(qc.values()) >= 7  # pass if 7/10 rules met

        creatives.append(creative_dict)

    # --- LP Copy with Grand Slam Offer ---
    lp_copy = {
        "headline": f"{grand_slam_offer.get('offer_name', 'Metodo')} — {value_equation.get('dream_outcome', '')[:80]}",
        "subheadline": awareness_level.get("headline_strategy", ""),
        "sections": [
            {
                "type": "hero",
                "content": f"Headline principal com {awareness_level.get('level_key', 'solution_aware')} approach",
            },
            {
                "type": "problem_agitation",
                "content": "Seção de dor e agitacao — usar palavras do publico-alvo",
            },
            {
                "type": "mechanism",
                "content": f"Mecanismo unico: {grand_slam_offer['core_offer'].get('mechanism', '')[:100]}",
            },
            {
                "type": "offer_stack",
                "content": "Stack de valor com core offer + bonus stack",
                "core_offer": grand_slam_offer.get("core_offer"),
                "bonus_stack": grand_slam_offer.get("bonus_stack"),
            },
            {
                "type": "proof",
                "content": "Secao de prova social — cases, depoimentos, numeros",
            },
            {
                "type": "guarantee",
                "content": grand_slam_offer["guarantee"].get("text", "Garantia de 30 dias"),
            },
            {
                "type": "cta_final",
                "content": "CTA urgente com escassez real",
            },
        ],
        "price_anchoring": grand_slam_offer.get("price_anchoring_suggestion"),
    }

    # --- Video Script templates ---
    video_scripts = {
        "vsl_rmbc": {
            "structure": "RMBC: Relate (2-4min) -> Mechanism (3-5min) -> Benefits (4-6min) -> Close (3-5min)",
            "relate_hook": f"Voce ja sentiu que {value_equation.get('dream_outcome', '')[:60]} parece impossivel?",
            "mechanism_pitch": f"Apresentar: {grand_slam_offer['core_offer'].get('mechanism', 'mecanismo unico')[:100]}",
            "benefits_stack": [f"Beneficio {i+1}: {r[:80]}" for i, r in enumerate(value_equation.get("time_reducers", [])[:3])],
            "close_cta": "CTA com garantia e urgencia",
            "specialist": "Stefan Georgi",
        },
        "reels_save_the_cat": {
            "structure": "Save the Cat — 15-30s: Hook visual -> Problema -> Virada -> Solucao -> CTA",
            "beat_1_hook": "Pattern interrupt visual nos primeiros 2 segundos",
            "beat_2_problem": "Mostrar a dor do publico de forma relatable",
            "beat_3_turn": "Momento 'aha' — revelar a solucao de forma surpreendente",
            "beat_4_cta": "CTA claro e direto",
            "specialist": "Storytelling Squad",
        },
    }

    # Compute overall QC pass rate
    qc_passed_count = sum(1 for c in creatives if c.get("qc_passed"))

    return {
        "tone": tone,
        "awareness_level": {
            "level": level_num,
            "level_key": awareness_level.get("level_key"),
            "description": awareness_level.get("description"),
            "headline_strategy": awareness_level.get("headline_strategy"),
        },
        "value_equation_applied": {
            "dream_outcome": value_equation.get("dream_outcome", ""),
            "offer_name": value_equation.get("offer_name", ""),
        },
        "grand_slam_offer": {
            "core_offer_name": grand_slam_offer.get("offer_name"),
            "bonus_count": len(grand_slam_offer.get("bonus_stack", [])),
            "guarantee_type": grand_slam_offer["guarantee"].get("type"),
        },
        "creatives": creatives,
        "lp_copy": lp_copy,
        "video_scripts": video_scripts,
        "qc_passed": f"{qc_passed_count}/{num_creatives}",
        "specialist_routing": "Copy Chief Routing ativo — especialista por medio e nivel de consciencia",
        "methodology_used": "copy_2.0_enhanced_v3",
    }


# ─── Social Strategy Builder (Heavily Enhanced) ────────────────────────────

def build_social_strategy(
    briefing: Dict,
    blueprint: Dict,
    active_platforms: List[str],
    insights: List[Dict],
    awareness_level: Dict,
) -> Dict:
    """
    Builds social media strategy with brand archetypes, content pillars,
    identity prism, distinctive assets, and movement content.
    """
    bp_payload = blueprint.get("blueprint_payload") or blueprint.get("payload") or {}
    if isinstance(bp_payload, str):
        try:
            bp_payload = json.loads(bp_payload)
        except (json.JSONDecodeError, AttributeError):
            bp_payload = {}

    differentials = briefing.get("differentials") or briefing.get("diferenciais") or ""
    if isinstance(differentials, list):
        differentials = ", ".join(str(d) for d in differentials)

    main_products = briefing.get("main_products") or briefing.get("produtos_servicos") or ""
    if isinstance(main_products, list):
        main_products = ", ".join(str(p) for p in main_products)

    target_desc = briefing.get("target_audience_description") or briefing.get("publico_alvo") or ""
    brand_name = briefing.get("brand_name") or briefing.get("nome_marca") or "a marca"
    brand_voice = (briefing.get("brand_voice") or briefing.get("tom_de_voz") or "").lower()

    # --- Brand Archetype Detection ---
    archetype_scores = {}
    for arch in BRAND_ARCHETYPES_ENHANCED:
        score = 0
        arch_tone = arch.get("tone", "").lower()
        arch_content = arch.get("content_attracts", "").lower()
        arch_desire = arch.get("desire", "").lower()

        # Score by matching briefing keywords
        text_pool = f"{brand_voice} {differentials} {main_products}".lower()
        for keyword in arch_tone.split(",") + arch_content.split(",") + arch_desire.split(","):
            kw = keyword.strip()
            if kw and kw in text_pool:
                score += 2

        # Bonus for tone match
        if any(t in brand_voice for t in arch_tone.split(",")):
            score += 3

        archetype_scores[arch["name"]] = score

    # Pick top 2 archetypes
    sorted_archetypes = sorted(archetype_scores.items(), key=lambda x: x[1], reverse=True)
    primary_archetype = next(
        (a for a in BRAND_ARCHETYPES_ENHANCED if a["name"] == sorted_archetypes[0][0]),
        BRAND_ARCHETYPES_ENHANCED[0],
    )
    secondary_archetype = next(
        (a for a in BRAND_ARCHETYPES_ENHANCED if a["name"] == sorted_archetypes[1][0]),
        BRAND_ARCHETYPES_ENHANCED[1],
    ) if len(sorted_archetypes) > 1 else None

    # --- Content Pillars with narrative templates ---
    pillars = []
    for p_template in CONTENT_PILLARS_TEMPLATES:
        examples = _generate_pillar_examples(p_template["name"], main_products, differentials)
        pillars.append({
            **p_template,
            "examples": examples,
            "archetype_alignment": primary_archetype["name"],
        })

    # --- Identity Prism (Kapferer) ---
    identity_prism = {}
    for facet_def in IDENTITY_PRISM:
        facet = facet_def["facet"]
        # Auto-map from briefing fields
        if facet == "physique":
            identity_prism[facet] = {
                "description": facet_def["question"],
                "brand_answer": f"Identidade visual de {brand_name}: definir cores, fontes e estilo fotografico",
                "social_application": facet_def["social_application"],
            }
        elif facet == "personality":
            identity_prism[facet] = {
                "description": facet_def["question"],
                "brand_answer": f"Tom de voz: {brand_voice or 'a definir'}. Personalidade: {primary_archetype['tone']}",
                "social_application": facet_def["social_application"],
            }
        elif facet == "culture":
            identity_prism[facet] = {
                "description": facet_def["question"],
                "brand_answer": f"Valores: {differentials[:100] if differentials else 'a definir'}",
                "social_application": facet_def["social_application"],
            }
        elif facet == "relationship":
            identity_prism[facet] = {
                "description": facet_def["question"],
                "brand_answer": f"Relacao tipo {primary_archetype['name']}: {primary_archetype.get('desire', '')}",
                "social_application": facet_def["social_application"],
            }
        elif facet == "reflection":
            identity_prism[facet] = {
                "description": facet_def["question"],
                "brand_answer": f"Publico-alvo quer ser visto como: {target_desc[:100] if target_desc else 'referencia no segmento'}",
                "social_application": facet_def["social_application"],
            }
        elif facet == "self_image":
            identity_prism[facet] = {
                "description": facet_def["question"],
                "brand_answer": f"O cliente se sente: empoderado, conectado, parte de algo maior com {brand_name}",
                "social_application": facet_def["social_application"],
            }

    # --- Distinctive Assets (Byron Sharp) ---
    distinctive_assets = []
    for asset_template in DISTINCTIVE_ASSETS_TEMPLATE:
        distinctive_assets.append({
            **asset_template,
            "brand_recommendation": f"{brand_name}: definir e padronizar {asset_template['type']}",
            "priority": "alta" if asset_template["type"] in ["cor", "tagline", "personagem"] else "media",
        })

    # --- Movement Content (Russell Brunson) ---
    movement_posts = []
    for mv in MOVEMENT_CONTENT:
        movement_posts.append({
            **mv,
            "brand_application": f"{brand_name}: {mv['description'][:100]}",
            "platforms_suggested": active_platforms[:2],
        })

    # --- Generate Posts (enhanced) ---
    suggested_posts = _generate_social_posts(
        platforms=active_platforms,
        pillars=pillars,
        differentials=differentials,
        products=main_products,
        movement_content=MOVEMENT_CONTENT,
    )

    # --- Platform benchmarks ---
    platform_benchmarks = {}
    for plat in active_platforms:
        social_info = SOCIAL_PLATFORMS.get(plat, {})
        if social_info:
            platform_benchmarks[plat] = {
                "formats": social_info.get("formats", []),
                "posts_week": social_info.get("posts_week", 2),
                "hashtags": social_info.get("hashtags", "5-10"),
                "benchmarks": social_info.get("benchmarks", {}),
            }

    # Narrative templates used
    narrative_templates_used = list(set(
        p.get("narrative_template", "story_circle") for p in pillars
    ))

    return {
        "archetype": {
            "primary": primary_archetype,
            "secondary": secondary_archetype,
        },
        "content_pillars": pillars,
        "identity_prism": identity_prism,
        "distinctive_assets": distinctive_assets,
        "movement_content": movement_posts,
        "suggested_posts": suggested_posts,
        "platform_benchmarks": platform_benchmarks,
        "narrative_templates_used": narrative_templates_used,
        "total_posts_suggested": len(suggested_posts),
        "methodology_used": "social_2.0_enhanced_v3",
    }


# ─── Pillars & Milestones Builder ──────────────────────────────────────────

def build_pillars_and_milestones(
    blueprint: Dict,
    funnel: Dict,
    traffic: Dict,
    quarter: str,
) -> Dict:
    """Builds 4 strategic pillars and 6 quarterly milestones."""
    bp_payload = blueprint.get("blueprint_payload") or blueprint.get("payload") or {}
    if isinstance(bp_payload, str):
        try:
            bp_payload = json.loads(bp_payload)
        except (json.JSONDecodeError, AttributeError):
            bp_payload = {}

    maturity = (bp_payload.get("fase_maturidade") or bp_payload.get("maturity_phase") or "crescimento").lower()

    # --- 4 Pillars ---
    pillars = [
        {
            "name": "Aquisicao & Trafego",
            "description": f"Estruturar campanhas pagas em {', '.join(traffic.get('strategies_per_platform', {}).keys())} com budget de R$ {traffic.get('total_budget_brl', 0):,.0f}/mes",
            "kpi_primary": "CPL / CAC",
            "kpi_secondary": "CTR, Impressoes",
        },
        {
            "name": "Conversao & Funil",
            "description": f"Otimizar funil {funnel.get('funnel_type', 'hibrido')} com {len(funnel.get('journey', []))} etapas",
            "kpi_primary": "Taxa de Conversao",
            "kpi_secondary": "CPL, ROAS",
        },
        {
            "name": "Conteudo & Marca",
            "description": "Produzir conteudo pillar-based com narrativas e posicionamento de marca",
            "kpi_primary": "Engajamento, Alcance",
            "kpi_secondary": "Seguidores, Share of Voice",
        },
        {
            "name": "Inteligencia & Otimizacao",
            "description": "Dashboard, analise de dados, testes A/B e otimizacao continua",
            "kpi_primary": "ROAS, LTV/CAC",
            "kpi_secondary": "Confianca do modelo, Quality Score",
        },
    ]

    # --- Parse quarter for timeline ---
    try:
        q_num = int(quarter.split("Q")[1].split("-")[0])
        q_year = int(quarter.split("-")[1])
    except (IndexError, ValueError):
        q_num = 1
        q_year = date.today().year

    month_start = (q_num - 1) * 3 + 1

    # --- 6 Milestones ---
    milestones = [
        {
            "id": 1,
            "name": "Setup & Lancamento",
            "week": "Semana 1-2",
            "month": f"{q_year}-{month_start:02d}",
            "deliverables": [
                "Campanhas estruturadas e publicadas",
                "Pixel/conversoes configurados",
                "Dashboard operacional",
            ],
        },
        {
            "id": 2,
            "name": "Primeira Otimizacao",
            "week": "Semana 3-4",
            "month": f"{q_year}-{month_start:02d}",
            "deliverables": [
                "Analise de primeiros dados",
                "Pausar drenos (CPL > 2x meta)",
                "Escalar winners iniciais",
            ],
        },
        {
            "id": 3,
            "name": "Escala Controlada",
            "week": "Semana 5-6",
            "month": f"{q_year}-{month_start + 1:02d}",
            "deliverables": [
                "Aumentar budget em campaigns winners",
                "Teste A/B de criativos novos",
                "Revisao de copy e hooks",
            ],
        },
        {
            "id": 4,
            "name": "Refinamento de Funil",
            "week": "Semana 7-8",
            "month": f"{q_year}-{month_start + 1:02d}",
            "deliverables": [
                "Otimizar LP (teste de headline, CTA)",
                "Sequencia de email/nutricao ativa",
                "Retargeting otimizado",
            ],
        },
        {
            "id": 5,
            "name": "Performance Review",
            "week": "Semana 9-10",
            "month": f"{q_year}-{month_start + 2:02d}",
            "deliverables": [
                "Relatorio de performance completo",
                "Analise de ROAS por campanha",
                "Definicao de budget para proximo quarter",
            ],
        },
        {
            "id": 6,
            "name": "Consolidacao & Planejamento",
            "week": "Semana 11-12",
            "month": f"{q_year}-{month_start + 2:02d}",
            "deliverables": [
                "Documentar aprendizados do quarter",
                "Preparar roadmap do proximo quarter",
                "Apresentacao de resultados ao cliente",
            ],
        },
    ]

    return {
        "pillars": pillars,
        "milestones": milestones,
        "quarter": quarter,
        "maturity_phase": maturity,
    }


# ─── Optimizations Builder ─────────────────────────────────────────────────

def build_optimizations(
    platform_data: Dict[str, Dict],
    blueprint_payload: Dict,
) -> Dict:
    """
    Builds optimization recommendations based on platform performance data.
    """
    optimizations = []
    drains_total = []

    for plat, data in platform_data.items():
        cpl = data.get("cpl") or data.get("avg_cpl") or 0
        ctr = data.get("ctr", 0)
        spend = data.get("spend", 0)

        # Get benchmark for comparison
        bench = PLATFORM_BENCHMARKS.get(plat, {})
        bench_ctr = bench.get("ctr_good", 1.0)

        if ctr > 0 and ctr < bench_ctr * 0.5:
            optimizations.append({
                "platform": plat,
                "type": "ctr_baixo",
                "severity": "alta",
                "recommendation": f"CTR de {ctr:.2f}% esta muito abaixo do benchmark ({bench_ctr}%). Testar novos criativos e revisar segmentacao.",
                "action": "Trocar criativos, testar hooks mais fortes, revisar audiencia",
            })

        if cpl > 0 and spend > 500:
            # Identify drains
            entries = data.get("entries", [])
            plat_drains = identify_drains(entries, cpl)
            if plat_drains:
                drains_total.extend(plat_drains)
                optimizations.append({
                    "platform": plat,
                    "type": "drenos_identificados",
                    "severity": "alta",
                    "recommendation": f"{len(plat_drains)} campanhas com CPL > 2x a media. Pausar ou otimizar.",
                    "action": "Pausar drenos, realocar budget para winners",
                    "drains": plat_drains,
                })

        # Frequency check (Meta specific)
        if plat == "meta" and bench.get("frequency_max"):
            optimizations.append({
                "platform": plat,
                "type": "frequencia",
                "severity": "media",
                "recommendation": f"Monitorar frequencia (max {bench['frequency_max']}). Acima disso: fadiga de criativo.",
                "action": "Rotar criativos semanalmente, expandir publico se frequencia alta",
            })

    return {
        "optimizations": optimizations,
        "drains": drains_total[:10],
        "total_optimizations": len(optimizations),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# PART 3 — OPERATIONAL ROADMAP + ORCHESTRATOR + CLI
# ═══════════════════════════════════════════════════════════════════════════════


# ─── Operational Roadmap Builder (Enhanced) ─────────────────────────────────

def build_operational_roadmap(
    estrategico_payload: Dict,
    briefing: Dict,
    quarter: str,
) -> Dict:
    """
    Converts strategic roadmap into operational tasks with deadlines,
    owners, and deliverables. Enhanced with specialist routing, framework
    info, narrative templates, and presentation task.
    """
    # Parse quarter for date calculation
    try:
        q_num = int(quarter.split("Q")[1].split("-")[0])
        q_year = int(quarter.split("-")[1])
    except (IndexError, ValueError):
        q_num = 1
        q_year = date.today().year

    month_start = (q_num - 1) * 3 + 1
    quarter_start = date(q_year, month_start, 1)

    tasks = []
    task_id = 0

    # --- Traffic Tasks ---
    traffic = estrategico_payload.get("traffic_strategy") or {}
    for plat, strat in (traffic.get("strategies_per_platform") or {}).items():
        for campaign in strat.get("campaigns", []):
            task_id += 1
            tasks.append({
                "id": task_id,
                "type": "traffic",
                "platform": plat,
                "name": campaign.get("name", f"Campanha {plat}"),
                "description": f"Configurar e lancar: {campaign.get('objective', '')} | Targeting: {campaign.get('targeting', '')}",
                "budget_brl": campaign.get("budget_brl", 0),
                "owner": "Gestor de Trafego",
                "deadline": (quarter_start + timedelta(days=7)).isoformat(),
                "status": "pendente",
                "priority": "alta",
            })

    # --- Creative Tasks ---
    copy = estrategico_payload.get("copy_strategy") or {}
    for creative in (copy.get("creatives") or []):
        task_id += 1
        specialist = creative.get("specialist_routing", {})
        tasks.append({
            "id": task_id,
            "type": "creative",
            "name": f"Criativo #{creative.get('id', task_id)}: {creative.get('approach', '')} | {creative.get('creative_type', '')}",
            "description": f"Hook: {(creative.get('hook') or '')[:80]} | Framework: {creative.get('framework', '')}",
            "funnel_stage": creative.get("funnel_stage", ""),
            "framework_used": creative.get("framework", ""),
            "specialist_routing": specialist.get("specialist", "Copy Squad"),
            "qc_passed": creative.get("qc_passed", False),
            "owner": "Copywriter / Designer",
            "deadline": (quarter_start + timedelta(days=14)).isoformat(),
            "status": "pendente",
            "priority": "alta" if creative.get("funnel_stage", "").startswith("fundo") else "media",
        })

    # --- Social Tasks ---
    social = estrategico_payload.get("social_strategy") or {}
    for post in (social.get("suggested_posts") or [])[:20]:  # cap at 20
        task_id += 1
        tasks.append({
            "id": task_id,
            "type": "social",
            "platform": post.get("platform", ""),
            "name": f"Post {post.get('platform', '')} — {post.get('pillar', '')} ({post.get('format', '')})",
            "description": (post.get("content_idea") or "")[:120],
            "narrative_template": post.get("narrative_template", ""),
            "brand_assets": post.get("brand_assets", []),
            "movement_type": post.get("movement_type"),
            "owner": "Social Media",
            "deadline": (quarter_start + timedelta(days=21)).isoformat(),
            "status": "pendente",
            "priority": "media",
        })

    # --- LP Task ---
    lp = copy.get("lp_copy")
    if lp:
        task_id += 1
        tasks.append({
            "id": task_id,
            "type": "landing_page",
            "name": "Landing Page — Grand Slam Offer",
            "description": f"LP com headline: {(lp.get('headline') or '')[:80]}",
            "sections_count": len(lp.get("sections", [])),
            "owner": "Copywriter + Dev/Designer",
            "deadline": (quarter_start + timedelta(days=14)).isoformat(),
            "status": "pendente",
            "priority": "alta",
        })

    # --- Video Script Tasks ---
    video_scripts = copy.get("video_scripts", {})
    for script_key, script in video_scripts.items():
        task_id += 1
        tasks.append({
            "id": task_id,
            "type": "video_script",
            "name": f"Video Script — {script_key}",
            "description": f"Estrutura: {script.get('structure', '')[:100]} | Especialista: {script.get('specialist', '')}",
            "framework_used": script_key,
            "specialist_routing": script.get("specialist", ""),
            "owner": "Copywriter + Videomaker",
            "deadline": (quarter_start + timedelta(days=21)).isoformat(),
            "status": "pendente",
            "priority": "media",
        })

    # --- Optimization Tasks ---
    optimizations = estrategico_payload.get("optimizations") or {}
    for opt in (optimizations.get("optimizations") or [])[:5]:
        task_id += 1
        tasks.append({
            "id": task_id,
            "type": "optimization",
            "name": f"Otimizacao {opt.get('platform', '')}: {opt.get('type', '')}",
            "description": (opt.get("recommendation") or "")[:150],
            "action": opt.get("action", ""),
            "severity": opt.get("severity", "media"),
            "owner": "Gestor de Trafego",
            "deadline": (quarter_start + timedelta(days=30)).isoformat(),
            "status": "pendente",
            "priority": "alta" if opt.get("severity") == "alta" else "media",
        })

    # --- Milestone Tasks ---
    milestones = estrategico_payload.get("pillars_milestones", {}).get("milestones", [])
    for ms in milestones:
        task_id += 1
        tasks.append({
            "id": task_id,
            "type": "milestone",
            "name": f"Milestone {ms.get('id', '')}: {ms.get('name', '')}",
            "description": f"Semana: {ms.get('week', '')} | Entregas: {', '.join(ms.get('deliverables', [])[:3])}",
            "deliverables": ms.get("deliverables", []),
            "owner": "Equipe Completa",
            "deadline": f"{ms.get('month', '')}-15",
            "status": "pendente",
            "priority": "media",
        })

    # --- Presentation Task (NEW) ---
    task_id += 1
    client_name = briefing.get("brand_name") or briefing.get("nome_marca") or "Cliente"
    presentation_task = {
        "id": task_id,
        "type": "presentation",
        "name": f"Apresentacao de Planejamento {quarter} — {client_name}",
        "description": f"Montar apresentacao com diagnostico, estrategia e cronograma para {client_name}",
        "sections": [
            "Capa", "Diagnostico", "Estrategia de Funil",
            "Estrategia de Copy", "Estrategia Social",
            "Cronograma", "Proximos Passos",
        ],
        "owner": "Account / Estrategista",
        "deadline": (quarter_start + timedelta(days=7)).isoformat(),
        "status": "pendente",
        "priority": "alta",
    }
    tasks.append(presentation_task)

    # --- Summary ---
    task_summary = {}
    for t in tasks:
        ttype = t.get("type", "other")
        task_summary[ttype] = task_summary.get(ttype, 0) + 1

    return {
        "tasks": tasks,
        "total_tasks": len(tasks),
        "task_summary": task_summary,
        "quarter": quarter,
        "presentation_task": presentation_task,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ─── Client Presentation Builder (NEW) ─────────────────────────────────────

def build_client_presentation(
    estrategico_payload: Dict,
    briefing: Dict,
    client_name: str,
) -> Dict:
    """
    Generates a structured presentation payload for the client.
    7 sections: Capa, Diagnostico, Estrategia de Funil, Estrategia de Copy,
    Estrategia Social, Cronograma, Proximos Passos.
    """
    quarter = estrategico_payload.get("quarter", detect_quarter())
    copy_strategy = estrategico_payload.get("copy_strategy", {})
    social_strategy = estrategico_payload.get("social_strategy", {})
    funnel_strategy = estrategico_payload.get("funnel_strategy", {})
    pillars_milestones = estrategico_payload.get("pillars_milestones", {})
    traffic_strategy = estrategico_payload.get("traffic_strategy", {})
    awareness = estrategico_payload.get("awareness_level", {})
    value_eq = estrategico_payload.get("value_equation", {})

    # Parse quarter for period string
    try:
        q_num = int(quarter.split("Q")[1].split("-")[0])
        q_year = int(quarter.split("-")[1])
        months_map = {1: "Jan-Mar", 2: "Abr-Jun", 3: "Jul-Set", 4: "Out-Dez"}
        period = f"{months_map.get(q_num, 'Q?')} {q_year}"
    except (IndexError, ValueError):
        period = quarter

    # SWOT from blueprint
    bp_payload = estrategico_payload.get("blueprint_raw", {})
    if isinstance(bp_payload, str):
        try:
            bp_payload = json.loads(bp_payload)
        except (json.JSONDecodeError, AttributeError):
            bp_payload = {}
    swot = bp_payload.get("swot") or bp_payload.get("analise_swot") or {}

    # --- Build sections ---
    sections = []

    # 1. Capa
    sections.append({
        "order": 1,
        "title": "Capa",
        "content": {
            "client_name": client_name,
            "quarter": quarter,
            "period": period,
            "subtitle": f"Planejamento Estrategico de Marketing Digital — {period}",
            "generated_by": "Cative Intelligence Hub v3.0",
        },
    })

    # 2. Diagnostico
    maturity = awareness.get("maturity_detected", "nao detectado")
    sections.append({
        "order": 2,
        "title": "Diagnostico",
        "content": {
            "maturity_phase": maturity,
            "awareness_level": awareness.get("level_key", "solution_aware"),
            "awareness_description": awareness.get("description", ""),
            "swot_summary": {
                "strengths": (swot.get("forcas") or swot.get("strengths") or ["A definir"])[:3],
                "weaknesses": (swot.get("fraquezas") or swot.get("weaknesses") or ["A definir"])[:3],
                "opportunities": (swot.get("oportunidades") or swot.get("opportunities") or ["A definir"])[:3],
                "threats": (swot.get("ameacas") or swot.get("threats") or ["A definir"])[:3],
            },
            "value_equation_summary": {
                "dream_outcome": value_eq.get("dream_outcome", ""),
                "offer_name": value_eq.get("offer_name", ""),
            },
        },
    })

    # 3. Estrategia de Funil
    sections.append({
        "order": 3,
        "title": "Estrategia de Funil",
        "content": {
            "funnel_type": funnel_strategy.get("funnel_type", "hibrido"),
            "journey": funnel_strategy.get("journey", []),
            "justification": funnel_strategy.get("justification", ""),
        },
    })

    # 4. Estrategia de Copy
    sample_hooks = [
        c.get("hook", "")[:80]
        for c in (copy_strategy.get("creatives") or [])[:5]
    ]
    sections.append({
        "order": 4,
        "title": "Estrategia de Copy",
        "content": {
            "tone": copy_strategy.get("tone", ""),
            "awareness_approach": copy_strategy.get("awareness_level", {}),
            "sample_hooks": sample_hooks,
            "total_creatives": len(copy_strategy.get("creatives", [])),
            "qc_results": copy_strategy.get("qc_passed", ""),
            "methodology": copy_strategy.get("methodology_used", ""),
        },
    })

    # 5. Estrategia Social
    sections.append({
        "order": 5,
        "title": "Estrategia Social",
        "content": {
            "archetype": {
                "primary": (social_strategy.get("archetype", {}).get("primary") or {}).get("name", ""),
                "secondary": (social_strategy.get("archetype", {}).get("secondary") or {}).get("name", ""),
            },
            "pillars": [p.get("name", "") for p in social_strategy.get("content_pillars", [])],
            "total_posts": social_strategy.get("total_posts_suggested", 0),
            "movement_content": [m.get("type", "") for m in social_strategy.get("movement_content", [])],
            "calendar_preview": "Calendario editorial disponivel no roadmap operacional",
        },
    })

    # 6. Cronograma
    sections.append({
        "order": 6,
        "title": "Cronograma",
        "content": {
            "milestones": [
                {
                    "name": ms.get("name", ""),
                    "week": ms.get("week", ""),
                    "deliverables": ms.get("deliverables", []),
                }
                for ms in pillars_milestones.get("milestones", [])
            ],
            "budget_total": traffic_strategy.get("total_budget_brl", 0),
        },
    })

    # 7. Proximos Passos
    sections.append({
        "order": 7,
        "title": "Proximos Passos",
        "content": {
            "actions": [
                "Aprovar criativos e copy (ate semana 1)",
                "Configurar campanhas e pixels (ate semana 2)",
                "Lancamento das primeiras campanhas (semana 2)",
                "Primeira revisao de performance (semana 4)",
                "Reuniao de alinhamento quinzenal",
                "Relatorio mensal com KPIs e recomendacoes",
            ],
            "contact": "Equipe Cative — suporte e acompanhamento continuo",
        },
    })

    return {
        "client_name": client_name,
        "quarter": quarter,
        "period": period,
        "sections": sections,
        "total_sections": len(sections),
        "generated_at": datetime.utcnow().isoformat(),
    }


# ─── Confidence Score (Enhanced) ───────────────────────────────────────────

def compute_confidence(
    blueprint: Dict,
    briefing: Dict,
    metas: Optional[Dict],
    client: Optional[Dict],
    insights: List[Dict],
    awareness_diagnosed: bool = False,
    value_equation_built: bool = False,
) -> float:
    """
    Computes a confidence score (0.0 - 1.0) for the roadmap.
    Based on data completeness and quality signals.
    """
    score = 0.0

    # Blueprint exists (mandatory)
    if blueprint:
        score += 0.25

    # Briefing completeness
    if briefing:
        score += 0.10
        key_fields = [
            "differentials", "diferenciais",
            "target_audience_description", "publico_alvo",
            "main_products", "produtos_servicos",
            "sales_channels", "canais_venda",
        ]
        filled = sum(1 for f in key_fields if briefing.get(f))
        score += 0.10 * (filled / len(key_fields))

    # Metas/MPV exists
    if metas:
        score += 0.15

    # Client with ad accounts
    if client:
        accounts = client.get("client_ad_accounts", [])
        if accounts and len(accounts) > 0:
            score += 0.10

    # Analyst insights
    if insights and len(insights) > 0:
        score += 0.05
        if len(insights) >= 3:
            score += 0.05

    # Historical metrics (implicit: if we got this far)
    score += 0.10

    # NEW: awareness level diagnosed
    if awareness_diagnosed:
        score += 0.05

    # NEW: value equation built
    if value_equation_built:
        score += 0.05

    return round(min(score, 1.0), 2)


# ─── Evolution Notes ───────────────────────────────────────────────────────

def build_evolution_notes(previous_roadmaps: List[Dict]) -> Dict:
    """
    Analyzes previous roadmaps for evolution context.
    Returns evolution notes for the new roadmap.
    """
    if not previous_roadmaps:
        return {
            "has_history": False,
            "note": "Primeiro roadmap deste cliente. Sem historico de evolucao.",
            "previous_quarters": [],
        }

    previous_quarters = []
    for rm in previous_roadmaps[:3]:
        payload = rm.get("roadmap_payload") or rm.get("payload") or {}
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except (json.JSONDecodeError, AttributeError):
                payload = {}

        prev_q = payload.get("quarter", rm.get("quarter", ""))
        prev_confidence = payload.get("confidence_score", 0)
        prev_methodology = payload.get("methodology_used", "")

        previous_quarters.append({
            "quarter": prev_q,
            "confidence": prev_confidence,
            "methodology": prev_methodology,
            "created_at": rm.get("created_at", ""),
        })

    return {
        "has_history": True,
        "note": f"Evolucao: {len(previous_roadmaps)} roadmaps anteriores encontrados.",
        "previous_quarters": previous_quarters,
        "continuity_suggestion": (
            "Manter estrategias vencedoras dos quarters anteriores. "
            "Escalar o que funcionou, pivotar o que nao performou."
        ),
    }


# ─── Main Orchestrator — build_roadmap ─────────────────────────────────────

def build_roadmap(
    client_id: str,
    client_name: str,
    quarter: str,
    dry_run: bool = False,
) -> Dict:
    """
    Main orchestrator. Reads all data, builds all strategies,
    assembles strategic + operational roadmaps, writes to Supabase.
    """
    t_start = time.time()
    run_id_est = str(uuid.uuid4())
    run_id_ope = str(uuid.uuid4())
    result = {"client_id": client_id, "client_name": client_name, "quarter": quarter}

    print(f"\n{'='*60}")
    print(f"  ROADMAP AGENT v3.0 — {client_name}")
    print(f"  Quarter: {quarter} | Client: {client_id[:8]}...")
    print(f"  Dry Run: {dry_run}")
    print(f"{'='*60}\n")

    # --- Step 1: Read all data sources ---
    print("[1/16] Lendo dados...")

    blueprint = read_blueprint(client_id)
    if not blueprint:
        print("  [warn] Blueprint nao encontrado no Supabase — o Roadmap sera gerado sem dados de Blueprint.")
        blueprint = {}

    briefing = read_briefing(client_id)
    if not briefing:
        print("  [warn] Briefing nao encontrado — o Roadmap sera gerado com dados limitados.")
        briefing = {}

    metas = read_metas(client_id)
    if not metas:
        print("  [warn] MPV/Metas nao encontrado — usando defaults")

    client = read_client_with_accounts(client_id)
    insights = read_analyst_insights(client_id)
    metrics = read_metrics(client_id)
    previous_roadmaps = read_previous_roadmaps(client_id)

    active_platforms = get_active_platforms(client) if client else ["meta"]
    platform_data = aggregate_metrics_by_platform(metrics)

    print(f"  Blueprint: OK | Briefing: OK | Metas: {'OK' if metas else 'WARN'}")
    print(f"  Plataformas ativas: {active_platforms}")
    print(f"  Metricas: {len(metrics)} registros | Insights: {len(insights)}")

    if not dry_run:
        log_agent_start(AGENT_NAME_ESTRATEGICO, client_id, run_id_est, LAYERS_ESTRATEGICO)

    try:
        # --- Step 2: Diagnose awareness level (NEW) ---
        print("[2/16] Diagnosticando nivel de consciencia (Schwartz)...")
        awareness = diagnose_awareness_level(briefing, metrics, blueprint)
        print(f"  Nivel: {awareness['level']} ({awareness['level_key']}) — {awareness['rationale'][:100]}")

        # --- Step 3: Build value equation (NEW) ---
        print("[3/16] Construindo Equacao de Valor (Hormozi)...")
        value_eq = build_value_equation(briefing, metas)
        print(f"  Offer Name: {value_eq.get('offer_name', 'N/A')}")

        # --- Step 4: Build Grand Slam Offer (NEW) ---
        print("[4/16] Montando Grand Slam Offer (Hormozi)...")
        grand_slam = build_grand_slam_offer(value_eq, briefing)
        print(f"  Core Offer: {grand_slam['core_offer'].get('name', 'N/A')}")
        print(f"  Bonus Stack: {len(grand_slam.get('bonus_stack', []))} bonus")

        # --- Step 5: Build funnel strategy ---
        print("[5/16] Construindo estrategia de funil...")
        funnel = build_funnel_strategy(blueprint, briefing, metas, insights, active_platforms)
        print(f"  Funnel Type: {funnel.get('funnel_type', 'N/A')} | Etapas: {len(funnel.get('journey', []))}")

        # --- Step 6: Build traffic strategy ---
        print("[6/16] Construindo estrategia de trafego...")
        traffic = build_traffic_strategy(
            active_platforms, briefing, metas, blueprint, platform_data, metrics
        )
        print(f"  Budget: R$ {traffic.get('total_budget_brl', 0):,.0f}/mes | Plataformas: {len(traffic.get('strategies_per_platform', {}))}")

        # --- Step 7: Build copy strategy (MPV Copy System hibrido) ---
        if _HYBRID_AVAILABLE and ANTHROPIC_API_KEY:
            print("[7/16] Construindo copy com MPV Copy System (5 camadas — Claude)...")
            copy = build_hybrid_copy_strategy(
                briefing=briefing,
                blueprint=blueprint,
                active_platforms=active_platforms,
                insights=insights,
                awareness_level=awareness,
                value_equation=value_eq,
                grand_slam_offer=grand_slam,
                num_creatives=6,
                api_key=ANTHROPIC_API_KEY,
            )
        else:
            print("[7/16] Construindo estrategia de copy (Copy 2.0 Enhanced — fallback)...")
            copy = build_copy_strategy(
                briefing, blueprint, active_platforms, insights,
                awareness, value_eq, grand_slam, num_creatives=12,
            )
        print(f"  Criativos: {len(copy.get('creatives', []))} | QC: {copy.get('qc_passed', 'N/A')}")
        print(f"  Methodology: {copy.get('methodology_used', 'N/A')}")
        print(f"  Copy real gerado: {copy.get('actual_copy_generated', False)}")

        # --- Step 8: Build social strategy (MPV Social System hibrido) ---
        if _HYBRID_AVAILABLE and ANTHROPIC_API_KEY:
            print("[8/16] Construindo social com MPV Social System (5 camadas — Claude)...")
            social = build_hybrid_social_strategy(
                briefing=briefing,
                blueprint=blueprint,
                active_platforms=active_platforms,
                insights=insights,
                awareness_level=awareness,
                api_key=ANTHROPIC_API_KEY,
            )
        else:
            print("[8/16] Construindo estrategia social (Social 2.0 Enhanced — fallback)...")
            social = build_social_strategy(
                briefing, blueprint, active_platforms, insights, awareness,
            )
        print(f"  Arquetipo: {(social.get('archetype') or {}).get('primary', {}).get('name', 'N/A')}")
        print(f"  Posts: {social.get('total_posts_suggested', 0)} | Pillars: {len(social.get('content_pillars', []))}")
        print(f"  Methodology: {social.get('methodology_used', 'N/A')}")

        # --- Step 9: Build pillars & milestones ---
        print("[9/16] Construindo pilares e marcos...")
        pillars_ms = build_pillars_and_milestones(blueprint, funnel, traffic, quarter)
        print(f"  Pilares: {len(pillars_ms.get('pillars', []))} | Milestones: {len(pillars_ms.get('milestones', []))}")

        # --- Step 10: Build optimizations ---
        print("[10/16] Gerando otimizacoes...")
        bp_payload = blueprint.get("blueprint_payload") or blueprint.get("payload") or {}
        if isinstance(bp_payload, str):
            try:
                bp_payload = json.loads(bp_payload)
            except (json.JSONDecodeError, AttributeError):
                bp_payload = {}
        optimizations = build_optimizations(platform_data, bp_payload)
        print(f"  Otimizacoes: {optimizations.get('total_optimizations', 0)} | Drenos: {len(optimizations.get('drains', []))}")

        # --- Step 11: Evolution notes ---
        print("[11/16] Analisando evolucao...")
        evolution = build_evolution_notes(previous_roadmaps)
        print(f"  Historico: {'Sim' if evolution['has_history'] else 'Nao'} — {evolution['note'][:80]}")

        # --- Step 12: Compute confidence (enhanced) ---
        print("[12/16] Calculando confianca...")
        confidence = compute_confidence(
            blueprint, briefing, metas, client, insights,
            awareness_diagnosed=True,
            value_equation_built=True,
        )
        print(f"  Confianca: {confidence:.0%}")

        # --- Step 13: Assemble strategic payload ---
        print("[13/16] Montando payload estrategico...")
        estrategico_payload = {
            "quarter": quarter,
            "client_id": client_id,
            "client_name": client_name,
            "awareness_level": {
                "level": awareness["level"],
                "level_key": awareness["level_key"],
                "description": awareness.get("description", ""),
                "headline_strategy": awareness.get("headline_strategy", ""),
                "rationale": awareness.get("rationale", ""),
                "maturity_detected": awareness.get("maturity_detected", ""),
            },
            "value_equation": value_eq,
            "grand_slam_offer": grand_slam,
            "funnel_strategy": funnel,
            "traffic_strategy": traffic,
            "copy_strategy": copy,
            "social_strategy": social,
            "pillars_milestones": pillars_ms,
            "optimizations": optimizations,
            "evolution": evolution,
            "confidence_score": confidence,
            "agent_version": AGENT_VERSION,
            "methodology_used": "roadmap_v3_mpv_copy_system" if (_HYBRID_AVAILABLE and ANTHROPIC_API_KEY) else "roadmap_v3_squad_enhanced",
            "squads_active": [
                "MPV Copy System", "Copy Squad", "Hormozi Squad", "Brand Squad",
                "Storytelling Squad", "Traffic Masters", "Movement Squad",
            ] if (_HYBRID_AVAILABLE and ANTHROPIC_API_KEY) else [
                "Copy Squad", "Hormozi Squad", "Brand Squad",
                "Storytelling Squad", "Traffic Masters", "Movement Squad",
            ],
            "hybrid_copy_active": _HYBRID_AVAILABLE and bool(ANTHROPIC_API_KEY),
            "generated_at": datetime.utcnow().isoformat(),
            "blueprint_raw": bp_payload,
        }

        # --- Step 14: Write strategic roadmap ---
        if dry_run:
            print("[14/16] [DRY RUN] Nao gravando roadmap estrategico.")
            est_id = f"dry-run-{uuid.uuid4()}"
        else:
            print("[14/16] Gravando roadmap estrategico no Supabase...")
            est_id = str(uuid.uuid4())
            r14 = _sb_exec(lambda: sb.table("client_roadmaps_estrategicos").insert({
                "id": est_id, "client_id": client_id, "agent_run_id": run_id_est,
                "quarter": quarter,
                "roadmap_payload": json.dumps(estrategico_payload, ensure_ascii=False, default=str),
                "confidence_score": confidence, "agent_version": AGENT_VERSION,
            }).execute())
            print(f"  Estrategico {'gravado' if r14 else 'gerado (sem banco)'}: {est_id[:8]}...")

        # --- Step 15: Build operational roadmap (enhanced) ---
        print("[15/16] Construindo roadmap operacional...")
        operacional_payload = build_operational_roadmap(estrategico_payload, briefing, quarter)
        print(f"  Tasks: {operacional_payload.get('total_tasks', 0)} | Tipos: {operacional_payload.get('task_summary', {})}")

        # --- Step 15b: Build client presentation (NEW) ---
        print("[15b/16] Montando apresentacao do cliente...")
        presentation = build_client_presentation(estrategico_payload, briefing, client_name)
        operacional_payload["presentation"] = presentation
        print(f"  Apresentacao: {presentation.get('total_sections', 0)} secoes")

        # --- Step 16: Write operational roadmap ---
        if dry_run:
            print("[16/16] [DRY RUN] Nao gravando roadmap operacional.")
            ope_id = f"dry-run-{uuid.uuid4()}"
        else:
            print("[16/16] Gravando roadmap operacional no Supabase...")
            ope_id = str(uuid.uuid4())
            r16 = _sb_exec(lambda: sb.table("client_roadmaps_operacionais").insert({
                "id": ope_id, "client_id": client_id, "agent_run_id": run_id_ope,
                "quarter": quarter, "strategic_roadmap_id": est_id,
                "roadmap_payload": json.dumps(operacional_payload, ensure_ascii=False, default=str),
                "agent_version": AGENT_VERSION,
            }).execute())
            print(f"  Operacional {'gravado' if r16 else 'gerado (sem banco)'}: {ope_id[:8]}...")

        duration_ms = int((time.time() - t_start) * 1000)

        if not dry_run:
            log_agent_complete(run_id_est, "client_roadmaps_estrategicos", est_id, duration_ms)
            log_agent_complete(run_id_ope, "client_roadmaps_operacionais", ope_id, duration_ms)

        print(f"\n{'='*60}")
        print(f"  ROADMAP CONCLUIDO em {duration_ms/1000:.1f}s")
        print(f"  Estrategico: {est_id[:12]}...")
        print(f"  Operacional: {ope_id[:12]}...")
        print(f"  Confianca: {confidence:.0%}")
        print(f"  Squads: Copy + Hormozi + Brand + Storytelling + Traffic + Movement")
        print(f"{'='*60}\n")

        return {
            **result,
            "status": "ok",
            "strategic_roadmap_id": est_id,
            "operational_roadmap_id": ope_id,
            "confidence_score": confidence,
            "duration_ms": duration_ms,
            "tasks_generated": operacional_payload.get("total_tasks", 0),
            "creatives_generated": len(copy.get("creatives", [])),
            "posts_generated": social.get("total_posts_suggested", 0),
            "awareness_level": awareness["level_key"],
            "methodology": "roadmap_v3_squad_enhanced",
        }

    except Exception as e:
        duration_ms = int((time.time() - t_start) * 1000)
        if not dry_run:
            log_agent_fail(run_id_est, str(e), duration_ms)
        print(f"\n  [ERRO] {e}")
        import traceback
        traceback.print_exc()
        return {**result, "status": "error", "error": str(e), "duration_ms": duration_ms}


# ─── CLI Entry Point ───────────────────────────────────────────────────────

def main():
    """CLI entry point for the Roadmap Agent."""
    parser = argparse.ArgumentParser(
        description="Agente Roadmap v3.0 — Cative Intelligence Hub (Squad-Enhanced)"
    )
    parser.add_argument("--client-id", type=str, help="UUID do cliente")
    parser.add_argument("--client-name", type=str, help="Nome do cliente (para display)")
    parser.add_argument("--client-segment", type=str, help="Segmento do cliente (ex: Beleza & Estética)")
    parser.add_argument("--quarter", type=str, help="Quarter alvo (ex: Q2-2026)")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar no Supabase")
    parser.add_argument("--batch", action="store_true", help="Processa todos os clientes ativos")

    args = parser.parse_args()

    quarter = args.quarter or detect_quarter()

    if args.batch:
        # --- Batch mode: all active clients ---
        clients = get_active_clients()
        if not clients:
            print("Nenhum cliente ativo encontrado.")
            sys.exit(0)

        print(f"\n  BATCH MODE — {len(clients)} clientes ativos")
        print(f"  Quarter: {quarter}\n")

        results = []
        for c in clients:
            cid = c["id"]
            cname = c.get("name", cid[:8])
            print(f"\n--- Processando: {cname} ({cid[:8]}...) ---")
            r = build_roadmap(cid, cname, quarter, dry_run=args.dry_run)
            results.append(r)
            # Small delay between clients
            time.sleep(1)

        # Summary
        ok = sum(1 for r in results if r.get("status") == "ok")
        err = sum(1 for r in results if r.get("status") == "error")
        print(f"\n{'='*60}")
        print(f"  BATCH CONCLUIDO: {ok} OK / {err} ERROS / {len(results)} TOTAL")
        print(f"{'='*60}\n")

        if err > 0:
            for r in results:
                if r.get("status") == "error":
                    print(f"  ERRO: {r.get('client_name', '?')} — {r.get('error', '?')}")

    else:
        # --- Single client mode ---
        if not args.client_id:
            # Interactive: list clients and let user pick
            clients = get_active_clients()
            if not clients:
                print("Nenhum cliente ativo encontrado.")
                sys.exit(0)

            print("\nClientes ativos:")
            for i, c in enumerate(clients):
                print(f"  [{i}] {c.get('name', 'N/A')} — {c['id'][:12]}...")

            try:
                choice = int(input("\nEscolha o numero do cliente: "))
                selected = clients[choice]
                cid = selected["id"]
                cname = selected.get("name", cid[:8])
            except (ValueError, IndexError):
                print("Selecao invalida.")
                sys.exit(1)
        else:
            cid = args.client_id
            cname = args.client_name or cid[:8]

        result = build_roadmap(cid, cname, quarter, dry_run=args.dry_run)

        if result.get("status") in ("ok", "dry_run"):
            print(f"ROADMAP_JSON_RESULT:{json.dumps(result, ensure_ascii=False, default=str)}")
            sys.exit(0)
        else:
            print(f"ROADMAP_JSON_RESULT:{json.dumps(result, ensure_ascii=False, default=str)}")
            print(f"\nERRO: {result.get('error', 'Desconhecido')}")
            sys.exit(1)


if __name__ == "__main__":
    main()
