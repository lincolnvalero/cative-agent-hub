import { NextResponse } from 'next/server'
import { agents, CATEGORY_LABELS } from '@/lib/agents'

const BASE_URL = 'https://cative-agent-hub-web.vercel.app'

export async function GET() {
  return NextResponse.json({
    hub: BASE_URL,
    total: agents.length,
    description:
      'Biblioteca de agentes personalizados. Busque /api/agents/{id} para obter a definição completa — incluindo o systemPrompt — de um agente específico.',
    agents: agents.map((a) => ({
      id: a.id,
      displayName: a.displayName,
      description: a.description,
      model: a.model,
      category: a.category,
      categoryLabel: CATEGORY_LABELS[a.category],
      tags: a.tags,
      isCustom: a.isCustom ?? false,
      endpoints: {
        definition: `${BASE_URL}/api/agents/${a.id}`,
        page: `${BASE_URL}/agents/${a.id}`,
      },
    })),
  })
}
