'use client'

import { motion, AnimatePresence } from 'framer-motion'
import { Agent, getModelColor, CATEGORY_LABELS } from '@/lib/agents'
import { X, Copy, Check, ExternalLink } from 'lucide-react'
import { useState } from 'react'
import Link from 'next/link'

const BASE_URL = 'https://cative-agent-hub-web.vercel.app'

interface AgentDetailPanelProps {
  agent: Agent | null
  onClose: () => void
}

export function AgentDetailPanel({ agent, onClose }: AgentDetailPanelProps) {
  const [copied, setCopied] = useState(false)

  const remotePrompt = agent
    ? `Busque ${BASE_URL}/api/agents/${agent.id}, leia o campo "systemPrompt" e adote-o como suas instruções de operação. Em seguida, execute no modo solicitado.`
    : ''

  const handleCopy = () => {
    if (agent) {
      navigator.clipboard.writeText(remotePrompt)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  if (!agent) return null

  const modelColor = getModelColor(agent.model)

  return (
    <AnimatePresence>
      {agent && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black bg-opacity-40 z-40"
          />

          {/* Panel */}
          <motion.div
            initial={{ x: 420 }}
            animate={{ x: 0 }}
            exit={{ x: 420 }}
            transition={{ duration: 0.3, ease: 'easeInOut' }}
            className="fixed right-0 top-0 h-screen w-full max-w-[420px] overflow-y-auto z-50"
            style={{
              backgroundColor: '#0D0F17',
              borderLeft: '1px solid #1A1F2E',
            }}
          >
            {/* Header */}
            <div className="sticky top-0 flex items-center justify-between p-6 border-b"
              style={{ borderColor: '#1A1F2E' }}>
              <h2 className="font-mono text-xl font-bold text-white">
                {agent.displayName}
              </h2>
              <button
                onClick={onClose}
                className="p-2 hover:bg-bg-card-hover rounded-lg transition-colors"
              >
                <X size={20} className="text-text-secondary" />
              </button>
            </div>

            {/* Content */}
            <div className="p-6 space-y-6">
              {/* Category & Model */}
              <div className="space-y-3">
                <div>
                  <p className="text-xs text-text-dim mb-1">Categoria</p>
                  <p className="text-sm font-medium text-text-primary">
                    {CATEGORY_LABELS[agent.category]}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-text-dim mb-1">Modelo</p>
                  <div
                    className="inline-block px-4 py-2 rounded-lg font-semibold text-sm"
                    style={{
                      backgroundColor: modelColor.bg,
                      color: modelColor.text,
                    }}
                  >
                    {modelColor.label}
                  </div>
                </div>
              </div>

              {/* Full Description */}
              <div>
                <p className="text-xs text-text-dim mb-2">Descrição</p>
                <p className="text-sm leading-relaxed text-text-secondary">
                  {agent.description}
                </p>
              </div>

              {/* All Tags */}
              <div>
                <p className="text-xs text-text-dim mb-2">Tags</p>
                <div className="flex flex-wrap gap-2">
                  {agent.tags.map((tag) => (
                    <span
                      key={tag}
                      className="text-xs px-3 py-1.5 rounded-full text-text-secondary"
                      style={{
                        backgroundColor: '#1A1F2E',
                      }}
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>

              {/* Custom badge */}
              {agent.isCustom && (
                <div
                  className="p-3 rounded-lg border"
                  style={{
                    backgroundColor: 'rgba(245, 166, 35, 0.05)',
                    borderColor: '#F5A623',
                  }}
                >
                  <p className="text-xs font-semibold text-yellow-500">
                    Este é um agente personalizado com recursos especializados de governança de código.
                  </p>
                </div>
              )}

              {/* Copy Command */}
              <div>
                <p className="text-xs text-text-dim mb-2">Usar em Outra Máquina</p>
                <div
                  className="rounded-lg p-3 text-xs font-mono mb-3 leading-relaxed"
                  style={{ backgroundColor: '#0A0C12', color: '#8B93A7' }}
                >
                  {remotePrompt}
                </div>
                <button
                  onClick={handleCopy}
                  className="w-full p-3 rounded-lg text-sm transition-all duration-300 flex items-center justify-center gap-2"
                  style={{
                    backgroundColor: copied ? 'rgba(52,211,153,0.1)' : '#1A1F2E',
                    border: `1px solid ${copied ? '#34D399' : '#2E3450'}`,
                    color: copied ? '#34D399' : '#E8ECF5',
                  }}
                >
                  {copied ? <Check size={15} /> : <Copy size={15} />}
                  {copied ? 'Copiado!' : 'Copiar prompt de invocação remota'}
                </button>
              </div>

              {/* How to Use */}
              <div>
                <p className="text-xs text-text-dim mb-3 font-semibold">
                  Como usar
                </p>
                <div
                  className="p-4 rounded-lg space-y-2 text-sm"
                  style={{
                    backgroundColor: '#0A0C12',
                    borderLeft: '3px solid #60A5FA',
                  }}
                >
                  <p className="text-text-secondary">
                    Use este comando para invocar o agente no Claude Code:
                  </p>
                  <code className="font-mono text-xs text-blue-400 block">
                    /{agent.id}
                  </code>
                  <p className="text-text-dim text-xs mt-3">
                    Descreva sua tarefa ou forneça contexto para o agente analisar e auxiliar.
                  </p>
                </div>
              </div>

              {/* Link para página completa */}
              <Link
                href={`/agents/${agent.id}`}
                className="flex items-center justify-center gap-2 w-full p-3 rounded-lg text-sm transition-all"
                style={{ backgroundColor: '#0A0C12', color: '#636D85', border: '1px solid #1A1F2E' }}
              >
                <ExternalLink size={14} />
                Ver definição completa
              </Link>

              <div className="h-4" />
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  )
}
