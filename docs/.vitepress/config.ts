import { defineConfig } from 'vitepress'
import { copyFileSync, createReadStream, existsSync, mkdirSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'

const root = process.cwd()
const publicSite = process.env.VITE_PUBLIC_SITE === 'true'
const repo = process.env.GITHUB_REPOSITORY?.split('/')[1] || 'paper_notes'
const base = publicSite && !repo.endsWith('.github.io') ? `/${repo}/` : '/'
const diagramScript = resolve(root, 'node_modules/mermaid/dist/mermaid.min.js')
const pdfPattern = /^\/pdfs\/[a-z0-9-]+\/\d{4}\/[a-z0-9-]+\.pdf$/

export default defineConfig({
  title: 'Paper Notes',
  description: 'SIGGRAPH、SIGGRAPH Asia 与 EGSR 图形学论文库和中文精读笔记',
  base,
  ...(publicSite ? {
    srcDir: '../published',
    outDir: '.vitepress/pages-dist',
    cacheDir: '.vitepress/pages-cache'
  } : {}),
  lang: 'zh-CN',
  appearance: { initialValue: 'light' },
  head: [['link', { rel: 'icon', href: base + 'mark.svg' }]],
  prefetchLinks: false,
  scrollOffset: 96,
  markdown: {
    math: true,
    config(md) {
      const original = md.renderer.rules.fence!
      md.renderer.rules.fence = (tokens, idx, options, env, self) => {
        const block = tokens[idx]
        if (block.info.trim() === 'mermaid') {
          return '<pre class="diagram">' + md.utils.escapeHtml(block.content) + '</pre>'
        }
        return original(tokens, idx, options, env, self)
      }
    }
  },
  vite: {
    server: {
      watch: { ignored: ['**/.vitepress/dist/**', '**/.vitepress/cache/**', '**/.vitepress/pages-*/**'] },
      fs: { strict: true, allow: [resolve(root, 'docs'), resolve(root, 'node_modules')] }
    },
    plugins: [{
      name: 'paper-assets',
      configureServer(server) {
        if (publicSite) return
        server.middlewares.use((req, res, next) => {
          const url = req.url?.split('?')[0] || ''
          if (url === '/favicon.ico') {
            res.writeHead(302, { Location: '/mark.svg' })
            return res.end()
          }
          const script = url === '/mermaid.min.js'
          if (!script && !pdfPattern.test(url)) return next()
          const file = script ? diagramScript : join(root, url)
          if (!existsSync(file)) return next()
          res.setHeader('Content-Type', script ? 'text/javascript' : 'application/pdf')
          createReadStream(file).on('error', next).pipe(res)
        })
      }
    }]
  },
  buildEnd(site) {
    copyFileSync(diagramScript, join(site.outDir, 'mermaid.min.js'))
    if (publicSite) return
    for (const page of site.pages) {
      const path = '/' + page.replace(/^papers\//, 'pdfs/').replace(/\.md$/, '.pdf')
      if (pdfPattern.test(path) && existsSync(join(root, path))) {
        const dest = join(site.outDir, path)
        mkdirSync(dirname(dest), { recursive: true })
        copyFileSync(join(root, path), dest)
      }
    }
  }
})
