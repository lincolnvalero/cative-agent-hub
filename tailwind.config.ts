import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: '#08090D',
          secondary: '#0D0F17',
          card: '#0D0F17',
          'card-hover': '#121520',
        },
        border: {
          primary: '#1A1F2E',
          'primary-hover': '#1A1F2E',
        },
        text: {
          primary: '#E8ECF5',
          secondary: '#636D85',
          dim: '#2E3450',
        },
        model: {
          opus: '#F5A623',
          'opus-bg': '#1C1000',
          sonnet: '#60A5FA',
          'sonnet-bg': '#0A1528',
          haiku: '#6EE7B7',
          'haiku-bg': '#001A12',
        },
        category: {
          engineering: '#3B82F6',
          security: '#F87171',
          seo: '#34D399',
          marketing: '#FB923C',
          analytics: '#A78BFA',
          research: '#38BDF8',
        },
      },
      fontFamily: {
        mono: ['var(--font-ibm-plex-mono)', 'monospace'],
        sans: ['var(--font-ibm-plex-sans)', 'sans-serif'],
      },
      animation: {
        'fade-in': 'fadeIn 0.3s ease-out',
        'slide-in': 'slideIn 0.3s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideIn: {
          '0%': { transform: 'translateX(100%)' },
          '100%': { transform: 'translateX(0)' },
        },
      },
    },
  },
  plugins: [],
}
export default config
