'use client'

import { useState, useMemo } from 'react'
import { Agent, agents, categories, Category } from '@/lib/agents'
import { Header } from '@/components/Header'
import { FilterTabs } from '@/components/FilterTabs'
import { AgentCard } from '@/components/AgentCard'
import { AgentDetailPanel } from '@/components/AgentDetailPanel'

export default function Home() {
  const [searchQuery, setSearchQuery] = useState('')
  const [activeCategory, setActiveCategory] = useState<Category | null>(null)
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null)

  const filteredAgents = useMemo(() => {
    return agents.filter((agent) => {
      const matchesCategory = !activeCategory || agent.category === activeCategory
      const matchesSearch =
        searchQuery === '' ||
        agent.displayName.toLowerCase().includes(searchQuery.toLowerCase()) ||
        agent.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
        agent.tags.some((tag) =>
          tag.toLowerCase().includes(searchQuery.toLowerCase())
        )
      return matchesCategory && matchesSearch
    })
  }, [searchQuery, activeCategory])

  const opusCount = agents.filter((a) => a.model === 'opus').length
  const sonnetCount = agents.filter((a) => a.model === 'sonnet').length
  const haikuCount = agents.filter((a) => a.model === 'haiku').length

  return (
    <div className="min-h-screen bg-bg-primary">
      <Header
        onSearch={setSearchQuery}
        agentCount={agents.length}
        opusCount={opusCount}
        sonnetCount={sonnetCount}
        haikuCount={haikuCount}
      />

      {categories.length > 1 && (
        <FilterTabs
          categories={categories}
          activeCategory={activeCategory}
          onCategoryChange={setActiveCategory}
        />
      )}

      <div className="px-6 py-8">
        {filteredAgents.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {filteredAgents.map((agent, index) => (
              <AgentCard
                key={agent.id}
                agent={agent}
                onClick={() => setSelectedAgent(agent)}
                index={index}
              />
            ))}

            {/* Placeholder para agentes da outra máquina */}
            <div
              className="rounded-lg border border-dashed p-6 flex flex-col items-center justify-center gap-3 opacity-40 cursor-default"
              style={{ borderColor: '#2E3450', minHeight: 200 }}
            >
              <div className="text-2xl" style={{ color: '#2E3450' }}>+</div>
              <p className="text-xs text-center" style={{ color: '#4A5168' }}>
                Agentes da outra máquina serão adicionados aqui
              </p>
            </div>
          </div>
        ) : (
          <div className="flex items-center justify-center min-h-96">
            <div className="text-center">
              <p className="text-text-secondary mb-2">Nenhum agente encontrado</p>
              <p className="text-text-dim text-sm">
                Tente ajustar sua busca ou os filtros
              </p>
            </div>
          </div>
        )}

        {/* Informação sobre a API */}
        <div
          className="mt-12 rounded-xl p-6 border max-w-2xl"
          style={{ backgroundColor: '#0D0F17', borderColor: '#1A1F2E' }}
        >
          <p className="font-mono text-xs font-semibold mb-2" style={{ color: '#636D85' }}>
            USAR EM QUALQUER MÁQUINA
          </p>
          <p className="text-sm mb-3" style={{ color: '#8B93A7' }}>
            Clique em um agente → copie o prompt de invocação remota → cole para qualquer Claude.
            A IA buscará a definição completa e executará exatamente conforme projetado.
          </p>
          <code className="text-xs font-mono" style={{ color: '#636D85' }}>
            GET https://cative-agent-hub-web.vercel.app/api/agents/{'{id}'}
          </code>
        </div>
      </div>

      <AgentDetailPanel
        agent={selectedAgent}
        onClose={() => setSelectedAgent(null)}
      />
    </div>
  )
}
