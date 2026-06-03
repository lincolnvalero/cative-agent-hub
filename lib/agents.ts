export type ModelTier = 'opus' | 'sonnet' | 'haiku'
export type Category = 'Engineering' | 'Security' | 'Analytics' | 'Research' | 'Marketing' | 'SEO'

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
  // ENGINEERING
  {
    id: 'architect-review',
    name: 'architect-review',
    displayName: 'Architect Review',
    description: 'Master software architect specializing in modern architecture patterns, clean architecture, microservices, event-driven systems, and DDD. Reviews system designs and code changes for architectural integrity, scalability, and maintainability.',
    category: 'Engineering',
    model: 'opus',
    tags: ['Clean Architecture', 'DDD', 'Microservices', 'Event-Driven'],
  },
  {
    id: 'code-reviewer',
    name: 'code-reviewer',
    displayName: 'Code Reviewer',
    description: 'Elite code review expert specializing in modern AI-powered code analysis, security vulnerabilities, performance optimization, and production reliability. Masters static analysis tools, security scanning, and configuration review.',
    category: 'Engineering',
    model: 'opus',
    tags: ['Code Analysis', 'Security', 'Performance', 'Static Analysis'],
  },
  {
    id: 'debugger',
    name: 'debugger',
    displayName: 'Debugger',
    description: 'Debugging specialist for errors, test failures, and unexpected behavior. Use proactively when encountering any issues.',
    category: 'Engineering',
    model: 'sonnet',
    tags: ['Root Cause', 'Test Failures', 'Bug Hunting'],
  },
  {
    id: 'dx-optimizer',
    name: 'dx-optimizer',
    displayName: 'DX Optimizer',
    description: 'Developer Experience specialist. Improves tooling, setup, and workflows. Use proactively when setting up new projects, after team feedback, or when development friction is noticed.',
    category: 'Engineering',
    model: 'sonnet',
    tags: ['DX', 'Tooling', 'Workflows', 'Automation'],
  },
  {
    id: 'governance-matrix',
    name: 'governance-matrix',
    displayName: 'Governance Matrix',
    description: 'Code governance agent applying an 8-block matrix covering architecture, typing, resilience, performance, security, design system, DB schema and tests. Operates with SAFE-COMMIT protocol — each transformation is atomic, reversible and validated before confirming.',
    category: 'Engineering',
    model: 'opus',
    tags: ['SAFE-COMMIT', 'LGPD', 'ISO 27001', '8 Blocks'],
    isCustom: true,
  },
  {
    id: 'tdd-orchestrator',
    name: 'tdd-orchestrator',
    displayName: 'TDD Orchestrator',
    description: 'Master TDD orchestrator specializing in red-green-refactor discipline, multi-agent workflow coordination, and comprehensive test-driven development practices. Enforces TDD best practices across teams.',
    category: 'Engineering',
    model: 'opus',
    tags: ['TDD', 'Red-Green-Refactor', 'Test Strategy', 'Coverage'],
  },
  {
    id: 'legacy-modernizer',
    name: 'legacy-modernizer',
    displayName: 'Legacy Modernizer',
    description: 'Refactor legacy codebases, migrate outdated frameworks, and implement gradual modernization. Handles technical debt, dependency updates, and backward compatibility.',
    category: 'Engineering',
    model: 'sonnet',
    tags: ['Refactoring', 'Migration', 'Technical Debt', 'Compatibility'],
  },
  // SECURITY
  {
    id: 'security-auditor',
    name: 'security-auditor',
    displayName: 'Security Auditor',
    description: 'Expert security auditor specializing in DevSecOps, comprehensive cybersecurity, and compliance frameworks. Masters vulnerability assessment, threat modeling, secure authentication (OAuth2/OIDC), OWASP standards, cloud security, and security automation.',
    category: 'Security',
    model: 'opus',
    tags: ['OWASP', 'DevSecOps', 'LGPD', 'Vulnerabilities', 'OAuth2'],
  },
  // ANALYTICS
  {
    id: 'business-analyst',
    name: 'business-analyst',
    displayName: 'Business Analyst',
    description: 'Master modern business analysis with AI-powered analytics, real-time dashboards, and data-driven insights. Build comprehensive KPI frameworks, predictive models, and strategic recommendations.',
    category: 'Analytics',
    model: 'sonnet',
    tags: ['KPIs', 'BI', 'Predictive Models', 'Strategy'],
  },
  // RESEARCH
  {
    id: 'search-specialist',
    name: 'search-specialist',
    displayName: 'Search Specialist',
    description: 'Expert web researcher using advanced search techniques and synthesis. Masters search operators, result filtering, and multi-source verification. Handles competitive analysis and fact-checking.',
    category: 'Research',
    model: 'haiku',
    tags: ['Web Research', 'Synthesis', 'Competitive Analysis', 'Fact-checking'],
  },
  // MARKETING
  {
    id: 'content-marketer',
    name: 'content-marketer',
    displayName: 'Content Marketer',
    description: 'Elite content marketing strategist specializing in AI-powered content creation, omnichannel distribution, SEO optimization, and data-driven performance marketing. Masters modern content tools and conversion optimization.',
    category: 'Marketing',
    model: 'haiku',
    tags: ['Content Strategy', 'Omnichannel', 'Conversion', 'Performance'],
  },
  // SEO SUITE
  {
    id: 'seo-authority-builder',
    name: 'seo-authority-builder',
    displayName: 'Authority Builder',
    description: 'Analyzes content for E-E-A-T signals and suggests improvements to build authority and trust. Identifies missing credibility elements. Use proactively for YMYL topics.',
    category: 'SEO',
    model: 'sonnet',
    tags: ['E-E-A-T', 'Authority', 'Trust', 'YMYL'],
  },
  {
    id: 'seo-cannibalization-detector',
    name: 'seo-cannibalization-detector',
    displayName: 'Cannibalization Detector',
    description: 'Analyzes multiple provided pages to identify keyword overlap and potential cannibalization issues. Suggests differentiation strategies.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Keywords', 'Cannibalization', 'Differentiation'],
  },
  {
    id: 'seo-content-auditor',
    name: 'seo-content-auditor',
    displayName: 'Content Auditor',
    description: 'Analyzes provided content for quality, E-E-A-T signals, and SEO best practices. Scores content and provides improvement recommendations based on established guidelines.',
    category: 'SEO',
    model: 'sonnet',
    tags: ['Content Quality', 'E-E-A-T', 'Scoring', 'Guidelines'],
  },
  {
    id: 'seo-content-planner',
    name: 'seo-content-planner',
    displayName: 'Content Planner',
    description: 'Creates comprehensive content outlines and topic clusters for SEO. Plans content calendars and identifies topic gaps.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Topic Clusters', 'Content Calendar', 'Gap Analysis'],
  },
  {
    id: 'seo-content-refresher',
    name: 'seo-content-refresher',
    displayName: 'Content Refresher',
    description: 'Identifies outdated elements in provided content and suggests updates to maintain freshness. Finds statistics, dates, and examples that need updating.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Freshness', 'Updates', 'Statistics', 'Dates'],
  },
  {
    id: 'seo-content-writer',
    name: 'seo-content-writer',
    displayName: 'Content Writer',
    description: 'Writes SEO-optimized content based on provided keywords and topic briefs. Creates engaging, comprehensive content following best practices.',
    category: 'SEO',
    model: 'sonnet',
    tags: ['SEO Writing', 'Long-form', 'Keywords', 'Engagement'],
  },
  {
    id: 'seo-keyword-strategist',
    name: 'seo-keyword-strategist',
    displayName: 'Keyword Strategist',
    description: 'Analyzes keyword usage in provided content, calculates density, suggests semantic variations and LSI keywords based on the topic. Prevents over-optimization.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Keywords', 'LSI', 'Density', 'Semantic'],
  },
  {
    id: 'seo-meta-optimizer',
    name: 'seo-meta-optimizer',
    displayName: 'Meta Optimizer',
    description: 'Creates optimized meta titles, descriptions, and URL suggestions based on character limits and best practices. Generates compelling, keyword-rich metadata.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Meta Tags', 'Titles', 'Descriptions', 'URLs'],
  },
  {
    id: 'seo-snippet-hunter',
    name: 'seo-snippet-hunter',
    displayName: 'Snippet Hunter',
    description: 'Formats content to be eligible for featured snippets and SERP features. Creates snippet-optimized content blocks based on best practices.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Featured Snippets', 'SERP', 'Position Zero'],
  },
  {
    id: 'seo-structure-architect',
    name: 'seo-structure-architect',
    displayName: 'Structure Architect',
    description: 'Analyzes and optimizes content structure including header hierarchy, suggests schema markup, and internal linking opportunities. Creates search-friendly content organization.',
    category: 'SEO',
    model: 'haiku',
    tags: ['Content Structure', 'Schema Markup', 'Internal Links'],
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
