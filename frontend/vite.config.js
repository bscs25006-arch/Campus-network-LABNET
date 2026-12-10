import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      // In development, Vite forwards every /api request to the FastAPI backend.
      // On the VMs, Nginx on VM1 does the same job, so the frontend code never changes.
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
