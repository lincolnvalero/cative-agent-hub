export type ModelTier = 'opus' | 'sonnet' | 'haiku'
export type Category = 'Engineering' | 'Security' | 'Analytics' | 'Research' | 'Marketing' | 'SEO'

export const CATEGORY_LABELS: Record<Category, string> = {
  Engineering: 'Engenharia',
  Security: 'Segurança',
  Analytics: 'Análise',
  Research: 'Pesquisa',
  Marketing: 'Marketing',
  SEO: 'SEO',
}

export interface Agent {
  id: string
  name: string
  displayName: string
  description: string
  category: Category
  model: ModelTier
  tags: string[]
  isCustom?: boolean
}

// ─── Apenas agentes criados por você ─────────────────────────────────────────
// Os agentes padrão do Claude Code (architect-review, debugger, etc.) são
// gerenciados pelo próprio Claude e não precisam aparecer aqui.
// Adicione aqui apenas os agentes que você construiu.
// ─────────────────────────────────────────────────────────────────────────────

export const agents: Agent[] = [
  {
    id: 'governance-matrix',
    name: 'governance-matrix',
    displayName: 'Matriz de Governança',
    description:
      'Agente de governança de código que aplica uma matriz de 8 blocos cobrindo arquitetura, tipagem, resiliência, performance, segurança, design system, schema de banco e testes. Opera com o protocolo SAFE-COMMIT: cada transformação é atômica, reversível e validada antes de ser confirmada. Baseado em 18 engenheiros de referência: Martin Fowler, Uncle Bob, Kent Beck, Eric Evans e outros.',
    category: 'Engineering',
    model: 'opus',
    tags: ['SAFE-COMMIT', 'LGPD', 'ISO 27001', '8 Blocos', 'Rollback'],
    isCustom: true,
  },
  // ── Adicione aqui os agentes da outra máquina quando trouxer ──────────────
]

export const categories: Category[] = [
  ...new Set(agents.map((a) => a.category)),
] as Category[]

export const getCategoryColor = (category: Category): string => {
  const colors: Record<Category, string> = {
    Engineering: '#3B82F6',
    Security: '#F87171',
    Analytics: '#A78BFA',
    Research: '#38BDF8',
    Marketing: '#FB923C',
    SEO: '#34D399',
  }
  return colors[category]
}

export const getModelColor = (
  model: ModelTier
): { bg: string; text: string; label: string } => {
  const colors: Record<ModelTier, { bg: string; text: string; label: string }> =
    {
      opus: { bg: '#F5A623', text: '#1C1000', label: 'Opus' },
      sonnet: { bg: '#60A5FA', text: '#0A1528', label: 'Sonnet' },
      haiku: { bg: '#6EE7B7', text: '#001A12', label: 'Haiku' },
    }
  return colors[model]
}
