import { readFileSync, existsSync } from 'fs'
import { join } from 'path'
import { notFound } from 'next/navigation'
import Link from 'next/link'
import { agents, getModelColor, getCategoryColor, CATEGORY_LABELS } from '@/lib/agents'
import { CopyButton } from '@/components/CopyButton'

const BASE_URL = 'https://cative-agent-hub-web.vercel.app'

interface PageProps {
  params: { slug: string }
}

export function generateStaticParams() {
  return agents.map((a) => ({ slug: a.id }))
}

export default function AgentPage({ params }: PageProps) {
  const agent = agents.find((a) => a.id === params.slug)
  if (!agent) notFound()

  const filePath = join(process.cwd(), 'content', 'agents', `${agent.id}.md`)
  let systemPrompt = ''
  if (existsSync(filePath)) {
    const raw = readFileSync(filePath, 'utf-8')
    systemPrompt = raw.replace(/^---[\s\S]*?---\n+/, '').trim()
  }

  const modelColor = getModelColor(agent.model)
  const categoryColor = getCategoryColor(agent.category)
  const apiUrl = `${BASE_URL}/api/agents/${agent.id}`
  const remotePrompt = `Busque ${apiUrl}, leia o campo "systemPrompt" e adote-o como suas instruções de operação. Em seguida, execute no modo solicitado.`

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#08090D', color: '#E8ECF5' }}>

      {/* Header */}
      <div className="border-b" style={{ borderColor: '#1A1F2E' }}>
        <div className="max-w-4xl mx-auto px-6 py-5 flex items-center justify-between">
          <Link
            href="/"
            className="flex items-center gap-2 text-sm transition-colors"
            style={{ color: '#636D85' }}
          >
            <span>←</span>
            <span>Agent Hub</span>
          </Link>
          <div className="flex items-center gap-3">
            <span className="text-xl" style={{ color: '#F5A623' }}>◈</span>
            <span className="font-mono text-sm font-bold text-white">Cative</span>
          </div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-6 py-10 space-y-10">

        {/* Identidade do Agente */}
        <div>
          <div className="flex items-center gap-3 mb-4">
            <div className="w-2 h-2 rounded-full" style={{ backgroundColor: categoryColor }} />
            <span className="text-xs" style={{ color: '#636D85' }}>
              {CATEGORY_LABELS[agent.category]}
            </span>
            <div
              className="px-3 py-1 rounded-full text-xs font-semibold"
              style={{ backgroundColor: modelColor.bg, color: modelColor.text }}
            >
              {modelColor.label}
            </div>
            {agent.isCustom && (
              <div
                className="px-2 py-1 rounded text-xs font-semibold border"
                style={{ backgroundColor: 'rgba(245,166,35,0.1)', color: '#F5A623', borderColor: '#F5A623' }}
              >
                Personalizado
              </div>
            )}
          </div>

          <h1 className="font-mono text-4xl font-bold text-white mb-4">
            {agent.displayName}
          </h1>
          <p className="text-lg leading-relaxed" style={{ color: '#8B93A7' }}>
            {agent.description}
          </p>

          <div className="flex flex-wrap gap-2 mt-5">
            {agent.tags.map((tag) => (
              <span
                key={tag}
                className="text-xs px-3 py-1.5 rounded-full"
                style={{ backgroundColor: '#1A1F2E', color: '#636D85' }}
              >
                {tag}
              </span>
            ))}
          </div>
        </div>

        {/* Caixa de Uso Remoto — destaque máximo */}
        <div
          className="rounded-xl p-6 border"
          style={{ backgroundColor: '#0D1017', borderColor: '#3B82F6', borderLeftWidth: 4 }}
        >
          <p className="text-xs font-semibold mb-1" style={{ color: '#60A5FA' }}>
            USAR EM QUALQUER MÁQUINA
          </p>
          <p className="text-sm mb-4" style={{ color: '#8B93A7' }}>
            Cole este prompt para qualquer Claude e ele executará o agente com todas as suas regras:
          </p>
          <div
            className="rounded-lg p-4 font-mono text-sm mb-3 leading-relaxed"
            style={{ backgroundColor: '#08090D', color: '#E8ECF5' }}
          >
            {remotePrompt}
          </div>
          <CopyButton text={remotePrompt} label="Copiar prompt de invocação remota" />
        </div>

        {/* API Endpoints */}
        <div>
          <h2 className="font-mono text-lg font-bold text-white mb-4">
            Endpoints da API
          </h2>
          <div className="space-y-3">
            {[
              {
                label: 'Definição completa (com systemPrompt)',
                url: apiUrl,
                desc: 'JSON com toda a definição do agente, incluindo o system prompt completo.',
              },
              {
                label: 'Todos os agentes',
                url: `${BASE_URL}/api/agents`,
                desc: 'Lista de todos os agentes disponíveis no hub.',
              },
            ].map(({ label, url, desc }) => (
              <div
                key={url}
                className="rounded-lg p-4 border"
                style={{ backgroundColor: '#0D1017', borderColor: '#1A1F2E' }}
              >
                <div className="flex items-start justify-between gap-4 mb-1">
                  <span className="text-sm font-semibold text-white">{label}</span>
                  <CopyButton text={url} label="Copiar URL" compact />
                </div>
                <p className="font-mono text-xs mb-2" style={{ color: '#60A5FA' }}>{url}</p>
                <p className="text-xs" style={{ color: '#636D85' }}>{desc}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Modos de operação */}
        <div>
          <h2 className="font-mono text-lg font-bold text-white mb-4">
            Modos de Operação
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {[
              { mode: 'AUDIT', color: '#60A5FA', desc: 'Analisa e gera relatório. Não modifica nada.', ex: `/${agent.id} audite src/` },
              { mode: 'FIX', color: '#34D399', desc: 'Aplica UMA regra com SAFE-COMMIT e rollback automático.', ex: `/${agent.id} aplique a regra de complexidade ciclomática em src/utils/calc.ts` },
              { mode: 'ROLLBACK', color: '#F87171', desc: 'Reverte uma transformação pelo hash do commit.', ex: `/${agent.id} rollback abc123` },
              { mode: 'SCHEMA-AUDIT', color: '#A78BFA', desc: 'Detecta tabelas mortas, drift e índices ausentes.', ex: `/${agent.id} schema-audit` },
              { mode: 'PERMISSIONS-AUDIT', color: '#F5A623', desc: 'Mapeia autorização e detecta RLS ausente.', ex: `/${agent.id} permissions-audit` },
            ].map(({ mode, color, desc, ex }) => (
              <div
                key={mode}
                className="rounded-lg p-4 border"
                style={{ backgroundColor: '#0D1017', borderColor: '#1A1F2E' }}
              >
                <div
                  className="inline-block px-2 py-0.5 rounded text-xs font-semibold font-mono mb-2"
                  style={{ backgroundColor: `${color}20`, color }}
                >
                  {mode}
                </div>
                <p className="text-sm mb-3" style={{ color: '#8B93A7' }}>{desc}</p>
                <div
                  className="rounded p-2 font-mono text-xs"
                  style={{ backgroundColor: '#08090D', color: '#636D85' }}
                >
                  {ex}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* System Prompt completo */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-mono text-lg font-bold text-white">
              Definição Completa do Agente
            </h2>
            <CopyButton text={systemPrompt} label="Copiar system prompt" />
          </div>
          <p className="text-sm mb-4" style={{ color: '#636D85' }}>
            Este é o conteúdo exato usado como system prompt quando o agente é invocado.
            Qualquer IA que receber este texto se comportará exatamente como o agente.
          </p>
          <div
            className="rounded-xl p-6 overflow-auto text-sm leading-relaxed font-mono border"
            style={{
              backgroundColor: '#0A0B10',
              borderColor: '#1A1F2E',
              color: '#8B93A7',
              whiteSpace: 'pre-wrap',
              maxHeight: '600px',
            }}
          >
            {systemPrompt}
          </div>
        </div>

      </div>
    </div>
  )
}
