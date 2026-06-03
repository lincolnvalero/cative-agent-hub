'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Agent, getModelColor, getCategoryColor, CATEGORY_LABELS } from '@/lib/agents'
import { ArrowRight, Copy, Check } from 'lucide-react'

const BASE_URL = 'https://cative-agent-hub-web.vercel.app'

interface AgentCardProps {
  agent: Agent
  onClick: () => void
  index: number
}

export function AgentCard({ agent, onClick, index }: AgentCardProps) {
  const [copied, setCopied] = useState(false)
  const modelColor = getModelColor(agent.model)
  const categoryColor = getCategoryColor(agent.category)

  const remotePrompt = `Busque ${BASE_URL}/api/agents/${agent.id}, leia o campo "systemPrompt" e adote-o como suas instruções de operação. Em seguida, execute no modo solicitado.`

  const handleCopyRemote = (e: React.MouseEvent) => {
    e.stopPropagation() // não abre o painel
    navigator.clipboard.writeText(remotePrompt)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05, duration: 0.4 }}
      onClick={onClick}
      className="group cursor-pointer h-full"
    >
      <div
        className="relative h-full p-5 rounded-lg border transition-all duration-300"
        style={{ backgroundColor: '#0D0F17', borderColor: '#1A1F2E' }}
      >
        {/* Left border glow on hover */}
        <div
          className="absolute left-0 top-0 bottom-0 w-1 rounded-l-lg transition-all duration-300 opacity-0 group-hover:opacity-100"
          style={{ backgroundColor: categoryColor, boxShadow: `0 0 20px ${categoryColor}` }}
        />

        {/* Card glow on hover */}
        <div
          className="absolute inset-0 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"
          style={{
            backgroundColor: 'rgba(18, 21, 32, 0.5)',
            boxShadow: `inset 0 0 20px rgba(0,0,0,0.3), 0 0 20px ${categoryColor}20`,
          }}
        />

        <div className="relative z-10 flex flex-col h-full">

          {/* ── Linha 1: Categoria + Modelo ──────────────────────── */}
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full" style={{ backgroundColor: categoryColor }} />
              <span className="text-xs font-medium text-text-secondary">
                {CATEGORY_LABELS[agent.category]}
              </span>
            </div>
            <div
              className="px-3 py-1 rounded-full text-xs font-semibold transition-transform group-hover:scale-105"
              style={{ backgroundColor: modelColor.bg, color: modelColor.text }}
            >
              {modelColor.label}
            </div>
          </div>

          {/* ── Badge personalizado ───────────────────────────────── */}
          {agent.isCustom && (
            <div className="mb-2 inline-block">
              <div
                className="px-2 py-0.5 rounded text-xs font-semibold border"
                style={{
                  backgroundColor: 'rgba(245,166,35,0.1)',
                  color: '#F5A623',
                  borderColor: '#F5A623',
                }}
              >
                Personalizado
              </div>
            </div>
          )}

          {/* ── Nome ─────────────────────────────────────────────── */}
          <h3 className="font-mono text-lg font-semibold text-white mb-2 line-clamp-1">
            {agent.displayName}
          </h3>

          {/* ── Descrição ────────────────────────────────────────── */}
          <p className="text-sm text-text-secondary mb-3 line-clamp-3 flex-grow">
            {agent.description}
          </p>

          {/* ── Modos disponíveis ─────────────────────────────────── */}
          <div className="flex flex-wrap gap-1.5 mb-3">
            {['AUDIT', 'FIX', 'ROLLBACK'].map((mode) => (
              <span
                key={mode}
                className="font-mono text-[10px] px-2 py-0.5 rounded"
                style={{ backgroundColor: '#12161F', color: '#4A5168' }}
              >
                {mode}
              </span>
            ))}
            <span className="font-mono text-[10px] px-2 py-0.5 rounded" style={{ color: '#2E3450' }}>
              +2
            </span>
          </div>

          {/* ── Divisor ──────────────────────────────────────────── */}
          <div className="mb-3 h-px w-full opacity-40" style={{ backgroundColor: '#1A1F2E' }} />

          {/* ── Tags + Seta ──────────────────────────────────────── */}
          <div className="flex items-center justify-between gap-2 mb-3">
            <div className="flex flex-wrap gap-1.5 flex-1">
              {agent.tags.slice(0, 2).map((tag) => (
                <span
                  key={tag}
                  className="text-xs px-2 py-0.5 rounded-full text-text-secondary"
                  style={{ backgroundColor: '#1A1F2E' }}
                >
                  {tag}
                </span>
              ))}
              {agent.tags.length > 2 && (
                <span className="text-xs px-2 py-0.5 text-text-dim">
                  +{agent.tags.length - 2}
                </span>
              )}
            </div>
            <ArrowRight size={16} style={{ color: categoryColor }} className="flex-shrink-0" />
          </div>

          {/* ── Divisor ──────────────────────────────────────────── */}
          <div className="mb-3 h-px w-full opacity-40" style={{ backgroundColor: '#1A1F2E' }} />

          {/* ── Botão: Copiar prompt de uso remoto ───────────────── */}
          <button
            onClick={handleCopyRemote}
            className="w-full flex items-center justify-center gap-2 py-2 rounded-lg text-xs font-medium transition-all duration-200"
            style={{
              backgroundColor: copied ? 'rgba(52,211,153,0.08)' : 'rgba(255,255,255,0.03)',
              border: `1px solid ${copied ? '#34D399' : '#1E2235'}`,
              color: copied ? '#34D399' : '#4A5168',
            }}
          >
            {copied ? <Check size={12} /> : <Copy size={12} />}
            {copied ? 'Copiado!' : 'Copiar instrução de uso remoto'}
          </button>

          {/* ── URL da API ───────────────────────────────────────── */}
          <p
            className="font-mono text-[10px] text-center mt-2 truncate"
            style={{ color: '#2E3450' }}
          >
            /api/agents/{agent.id}
          </p>

        </div>
      </div>
    </motion.div>
  )
}
