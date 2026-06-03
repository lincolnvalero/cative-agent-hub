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

      <FilterTabs
        categories={categories}
        activeCategory={activeCategory}
        onCategoryChange={setActiveCategory}
      />

      {/* Grid */}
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
      </div>

      {/* Detail Panel */}
      <AgentDetailPanel
        agent={selectedAgent}
        onClose={() => setSelectedAgent(null)}
      />
    </div>
  )
}
