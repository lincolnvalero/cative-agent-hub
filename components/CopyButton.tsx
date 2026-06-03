'use client'

import { useState } from 'react'
import { Copy, Check } from 'lucide-react'

interface CopyButtonProps {
  text: string
  label?: string
  compact?: boolean
}

export function CopyButton({ text, label = 'Copiar', compact = false }: CopyButtonProps) {
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (compact) {
    return (
      <button
        onClick={handleCopy}
        className="flex items-center gap-1.5 text-xs px-2 py-1 rounded transition-all"
        style={{
          backgroundColor: copied ? 'rgba(52,211,153,0.1)' : '#1A1F2E',
          color: copied ? '#34D399' : '#636D85',
        }}
      >
        {copied ? <Check size={12} /> : <Copy size={12} />}
        {copied ? 'Copiado' : 'Copiar'}
      </button>
    )
  }

  return (
    <button
      onClick={handleCopy}
      className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all"
      style={{
        backgroundColor: copied ? 'rgba(52,211,153,0.1)' : '#1A1F2E',
        color: copied ? '#34D399' : '#E8ECF5',
        border: `1px solid ${copied ? '#34D399' : '#2E3450'}`,
      }}
    >
      {copied ? <Check size={15} /> : <Copy size={15} />}
      {copied ? 'Copiado!' : label}
    </button>
  )
}
