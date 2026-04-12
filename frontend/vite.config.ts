import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        timeout: 600000,
        configure: (proxy, _options) => {
          proxy.on('error', (_err, _req, res) => {
            if (!res.headersSent) {
              res.writeHead(502, { 'Content-Type': 'application/json' })
              res.end(JSON.stringify({ detail: '后端服务连接失败，请确认后端已启动' }))
            }
          })
          proxy.on('proxyReq', (proxyReq, req) => {
            if (req.url && (req.url.includes('/analyze/') || (req.url.indexOf('/generate') !== -1))) {
              proxyReq.setTimeout(600000)
            }
          })
        }
      },
      '/exports': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/uploads': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
