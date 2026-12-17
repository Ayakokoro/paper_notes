import { execFileSync } from 'node:child_process'
import { writeFileSync, readdirSync } from 'node:fs'
import { resolve, join } from 'node:path'

// The public build consumes only the filtered snapshot, even on a PC with local PDFs.
process.env.VITE_PUBLIC_SITE = 'true'
const { build, serve } = await import('vitepress')
const output = resolve('docs/.vitepress/pages-dist')
const publish = process.argv[2] === 'publish'
const dryRun = process.argv.includes('--dry-run')

function git(args, options = {}) {
  return execFileSync('git', args, { encoding: 'utf8', ...options }).trim()
}

if (publish) {
  if (git(['branch', '--show-current']) !== 'main') throw Error('请切到 main 分支后再发布')
  if (!dryRun) {
    git(['fetch', '--no-tags', 'origin', 'main', 'gh-pages'])
    if (git(['rev-parse', 'HEAD']) !== git(['rev-parse', 'origin/main'])) {
      throw Error('本地与远程 main 不一致，请先检查并同步提交')
    }
    if (git(['status', '--porcelain', '--untracked-files=no', '--', '.', ':(exclude)published'])) {
      throw Error('项目代码有未提交的改动。请先检查并提交，或用 git stash 暂时保存。')
    }
  }
  const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python'
  execFileSync(resolve(python), ['-X', 'utf8', 'scripts/export_pages.py'], { stdio: 'inherit' })
}

if (process.argv[2] === 'preview') {
  await serve({ root: 'docs', port: 4174 })
} else {
  await build('docs')
  writeFileSync(join(output, '.nojekyll'), '')
}

if (publish) {
  // The site branch has its own index. No checkout or force-push is needed.
  const dir = git(['rev-parse', '--absolute-git-dir'])
  const siteGit = (...args) => git(['--git-dir', dir, '--work-tree', output, ...args], {
    cwd: output, env: { ...process.env, GIT_INDEX_FILE: join(dir, 'pages.index') }
  })
  siteGit('read-tree', '--empty')
  siteGit('add', '--all', '--', '.')
  const files = siteGit('ls-files').split('\n')
  if (!files.includes('index.html') || !files.includes('.nojekyll') ||
      files.some(f => f !== '.nojekyll' && !/\.(html|css|js|json|svg|png|webp|jpe?g|woff2)$/.test(f))) {
    throw Error('静态目录中缺少首页或存在非网页文件，已停止发布')
  }
  const count = readdirSync('published/papers', { recursive: true }).filter(p => p.endsWith('.md')).length
  if (!count || count !== files.filter(f => f.startsWith('papers/') && f.endsWith('.html')).length) {
    throw Error('论文数量与导出页面不一致，已停止发布')
  }
  const tree = siteGit('write-tree')
  const same = tree === git(['rev-parse', 'origin/gh-pages^{tree}'])
  console.log(`已检查 ${count} 篇论文，网站内容${same ? '没有变化' : '有更新'}。`)
  if (!dryRun) {
    git(['add', '-A', '--', 'published'])
    if (git(['diff', '--cached', '--name-only', '--', 'published'])) {
      git(['commit', '--only', '-m', 'Update public paper notes', '--', 'published'])
    }
    const site = same ? 'origin/gh-pages' : git(['commit-tree', tree, '-p', 'origin/gh-pages', '-m', 'Update website'])
    git(['push', '--atomic', 'origin', 'HEAD:refs/heads/main', site + ':refs/heads/gh-pages'])
    console.log('已同步公开仓库。若有网页更新，可在 GitHub Actions 查看 Pages 发布进度。')
  }
}
