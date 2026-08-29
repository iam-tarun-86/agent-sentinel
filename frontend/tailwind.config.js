/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        cyberDark: '#05070d',
        cyberPanel: '#0b0f19',
        cyberBorder: '#1e293b',
        cyberGreen: '#00ff88',
        cyberRed: '#ff2a2a',
        cyberCyan: '#00f0ff',
        cyberAmber: '#ffaa00',
        cyberPurple: '#a855f7'
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'Courier New', 'monospace'],
        sans: ['Inter', 'system-ui', 'sans-serif']
      },
      animation: {
        'pulse-fast': 'pulse 1s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow-red': 'glowRed 2s ease-in-out infinite alternate',
        'glow-green': 'glowGreen 2s ease-in-out infinite alternate'
      },
      keyframes: {
        glowRed: {
          '0%': { boxShadow: '0 0 5px rgba(255, 42, 42, 0.2)' },
          '100%': { boxShadow: '0 0 20px rgba(255, 42, 42, 0.6)' }
        },
        glowGreen: {
          '0%': { boxShadow: '0 0 5px rgba(0, 255, 136, 0.2)' },
          '100%': { boxShadow: '0 0 20px rgba(0, 255, 136, 0.6)' }
        }
      }
    },
  },
  plugins: [],
}
