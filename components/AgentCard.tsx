'use client'

import { motion } from 'framer-motion'
import { Agent, getModelColor, getCategoryColor, CATEGORY_LABELS } from '@/lib/agents'
import { ArrowRight } from 'lucide-react'

interface AgentCardProps {
  agent: Agent
  onClick: () => void
  index: number
}

export function AgentCard({ agent, onClick, index }: AgentCardProps) {
  const modelColor = getModelColor(agent.model)
  const categoryColor = getCategoryColor(agent.category)

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05, duration: 0.4 }}
      onClick={onClick}
      className="group cursor-pointer h-full"
    >
      <div
        className="relative h-full p-6 rounded-lg border transition-all duration-300"
        style={{
          backgroundColor: '#0D0F17',
          borderColor: '#1A1F2E',
        }}
      >
        {/* Left border glow on hover */}
        <div
          className="absolute left-0 top-0 bottom-0 w-1 rounded-l-lg transition-all duration-300 opacity-0 group-hover:opacity-100"
          style={{
            backgroundColor: categoryColor,
            boxShadow: `0 0 20px ${categoryColor}`,
          }}
        />

        {/* Card glow on hover */}
        <div className="absolute inset-0 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"
          style={{
            backgroundColor: 'rgba(18, 21, 32, 0.5)',
            boxShadow: `inset 0 0 20px rgba(0, 0, 0, 0.3), 0 0 20px ${categoryColor}20`,
          }}
        />

        {/* Content */}
        <div className="relative z-10 flex flex-col h-full">
          {/* Header row: Category + Badge */}
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div
                className="w-2 h-2 rounded-full"
                style={{ backgroundColor: categoryColor }}
              />
              <span className="text-xs font-medium text-text-secondary">
                {CATEGORY_LABELS[agent.category]}
              </span>
            </div>

            {/* Model badge */}
            <div
              className="px-3 py-1 rounded-full text-xs font-semibold transition-transform group-hover:scale-105"
              style={{
                backgroundColor: modelColor.bg,
                color: modelColor.text,
              }}
            >
              {modelColor.label}
            </div>
          </div>

          {/* Custom badge for governance-matrix */}
          {agent.isCustom && (
            <div className="mb-3 inline-block">
              <div
                className="px-2 py-1 rounded text-xs font-semibold"
                style={{
                  backgroundColor: 'rgba(245, 166, 35, 0.1)',
                  color: '#F5A623',
                  border: '1px solid #F5A623',
                }}
              >
                Personalizado
              </div>
            </div>
          )}

          {/* Agent name */}
          <h3 className="font-mono text-lg font-semibold text-white mb-2 line-clamp-2">
            {agent.displayName}
          </h3>

          {/* Description */}
          <p className="text-sm text-text-secondary mb-4 line-clamp-2 flex-grow">
            {agent.description}
          </p>

          {/* Divider */}
          <div
            className="mb-3 h-px w-full opacity-50"
            style={{ backgroundColor: '#1A1F2E' }}
          />

          {/* Tags + Arrow */}
          <div className="flex items-center justify-between gap-2">
            <div className="flex flex-wrap gap-2 flex-1">
              {agent.tags.slice(0, 2).map((tag) => (
                <span
                  key={tag}
                  className="text-xs px-2 py-1 rounded-full text-text-secondary"
                  style={{
                    backgroundColor: '#1A1F2E',
                  }}
                >
                  {tag}
                </span>
              ))}
              {agent.tags.length > 2 && (
                <span className="text-xs px-2 py-1 text-text-dim">
                  +{agent.tags.length - 2}
                </span>
              )}
            </div>
            <ArrowRight
              size={18}
              className="text-text-secondary group-hover:text-category-engineering transition-colors flex-shrink-0"
              style={{
                color: categoryColor,
              }}
            />
          </div>
        </div>
      </div>
    </motion.div>
  )
}
