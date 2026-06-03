import { NextResponse } from 'next/server'
import { readFileSync, existsSync } from 'fs'
import { join } from 'path'
import { agents, CATEGORY_LABELS } from '@/lib/agents'

const BASE_URL = 'https://cative-agent-hub-web.vercel.app'

export async function GET(
  _req: Request,
  { params }: { params: { slug: string } }
) {
  const { slug } = params
  const agent = agents.find((a) => a.id === slug)

  if (!agent) {
    return NextResponse.json(
      {
        error: 'Agente não encontrado',
        available: agents.map((a) => a.id),
        hub: BASE_URL,
      },
      { status: 404 }
    )
  }

  // Lê o arquivo .md com a definição completa do agente
  const filePath = join(
    process.cwd(),
    'content',
    'agents',
    `${slug}.md`
  )

  let systemPrompt = ''
  let rawContent = ''

  if (existsSync(filePath)) {
    rawContent = readFileSync(filePath, 'utf-8')
    // Remove o frontmatter YAML (entre os --- delimitadores)
    systemPrompt = rawContent.replace(/^---[\s\S]*?---\n+/, '').trim()
  }

  return NextResponse.json({
    // ── Identidade ──────────────────────────────────────────────────────────
    id: agent.id,
    name: agent.name,
    displayName: agent.displayName,
    description: agent.description,
    model: `claude-${agent.model}`,
    category: agent.category,
    categoryLabel: CATEGORY_LABELS[agent.category],
    tags: agent.tags,
    isCustom: agent.isCustom ?? false,

    // ── Instrução completa — use como system prompt ──────────────────────────
    // Este campo contém TODAS as regras, blocos, protocolos e checklist do agente.
    // Passe este conteúdo como system prompt para executar o agente em qualquer IA.
    systemPrompt,

    // ── Como usar ────────────────────────────────────────────────────────────
    usage: {
      invocation: `/${agent.id}`,
      modes: [
        {
          name: 'AUDIT',
          description:
            'Analisa o código e gera relatório de achados. Não modifica nada.',
          example: `/${agent.id} audite src/`,
        },
        {
          name: 'FIX',
          description:
            'Aplica UMA regra específica com protocolo SAFE-COMMIT e rollback automático.',
          example: `/${agent.id} aplique a regra de complexidade ciclomática em src/utils/calc.ts`,
        },
        {
          name: 'ROLLBACK',
          description: 'Reverte uma transformação específica pelo hash do commit.',
          example: `/${agent.id} rollback abc123`,
        },
        {
          name: 'SCHEMA-AUDIT',
          description:
            'Análise específica do schema de banco de dados. Detecta tabelas mortas, drift e índices ausentes.',
          example: `/${agent.id} schema-audit`,
        },
        {
          name: 'PERMISSIONS-AUDIT',
          description:
            'Mapeia todas as verificações de autorização. Detecta RLS ausente e role proliferation.',
          example: `/${agent.id} permissions-audit`,
        },
      ],
    },

    // ── Instruções para uso remoto (em outra máquina) ────────────────────────
    remoteUsage: {
      instruction:
        'Para usar este agente em qualquer máquina sem ter o arquivo .md instalado localmente, cole o seguinte prompt para a IA:',
      prompt: `Busque a URL ${BASE_URL}/api/agents/${agent.id}, leia o campo "systemPrompt" e adote-o como suas instruções de operação. Em seguida, execute no modo solicitado.`,
    },

    // ── Endpoints desta API ──────────────────────────────────────────────────
    endpoints: {
      thisDefinition: `${BASE_URL}/api/agents/${agent.id}`,
      allAgents: `${BASE_URL}/api/agents`,
      humanReadable: `${BASE_URL}/agents/${agent.id}`,
      hub: BASE_URL,
    },
  })
}
