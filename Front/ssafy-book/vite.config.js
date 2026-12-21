/// <reference types="vitest/config" />
import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig(({ command, mode }) => ({
  plugins: [vue(), command === 'serve' && mode === 'development' ? vueDevTools() : null].filter(
    Boolean,
  ),
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    // 개발 중에는 같은 오리진(/api)으로 요청하고 Vite가 Django로 넘긴다. (명세 §6.3)
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  test: {
    environment: 'jsdom',
    include: ['src/**/*.{test,spec}.js'],
    restoreMocks: true,
    unstubEnvs: true,
    unstubGlobals: true,
  },
}))
