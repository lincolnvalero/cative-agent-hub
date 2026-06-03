'use client'

import { Search, Settings } from 'lucide-react'
import { useState } from 'react'

interface HeaderProps {
  onSearch: (query: string) => void
  agentCount: number
  opusCount: number
  sonnetCount: number
  haikuCount: number
}

export function Header({
  onSearch,
  agentCount,
  opusCount,
  sonnetCount,
  haikuCount,
}: HeaderProps) {
  const [searchFocused, setSearchFocused] = useState(false)

  return (
    <div className="border-b border-border-primary">
      {/* Header Row */}
      <div className="px-6 py-6">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="text-2xl" style={{ color: '#F5A623' }}>
              ◈
            </div>
            <h1 className="font-mono text-3xl font-bold text-white">
              Agent Hub
            </h1>
          </div>
          <div className="flex items-center gap-4">
            {/* Search Bar */}
            <div className="relative hidden sm:block">
              <input
                type="text"
                placeholder="Buscar agentes..."
                onChange={(e) => onSearch(e.target.value)}
                onFocus={() => setSearchFocused(true)}
                onBlur={() => setSearchFocused(false)}
                className="w-64 px-4 py-2.5 rounded-lg text-sm bg-bg-secondary border border-border-primary text-text-primary placeholder-text-dim transition-colors duration-200"
                style={{
                  borderColor: searchFocused ? '#60A5FA' : '#1A1F2E',
                }}
              />
              <Search
                size={18}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-text-secondary pointer-events-none"
              />
            </div>
            <button className="p-2 hover:bg-bg-card-hover rounded-lg transition-colors">
              <Settings size={20} className="text-text-secondary" />
            </button>
          </div>
        </div>

        {/* Stats */}
        <div className="flex items-center gap-6 text-sm text-text-secondary">
          <span>{agentCount} agentes</span>
          <span style={{ color: '#F5A623' }}>{opusCount} Opus</span>
          <span style={{ color: '#60A5FA' }}>{sonnetCount} Sonnet</span>
          <span style={{ color: '#6EE7B7' }}>{haikuCount} Haiku</span>
        </div>
      </div>
    </div>
  )
}
