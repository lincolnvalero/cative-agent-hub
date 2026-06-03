'use client'

import { Category, CATEGORY_LABELS } from '@/lib/agents'

interface FilterTabsProps {
  categories: Category[]
  activeCategory: Category | null
  onCategoryChange: (category: Category | null) => void
}

const categoryEmojis: Record<string, string> = {
  Engineering: '⚙️',
  Security: '🔒',
  Analytics: '📊',
  Research: '🔍',
  Marketing: '📢',
  SEO: '🚀',
}

export function FilterTabs({
  categories,
  activeCategory,
  onCategoryChange,
}: FilterTabsProps) {
  return (
    <div className="px-6 py-4 border-b border-border-primary overflow-x-auto">
      <div className="flex gap-3 min-w-max">
        <button
          onClick={() => onCategoryChange(null)}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 whitespace-nowrap ${
            activeCategory === null
              ? 'bg-bg-card-hover border-blue-400'
              : 'border-border-primary hover:border-border-primary'
          }`}
          style={{
            borderColor: activeCategory === null ? '#60A5FA' : '#1A1F2E',
            color: activeCategory === null ? '#E8ECF5' : '#636D85',
          }}
        >
          Todos
        </button>

        {categories.map((category) => (
          <button
            key={category}
            onClick={() => onCategoryChange(category)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 whitespace-nowrap border ${
              activeCategory === category
                ? 'bg-bg-card-hover'
                : 'border-border-primary hover:border-border-primary'
            }`}
            style={{
              borderColor:
                activeCategory === category ? '#1A1F2E' : '#1A1F2E',
              color:
                activeCategory === category ? '#E8ECF5' : '#636D85',
              backgroundColor:
                activeCategory === category ? '#121520' : 'transparent',
            }}
          >
            <span className="mr-2">{categoryEmojis[category]}</span>
            {CATEGORY_LABELS[category]}
          </button>
        ))}
      </div>
    </div>
  )
}
