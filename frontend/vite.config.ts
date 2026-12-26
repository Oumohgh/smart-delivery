import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwind from '@tailwindcss/vite'

export default defineConfig(({ mode }) => {
  const backend = loadEnv(mode, process.cwd(), '').SMARTLOGI_API_PROXY || 'http://127.0.0.1:8000'
  const proxy = { '/api': { target: backend, changeOrigin: true } }
  return {
    plugins: [react(), tailwind()],
    server: { proxy },
    preview: { proxy },
  }
})
