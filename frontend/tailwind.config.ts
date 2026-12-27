import type { Config } from 'tailwindcss'
import { colors } from './src/theme/colors'

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: { cipher: colors },
    },
  },
  plugins: [],
} satisfies Config
