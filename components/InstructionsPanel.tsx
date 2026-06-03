'use client'

import { useState } from 'react'
import { Copy, Check, Github, Globe, Code2, ChevronDown, ChevronUp } from 'lucide-react'

const BASE_URL  = 'https://cative-agent-hub-web.vercel.app'
const GITHUB    = 'https://github.com/lincolnvalero/cative-agent-hub'
const API_LIST  = `${BASE_URL}/api/agents`

function CopyLine({ text }: { text: string }) {
  const [copied, setCopied] = useState(false)
  return (
    <button
      onClick={() => { navigator.clipboard.writeText(text); setCopied(true); setTimeout(() => setCopied(false), 2000) }}
      className="flex items-center gap-2 w-full text-left group"
    >
      <code className="font-mono text-xs flex-1 truncate" style={{ color: '#60A5FA' }}>{text}</code>
      {copied
        ? <Check size={12} style={{ color: '#34D399', flexShrink: 0 }} />
        : <Copy size={12} style={{ color: '#2E3450', flexShrink: 0 }} className="group-hover:text-text-secondary transition-colors" />
      }
    </button>
  )
}

export function InstructionsPanel() {
  const [open, setOpen] = useState(false)

  return (
    <div
      className="mt-10 rounded-xl border overflow-hidden"
      style={{ backgroundColor: '#0D0F17', borderColor: '#1A1F2E' }}
    >
      {/* Cabeçalho clicável */}
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-6 py-5 transition-colors"
        style={{ backgroundColor: open ? '#111420' : 'transparent' }}
      >
        <div className="flex items-center gap-3">
          <span style={{ color: '#F5A623' }}>◈</span>
          <span className="font-mono text-sm font-bold text-white">
            Instruções do Sistema
          </span>
          <span
            className="text-xs px-2 py-0.5 rounded font-mono"
            style={{ backgroundColor: '#1A1F2E', color: '#636D85' }}
          >
            como usar · como adicionar agentes
          </span>
        </div>
        {open
          ? <ChevronUp size={16} style={{ color: '#636D85' }} />
          : <ChevronDown size={16} style={{ color: '#636D85' }} />
        }
      </button>

      {open && (
        <div className="px-6 pb-8 space-y-8 border-t" style={{ borderColor: '#1A1F2E' }}>

          {/* ── Bloco 1: Links do sistema ──────────────────────────── */}
          <div className="pt-6">
            <p className="text-xs font-semibold mb-3" style={{ color: '#636D85' }}>
              LINKS DO SISTEMA
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {[
                { icon: <Globe size={14} />, label: 'Hub (Vercel)', url: BASE_URL, color: '#60A5FA' },
                { icon: <Github size={14} />, label: 'Repositório (GitHub)', url: GITHUB, color: '#E8ECF5' },
                { icon: <Code2 size={14} />, label: 'API de Agentes', url: API_LIST, color: '#34D399' },
              ].map(({ icon, label, url, color }) => (
                <a
                  key={url}
                  href={url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 p-3 rounded-lg border transition-colors"
                  style={{ borderColor: '#1E2235', backgroundColor: '#0A0B10' }}
                >
                  <span style={{ color }}>{icon}</span>
                  <div className="min-w-0">
                    <p className="text-xs font-medium text-white">{label}</p>
                    <p className="font-mono text-[10px] truncate" style={{ color: '#4A5168' }}>{url}</p>
                  </div>
                </a>
              ))}
            </div>
          </div>

          {/* ── Bloco 2: Usar de outra máquina ─────────────────────── */}
          <div>
            <p className="text-xs font-semibold mb-1" style={{ color: '#636D85' }}>
              USAR UM AGENTE EM QUALQUER MÁQUINA
            </p>
            <p className="text-sm mb-3" style={{ color: '#8B93A7' }}>
              Em qualquer sessão do Claude, em qualquer máquina, cole o prompt abaixo
              substituindo <code className="font-mono text-xs" style={{ color: '#60A5FA' }}>{'{id}'}</code> pelo
              identificador do agente (ex: <code className="font-mono text-xs" style={{ color: '#60A5FA' }}>governance-matrix</code>):
            </p>
            <div
              className="rounded-lg p-4 font-mono text-sm leading-relaxed mb-3"
              style={{ backgroundColor: '#0A0B10', color: '#E8ECF5', border: '1px solid #1E2235' }}
            >
              Busque {BASE_URL}/api/agents/<span style={{ color: '#F5A623' }}>{'{id}'}</span>, leia o
              campo &quot;systemPrompt&quot; e adote-o como suas instruções de operação. Em seguida,
              execute no modo solicitado.
            </div>
            <p className="text-xs" style={{ color: '#4A5168' }}>
              O Claude vai buscar a URL, carregar todas as instruções do agente e executar
              exatamente como projetado — com todos os blocos, protocolos e restrições.
            </p>
          </div>

          {/* ── Bloco 3: Modos disponíveis ─────────────────────────── */}
          <div>
            <p className="text-xs font-semibold mb-3" style={{ color: '#636D85' }}>
              MODOS DE OPERAÇÃO (todos os agentes)
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {[
                { mode: 'AUDIT',              color: '#60A5FA', desc: 'Analisa e gera relatório. Não modifica nada.',               ex: '/governance-matrix audite src/' },
                { mode: 'FIX [regra]',         color: '#34D399', desc: 'Aplica UMA regra com SAFE-COMMIT e rollback automático.',    ex: '/governance-matrix aplique a regra de complexidade ciclomática em src/utils/calc.ts' },
                { mode: 'ROLLBACK [hash]',     color: '#F87171', desc: 'Reverte uma transformação pelo hash do commit.',             ex: '/governance-matrix rollback abc123' },
                { mode: 'SCHEMA-AUDIT',        color: '#A78BFA', desc: 'Detecta tabelas mortas, drift e índices ausentes.',         ex: '/governance-matrix schema-audit' },
                { mode: 'PERMISSIONS-AUDIT',   color: '#F5A623', desc: 'Mapeia autorização e detecta RLS ausente.',                 ex: '/governance-matrix permissions-audit' },
              ].map(({ mode, color, desc, ex }) => (
                <div
                  key={mode}
                  className="rounded-lg p-3 border"
                  style={{ backgroundColor: '#0A0B10', borderColor: '#1E2235' }}
                >
                  <div
                    className="inline-block font-mono text-xs px-2 py-0.5 rounded mb-1.5"
                    style={{ backgroundColor: `${color}15`, color }}
                  >
                    {mode}
                  </div>
                  <p className="text-xs mb-2" style={{ color: '#8B93A7' }}>{desc}</p>
                  <CopyLine text={ex} />
                </div>
              ))}
            </div>
          </div>

          {/* ── Bloco 4: Adicionar agentes da outra máquina ───────── */}
          <div>
            <p className="text-xs font-semibold mb-1" style={{ color: '#636D85' }}>
              COMO ADICIONAR AGENTES DA OUTRA MÁQUINA
            </p>
            <p className="text-sm mb-4" style={{ color: '#8B93A7' }}>
              Siga os passos abaixo. Após o <code className="font-mono text-xs" style={{ color: '#60A5FA' }}>git push</code>,
              o Vercel faz o deploy automaticamente em ~30 segundos.
            </p>
            <div className="space-y-3">
              {[
                {
                  step: '01',
                  title: 'Clone o repositório (se não tiver localmente)',
                  commands: [`git clone ${GITHUB}`, 'cd cative-agent-hub'],
                },
                {
                  step: '02',
                  title: 'Copie o arquivo .md do agente para a pasta correta',
                  commands: ['content/agents/nome-do-agente.md'],
                  note: 'O arquivo deve conter frontmatter YAML (---) com name, description e model, seguido do system prompt completo.',
                },
                {
                  step: '03',
                  title: 'Registre o agente em lib/agents.ts',
                  code: `{
  id: 'nome-do-agente',
  name: 'nome-do-agente',
  displayName: 'Nome Legível',
  description: 'Descrição do agente...',
  category: 'Engineering',   // Engineering | Security | Analytics | Research | Marketing | SEO
  model: 'opus',              // opus | sonnet | haiku
  tags: ['Tag1', 'Tag2'],
  isCustom: true,
}`,
                },
                {
                  step: '04',
                  title: 'Faça commit e push — deploy automático',
                  commands: [
                    'git add .',
                    'git commit -m "feat: adicionar agente nome-do-agente"',
                    'git push origin main',
                  ],
                  note: `O Vercel detecta o push e publica automaticamente em ${BASE_URL}`,
                },
              ].map(({ step, title, commands, code, note }) => (
                <div
                  key={step}
                  className="rounded-lg p-4 border"
                  style={{ backgroundColor: '#0A0B10', borderColor: '#1E2235' }}
                >
                  <div className="flex items-start gap-3">
                    <span
                      className="font-mono text-xs font-bold mt-0.5 flex-shrink-0"
                      style={{ color: '#3B82F6' }}
                    >
                      {step}
                    </span>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-white mb-2">{title}</p>
                      {commands && (
                        <div
                          className="rounded p-3 space-y-1.5 mb-2"
                          style={{ backgroundColor: '#06070A' }}
                        >
                          {commands.map((cmd) => (
                            <CopyLine key={cmd} text={cmd} />
                          ))}
                        </div>
                      )}
                      {code && (
                        <pre
                          className="rounded p-3 text-xs overflow-x-auto mb-2"
                          style={{
                            backgroundColor: '#06070A',
                            color: '#60A5FA',
                            fontFamily: 'IBM Plex Mono, monospace',
                          }}
                        >
                          {code}
                        </pre>
                      )}
                      {note && (
                        <p className="text-xs" style={{ color: '#4A5168' }}>{note}</p>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* ── Bloco 5: Estrutura de arquivos ─────────────────────── */}
          <div>
            <p className="text-xs font-semibold mb-3" style={{ color: '#636D85' }}>
              ESTRUTURA DO REPOSITÓRIO
            </p>
            <pre
              className="rounded-lg p-4 text-xs overflow-x-auto"
              style={{
                backgroundColor: '#06070A',
                color: '#636D85',
                fontFamily: 'IBM Plex Mono, monospace',
                border: '1px solid #1E2235',
              }}
            >
{`cative-agent-hub/
├── content/
│   └── agents/
│       ├── governance-matrix.md   ← system prompt do agente
│       └── seu-agente.md          ← adicione aqui
├── lib/
│   └── agents.ts                  ← registre o agente aqui
├── app/
│   ├── api/agents/[slug]/         ← endpoint da API (automático)
│   └── agents/[slug]/             ← página de detalhe (automática)
└── components/
    └── AgentCard.tsx`}
            </pre>
          </div>

        </div>
      )}
    </div>
  )
}
