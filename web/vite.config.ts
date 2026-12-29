import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/ask': 'http://localhost:8001' },
  },
  test: { environment: 'jsdom', globals: true, include: ['src/**/*.test.tsx'] },
})