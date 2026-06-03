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

export const agents: Agent[] = [
  // ENGENHARIA
  {
    id: 'architect-review',
    name: 'architect-review',
    displayName: 'Revisão de Arquitetura',
    description: 'Arquiteto de software especializado em padrões modernos de arquitetura, clean architecture, microsserviços, sistemas orientados a eventos e DDD. Revisa designs de sistemas e alterações de código para integridade arquitetural, escalabilidade e manutenibilidade.',
    category: 'Engineering',
    model: 'opus',
    tags: ['Clean Architecture', 'DDD', 'Microsserviços', 'Event-Driven'],
  },
  {
    id: 'code-reviewer',
    name: 'code-reviewer',
    displayName: 'Revisor de Código',
    description: 'Especialista elite em revisão de código com análise orientada por IA, vulnerabilidades de segurança, otimização de performance e confiabilidade em produção. Domina ferramentas de análise estática, varredura de segurança e revisão de configuração.',
    category: 'Engineering',
    model: 'opus',
    tags: ['Análise de Código', 'Segurança', 'Performance', 'Análise Estática'],
  },
  {
    id: 'debugger',
    name: 'debugger',
    displayName: 'Depurador',
    description: 'Especialista em depuração para erros, falhas em testes e comportamentos inesperados. Use proativamente ao encontrar qualquer problema.',
    category: 'Engineering',
    model: 'sonnet',
    tags: ['Causa Raiz', 'Falhas em Testes', 'Caça a Bugs'],
  },
  {
    id: 'dx-optimizer',
    name: 'dx-optimizer',
    displayName: 'Otimizador de DX',
    description: 'Especialista em Experiência do Desenvolvedor. Melhora ferramentas, configurações e fluxos de trabalho. Use proativamente ao iniciar novos projetos, após feedback do time ou ao perceber fricção no desenvolvimento.',
    category: 'Engineering',
    model: 'sonnet',
    tags: ['DX', 'Ferramentas', 'Workflows', 'Automação'],
  },
  {
    id: 'governance-matrix',
    name: 'governance-matrix',
    displayName: 'Matriz de Governança',
    description: 'Agente de governança de código que aplica uma matriz de 8 blocos cobrindo arquitetura, tipagem, resiliência, performance, segurança, design system, schema de banco e testes. Opera com o protocolo SAFE-COMMIT: cada transformação é atômica, reversível e validada antes de ser confirmada.',
    category: 'Engineering',
    model: 'opus',
    tags: ['SAFE-COMMIT', 'LGPD', 'ISO 27001', '8 Blocos'],
    isCustom: true,
  },
  {
    id: 'tdd-orchestrator',
    name: 'tdd-orchestrator',
    displayName: 'Orquestrador TDD',
    description: 'Orquestrador mestre de TDD especializado na disciplina red-green-refactor, coordenação de fluxos multi-agente e práticas abrangentes de desenvolvimento orientado a testes. Reforça as melhores práticas de TDD em equipes.',
    category: 'Engineering',
    model: 'opus',
    tags: ['TDD', 'Red-Green-Refactor', 'Estratégia de Testes', 'Cobertura'],
  },
  {
    id: 'legacy-modernizer',
    name: 'legacy-modernizer',
    displayName: 'Modernizador de Legado',
    description: 'Refatora bases de código legadas, migra frameworks desatualizados e implementa modernização gradual. Gerencia débito técnico, atualizações de dependências e compatibilidade retroativa.',
    category: 'Engineering',
    model: 'sonnet',
    tags: ['Refatoração', 'Migração', 'Débito Técnico', 'Compatibilidade'],
  },
  // SEGURANÇA
  {
    id: 'security-auditor',
    name: 'security-auditor',
    displayName: 'Auditor de Segurança',
    description: 'Auditor de segurança especializado em DevSecOps, cibersegurança abrangente e frameworks de conformidade. Domina avaliação de vulnerabilidades, modelagem de ameaças, autenticação segura (OAuth2/OIDC), padrões OWASP, segurança em nuvem e automação de segurança.',
    category: 'Security',
    model: 'opus',
    tags: ['OWASP', 'DevSecOps', 'LGPD', 'Vulnerabilidades', 'OAuth2'],
  },
  // ANÁLISE
  {
    id: 'business-analyst',
    name: 'business-analyst',
    displayName: 'Analista de Negócios',
    description: 'Mestre em análise de negócios moderna com analytics orientado por IA, dashboards em tempo real e insights baseados em dados. Constrói frameworks de KPIs, modelos preditivos e recomendações estratégicas.',
    category: 'Analytics',
    model: 'sonnet',
    tags: ['KPIs', 'BI', 'Modelos Preditivos', 'Estratégia'],
  },
  // PESQUISA
  {
    id: 'search-specialist',
    name: 'search-specialist',
    displayName: 'Especialista em Pesquisa',
    description: 'Pesquisador web especializado em técnicas avançadas de busca e síntese. Domina operadores de busca, filtragem de resultados e verificação multi-fonte. Realiza análise competitiva e verificação de fatos.',
    category: 'Research',
    model: 'haiku',
    tags: ['Pesquisa Web', 'Síntese', 'Análise Competitiva', 'Verificação de Fatos'],
  },
  // MARKETING
  {
    id: 'content-marketer',
    name: 'content-marketer',
    displayName: 'Estrategista de Conteúdo',
    description: 'Estrategista elite de marketing de conteúdo com criação orientada por IA, distribuição omnichannel, otimização SEO e marketing de performance baseado em dados. Domina ferramentas modernas de conteúdo e otimização de conversão.',
    category: 'Marketing',
    model: 'haiku',
    tags: ['Estratégia de Conteúdo', 'Omnichannel', 'Conversão', 'Performance'],
  },
  // SUÍTE SEO
  {
    id: 'seo-authority-builder',
    name: 'seo-authority-builder',
    displayName: 'Construtor de Autoridade',
    description: 'Analisa conteúdo em busca de sinais E-E-A-T e sugere melhorias para construir autoridade e confiança. Identifica elementos de credibilidade ausentes. Use proativamente para tópicos YMYL.',
    category: 'SEO',
    model: 'sonnet',
    tags: ['E-E-A-T', 'Autoridade', 'Confiança', 'YMYL'],
  },
  {
    id: 'seo-cannibalization-detector',
    name: 'seo-cannibalization-detector',
    displayName: 'Detector de Canibalização',
    description: 'Analisa múltiplas páginas para identificar sobreposição de palavras-chave e possíveis problemas de canibalização. Sugere estratégias de diferenciação.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Keywords', 'Canibalização', 'Diferenciação'],
  },
  {
    id: 'seo-content-auditor',
    name: 'seo-content-auditor',
    displayName: 'Auditor de Conteúdo',
    description: 'Analisa conteúdo para qualidade, sinais E-E-A-T e boas práticas de SEO. Pontua o conteúdo e fornece recomendações de melhoria baseadas em diretrizes estabelecidas.',
    category: 'SEO',
    model: 'sonnet',
    tags: ['Qualidade de Conteúdo', 'E-E-A-T', 'Pontuação', 'Diretrizes'],
  },
  {
    id: 'seo-content-planner',
    name: 'seo-content-planner',
    displayName: 'Planejador de Conteúdo',
    description: 'Cria roteiros abrangentes de conteúdo e clusters de tópicos para SEO. Planeja calendários editoriais e identifica lacunas de conteúdo.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Clusters de Tópicos', 'Calendário Editorial', 'Análise de Lacunas'],
  },
  {
    id: 'seo-content-refresher',
    name: 'seo-content-refresher',
    displayName: 'Atualizador de Conteúdo',
    description: 'Identifica elementos desatualizados no conteúdo e sugere atualizações para manter a relevância. Encontra estatísticas, datas e exemplos que precisam ser atualizados.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Atualização', 'Relevância', 'Estatísticas', 'Datas'],
  },
  {
    id: 'seo-content-writer',
    name: 'seo-content-writer',
    displayName: 'Redator de Conteúdo',
    description: 'Redige conteúdo otimizado para SEO com base em palavras-chave e briefings fornecidos. Cria conteúdo envolvente e abrangente seguindo as melhores práticas.',
    category: 'SEO',
    model: 'sonnet',
    tags: ['Redação SEO', 'Long-form', 'Keywords', 'Engajamento'],
  },
  {
    id: 'seo-keyword-strategist',
    name: 'seo-keyword-strategist',
    displayName: 'Estrategista de Keywords',
    description: 'Analisa o uso de palavras-chave no conteúdo, calcula densidade, sugere variações semânticas e palavras-chave LSI com base no tema. Previne a superotimização.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Keywords', 'LSI', 'Densidade', 'Semântica'],
  },
  {
    id: 'seo-meta-optimizer',
    name: 'seo-meta-optimizer',
    displayName: 'Otimizador de Meta',
    description: 'Cria títulos meta, descrições e sugestões de URL otimizados com base em limites de caracteres e boas práticas. Gera metadados compelentes e ricos em palavras-chave.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Meta Tags', 'Títulos', 'Descrições', 'URLs'],
  },
  {
    id: 'seo-snippet-hunter',
    name: 'seo-snippet-hunter',
    displayName: 'Caçador de Snippets',
    description: 'Formata conteúdo para ser elegível a featured snippets e recursos das SERPs. Cria blocos de conteúdo otimizados para snippets seguindo as melhores práticas.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Featured Snippets', 'SERP', 'Posição Zero'],
  },
  {
    id: 'seo-structure-architect',
    name: 'seo-structure-architect',
    displayName: 'Arquiteto de Estrutura',
    description: 'Analisa e otimiza a estrutura do conteúdo incluindo hierarquia de cabeçalhos, sugere marcação de schema e oportunidades de links internos. Cria organização amigável para buscadores.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Estrutura de Conteúdo', 'Schema Markup', 'Links Internos'],
  },
]

export const categories: Category[] = ['Engineering', 'Security', 'Analytics', 'Research', 'Marketing', 'SEO']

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

export const getModelColor = (model: ModelTier): { bg: string; text: string; label: string } => {
  const colors: Record<ModelTier, { bg: string; text: string; label: string }> = {
    opus: { bg: '#F5A623', text: '#1C1000', label: 'Opus' },
    sonnet: { bg: '#60A5FA', text: '#0A1528', label: 'Sonnet' },
    haiku: { bg: '#6EE7B7', text: '#001A12', label: 'Haiku' },
  }
  return colors[model]
}
