import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueJsx from '@vitejs/plugin-vue-jsx'
import vueDevTools from 'vite-plugin-vue-devtools'
import Markdown from 'unplugin-vue-markdown/vite'
import Shiki from '@shikijs/markdown-it'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue({
      include: [/\.vue$/, /\.md$/],
    }),
    vueJsx(),
    vueDevTools(),
    Markdown({
      markdownItOptions: {
        html: true,
        linkify: true,
        typographer: true,
      },
      exposeFrontmatter: true,
      exportFrontmatter: true,
      async markdownItSetup(md) {
        md.use(
          await Shiki({
            themes: {
              light: 'github-dark',
              dark: 'github-dark',
            },
            defaultColor: 'dark',
          }),
        )
      },
      wrapperClasses: 'markdown-body',
    }),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/threads': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
