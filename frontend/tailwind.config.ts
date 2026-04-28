import type { Config } from 'tailwindcss'

export default {
  content: ['./index.html', './src/**/*.{vue,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Claude-inspired tokens
        claude: {
          bg: '#F5F4EE',
          panel: '#FAF9F5',
          border: '#E8E6DC',
          ink: '#262624',
          muted: '#6B6A63',
          accent: '#CC785C',
          accentHover: '#B76A4F',
          bubbleUser: '#F0EEE6',
          bubbleAssistant: '#FFFFFF',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'PingFang SC', 'Microsoft YaHei', 'sans-serif'],
        serif: ['"Source Serif 4"', 'Georgia', 'serif'],
      },
      borderRadius: {
        bubble: '16px',
      },
      boxShadow: {
        soft: '0 1px 2px rgba(0,0,0,0.04), 0 4px 12px rgba(0,0,0,0.04)',
      },
      transitionTimingFunction: {
        claude: 'cubic-bezier(0.22, 1, 0.36, 1)',
      },
    },
  },
  plugins: [],
} satisfies Config
