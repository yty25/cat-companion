import { defineConfig, type Plugin } from 'vite'
import react from '@vitejs/plugin-react'

// Serve static comparison folders the same way as GitHub Pages during local development.
const studyIndex: Plugin = {
  name: 'study-index',
  apply: 'serve',
  configureServer(server) {
    const prefix = server.config.base + 'studies/'
    server.middlewares.use((req, _res, next) => {
      if (!('url' in req) || typeof req.url !== 'string') return next()
      const url = req.url
      if (url.startsWith(prefix) && /^[a-zA-Z0-9_-]+\/(?:\?|$)/.test(url.slice(prefix.length))) {
        req.url = url.replace(/\/(?=\?|$)/, '/index.html')
      }
      next()
    })
  },
}

export default defineConfig({ base: '/cat-companion/', plugins: [react(), studyIndex] })
