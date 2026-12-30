import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { viteSingleFile } from 'vite-plugin-singlefile'
export default defineConfig({
  base: './',
  plugins: [vue(), viteSingleFile()],
  build: { target: 'es2020', outDir: 'server/web', emptyOutDir: false },
  server: { proxy: { '/api': 'http://127.0.0.1:5057' } },
})
