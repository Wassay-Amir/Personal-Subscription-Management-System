import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// In development the browser talks only to Vite (localhost:5173).
// Vite forwards every /api request to FastAPI, so the frontend can use
// relative URLs. On the VMs Nginx does the same job, so the code never changes.
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
