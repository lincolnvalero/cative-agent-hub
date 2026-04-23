#!/usr/bin/env python3
"""Executa copy_hybrid_agent em modo url e salva resultado completo em JSON."""
import json, sys, os, pathlib

# garante que importa do diretório correto
ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
load_dotenv(dotenv_path=str(ROOT / ".env"), override=True)

from copy_hybrid_agent import run_url_mode

API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
if not API_KEY:
    print("ERRO: ANTHROPIC_API_KEY não encontrada no .env")
    sys.exit(1)

OUTPUT = ROOT / "_resultado_cative.json"

result = run_url_mode(
    company       = "Agência Cative",
    segment       = "Agência de Comunicação e Marketing",
    url           = "https://cativecomunicacao.com.br",
    social        = "@agenciacative",
    briefing_text = (
        "A Cative é uma agência de comunicação completa, com foco em MPV "
        "(Mínimo Produto Viável de Marketing). Atende mais de 300 clientes, "
        "com cases como Shazan (+90% em leads) e BCASA (+166% em conversão). "
        "Metodologia proprietária que integra tráfego pago, branding, copy e "
        "automação. Público-alvo: empresas B2B e B2C que precisam escalar "
        "resultados de marketing sem desperdício de verba."
    ),
    num_ads    = 3,
    num_social = 3,
    api_key    = API_KEY,
    dry_run    = True,
)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2, default=str)

print(f"\nResultado salvo em: {OUTPUT}")
