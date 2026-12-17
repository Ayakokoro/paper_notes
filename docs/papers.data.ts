import { createContentLoader } from 'vitepress'
import { existsSync } from 'node:fs'
import { join } from 'node:path'

export interface Paper {
  url: string
  title: string
  authors: string[]
  institutions?: string[]
  tags: string[]
  conference: string
  year: number
  category: string
  track: string
  status: string
  source?: string
  project?: string
  paper?: string
  publication?: string
  video?: string
  code?: string
  doi?: string
  session?: string
  teaser?: string
  summary?: string
  summary_source?: string
  position?: string
  priority?: number
  localPDF?: string
  text: string
}

declare const data: Paper[]
export { data }
export default createContentLoader('papers/**/*.md', {
  includeSrc: true,
  transform(pages) {
    return pages.map(({url, frontmatter, src}) => {
      const pdf = url.replace(/^\/papers\//, '/pdfs/').replace(/\.html$/, '') + '.pdf'
      return {
        ...frontmatter, url, localPDF: process.env.VITE_PUBLIC_SITE !== 'true'
          && existsSync(join(process.cwd(), pdf)) ? pdf : undefined,
        authors: frontmatter.authors || [], tags: frontmatter.tags || [],
        category: frontmatter.category || 'Other', track: frontmatter.track || 'Unknown',
        text: (src || '').replace(/^---[\s\S]*?\n---\s*/, '').replace(/^# [^\n]+/, '')
      } as Paper
    }).sort((a, b) => (b.priority || 0) - (a.priority || 0)
      || Number(b.status === 'completed') - Number(a.status === 'completed')
      || Number(!!b.teaser) - Number(!!a.teaser) || b.year - a.year || a.title.localeCompare(b.title, 'en'))
  }
})
