export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        safe: '#22c55e',
        caution: '#f59e0b',
        harmful: '#f97316',
        hazardous: '#ef4444'
      },
      boxShadow: {
        glow: '0 0 0 1px rgba(148,163,184,0.15), 0 12px 40px rgba(15,23,42,0.45)'
      }
    }
  },
  plugins: []
}