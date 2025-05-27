import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import Markdown from '@pity/vite-plugin-react-markdown'
import tailwindcss from '@tailwindcss/vite'
import path from 'path'

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
    Markdown({
      wrapperComponentName: 'ReactMarkdown'
    })
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src') // Use '@' as an alias for the 'src' directory
    }
  }
})
