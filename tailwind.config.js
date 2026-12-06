/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        obsidian: '#0B0D12',
        surface: '#141824',
        crimson: '#DA291C',
        gold: '#D4AF37',
        cream: '#F4ECD8',
        turf: '#2D8A4E',
      },
      fontFamily: {
        pixel: ['"Press Start 2P"', '"Chakra Petch"', 'monospace'],
        retro: ['"Chakra Petch"', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
