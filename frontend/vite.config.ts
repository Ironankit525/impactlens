import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), {
    name: 'impactlens-landing',
    transformIndexHtml: {
      order: 'pre',
      handler(html, context) {
        return context.path === '/index.html'
          ? readFileSync(new URL('../landing_page.html', import.meta.url), 'utf8')
          : html
      },
    },
  }],
  build: {
    rolldownOptions: {
      input: {
        landing: fileURLToPath(new URL('index.html', import.meta.url)),
        workspace: fileURLToPath(new URL('workspace.html', import.meta.url)),
      },
    },
  },
  server: {
    host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
