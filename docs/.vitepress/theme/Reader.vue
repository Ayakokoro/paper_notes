<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { useData, withBase } from 'vitepress'
import { ArrowLeft, ArrowUpRight, Bookmark, ChevronRight, FileText, CodeXml, Video, Copy, Check,
  BookOpenText, Link2, ExternalLink, X, ZoomIn, ZoomOut } from 'lucide-vue-next'
import type { Paper } from '../../papers.data'

const props = defineProps<{ paper: Paper, papers: Paper[], saved: boolean }>()
defineEmits<{ save: [], back: [], tag: [tag:string] }>()
const { page, isDark } = useData()
const p = props.paper
const ready = p.status === 'completed'
const publicSite = import.meta.env.VITE_PUBLIC_SITE === 'true'
const localPDF = !publicSite && p.localPDF ? withBase(p.localPDF) : undefined
const next = computed(() => {
  const i = props.papers.findIndex(q => q.url === p.url)
  return i >= 0 ? props.papers[i+1] : undefined
})
const links = [
  { url: localPDF || p.paper, title: localPDF ? '本地 PDF' : '论文 PDF', icon: FileText },
  { url: p.project, title: '项目主页', icon: ArrowUpRight },
  { url: p.code, title: '代码', icon: CodeXml },
  { url: p.video, title: '视频', icon: Video },
  { url: p.publication || (p.doi && 'https://doi.org/' + p.doi.replace(/^https?:\/\/doi.org\//, '')), title: '出版页', icon: Link2 },
  { url: p.source, title: '会议索引', icon: ExternalLink }
].filter((l,i,all) => l.url && (/^https?:\/\//i.test(l.url) || l.url === localPDF)
  && all.findIndex(r => r.url === l.url) === i)
const sections = ref<{name:string, id:string}[]>([])
const active = ref('')
const content = ref<HTMLElement>()
const zoom = ref<HTMLDialogElement>()
const enlarged = ref<HTMLImageElement>()
const imagePane = ref<HTMLDivElement>()
const fullSize = ref(false)
const figureText = ref(''), figureSource = ref('')
const copied = ref(false)
const [_,venue,year,file] = page.value.relativePath.split('/')
const command = publicSite ? '' : './.venv/Scripts/python.exe -X utf8 scripts/analyze.py --venue ' + venue + ' --year ' + year + ' --slug ' + file.slice(0,-3)
async function copy() {
  await navigator.clipboard.writeText(command)
  copied.value = true
  setTimeout(() => {copied.value = false}, 2000)
}
function openImage(e: MouseEvent | KeyboardEvent) {
  if (!(e.target instanceof HTMLImageElement)) return
  e.preventDefault()
  const image = e.target
  const caption = image.closest('p')?.nextElementSibling?.querySelector('em')
  const source = caption?.querySelector('a')
  enlarged.value = image
  figureText.value = caption?.textContent?.replace(source?.textContent || '', '') || image.alt
  figureSource.value = source?.href || ''
  fullSize.value = false
  zoom.value?.showModal()
}
async function toggleSize(e: MouseEvent) {
  const pane = imagePane.value!
  const image = pane.querySelector('img')!
  const box = image.getBoundingClientRect()
  const x = e.target === image ? (e.clientX - box.left) / box.width : .5
  const y = e.target === image ? (e.clientY - box.top) / box.height : .5
  fullSize.value = !fullSize.value
  await nextTick()
  pane.scrollLeft = pane.scrollWidth * x - pane.clientWidth / 2
  pane.scrollTop = pane.scrollHeight * y - pane.clientHeight / 2
}

let heads: HTMLHeadingElement[] = []
function update() {
  const cutoff = 135
  active.value = heads.filter(h => h.getBoundingClientRect().top < cutoff).at(-1)?.id || heads[0]?.id
  if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) active.value = heads.at(-1)?.id
}
let diagrams: {el: HTMLElement, code: string}[] = []
async function draw() {
  if (!diagrams.length) return
  const w = window as any
  if (!w.mermaid) {
    await (w.diagramBundle ||= new Promise((resolve,reject) => {
      const s = document.createElement('script')
      s.src = withBase('/mermaid.min.js')
      s.onload = resolve
      s.onerror = reject
      document.head.append(s)
    }))
  }
  w.mermaid.initialize({startOnLoad:false, securityLevel:'strict', theme: isDark.value ? 'dark' : 'default',
    fontFamily:'Inter, Microsoft YaHei, sans-serif', flowchart:{htmlLabels:false}, suppressErrorRendering:true})
  for (const {el,code} of diagrams) {
    if (!el.isConnected) continue
    try {
      const result = await w.mermaid.render('flow' + Math.random().toString(36).slice(2), code)
      el.innerHTML = result.svg
    } catch { el.textContent = code }
  }
}
watch(isDark, draw)
onMounted(() => {
  const doc = content.value!
  doc.querySelectorAll('img').forEach(img => {
    img.tabIndex = 0
    img.setAttribute('role', 'button')
    img.title = '点击放大查看原图'
  })
  heads = Array.from(doc.querySelectorAll('h2'))
  sections.value = heads.map(h => ({id:h.id, name:h.innerText.trim().replace(/^#\s*/, '')}))
  diagrams = Array.from(doc.querySelectorAll<HTMLElement>('pre.diagram')).map(el => ({el,code:el.textContent || ''}))
  if (localPDF && p.paper) {
    doc.querySelectorAll<HTMLAnchorElement>('a[href]').forEach(a => {
      if (a.href.split('#')[0] === p.paper) a.href = localPDF + a.hash
    })
  }
  update()
  window.addEventListener('scroll', update, {passive:true})
  draw()
})
onUnmounted(() => window.removeEventListener('scroll', update))
</script>

<template>
  <div class="reader">
    <div class="reader-nav">
      <button @click="$emit('back')"><ArrowLeft />返回列表</button>
      <div class="spacer"/>
      <button class="save" :aria-pressed="saved" @click="$emit('save')"><Bookmark/>{{ saved ? '已收藏' : '收藏' }}</button>
    </div>
    <div class="reader-body">
      <article>
        <div class="meta">
          <span class="venue" :data-venue="p.conference">{{p.conference}} {{p.year}}</span>
          <i/><span>{{p.category}}</span>
          <template v-if="p.track !== 'Unknown'"><i/><span>{{ p.track }} Track</span></template>
        </div>
        <h1>{{p.title}}</h1>
        <p class="byline">{{ p.authors.join(', ') }}</p>
        <p class="institutions" v-if="p.institutions?.length">{{ p.institutions.join(' · ') }}</p>
        <div class="tags">
          <button v-for="tag in p.tags" :key="tag" @click="$emit('tag',tag)">{{ tag }}</button>
        </div>
        <div class="links">
          <a v-for="link in links" :key="link.url" :href="link.url" target="_blank" rel="noopener noreferrer">
            <component :is="link.icon"/>{{link.title}}
          </a>
        </div>
        <div v-if="!ready" class="pending">
          <a v-if="p.teaser" :href="p.project || p.paper" target="_blank" rel="noopener"><img :src="withBase(p.teaser)" alt="作者项目预览图"/></a>
          <p v-if="p.session">{{p.session}}</p>
          <template v-if="p.summary && p.summary_source">
            <h2><BookOpenText/> 摘要导读</h2>
            <p class="brief">{{ p.summary }}</p>
            <p>根据<a :href="p.summary_source" target="_blank" rel="noopener noreferrer">论文摘要</a>整理，尚未核对全文。</p>
          </template>
          <h2 v-else><BookOpenText/> {{ publicSite ? '暂未发布精读笔记' : '尚未生成精读笔记' }}</h2>
          <template v-if="!publicSite">
            <h2 v-if="p.summary && p.summary_source">生成全文精读</h2>
            <p>在项目目录中运行下方命令，使用 Codex 分析这篇论文。执行会使用登录账号的额度。</p>
            <p v-if="!localPDF && !p.paper && !p.project && !p.publication">目录中没有公开全文地址，请先将论文放在 <code>{{ page.relativePath.replace('papers/', 'pdfs/').replace(/\.md$/, '.pdf') }}</code>。</p>
            <div><code>{{command}}</code><button :title="copied ? '已复制' : '复制命令'" @click="copy">
              <Check v-if="copied"/><Copy v-else/></button></div>
          </template>
        </div>
        <div class="markdown" ref="content" @click="openImage" @keydown.enter="openImage" @keydown.space="openImage"><Content /></div>
        <p class="credit" v-if="p.teaser && !p.text.includes('封面') && p.project">
          封面来自<a :href="p.project" target="_blank" rel="noopener">作者项目页</a>。
        </p>
        <a v-if="next" class="next" :href="withBase(next.url)"><span>下一篇</span>{{next.title}}<ChevronRight /></a>
      </article>
      <aside v-if="ready" class="toc">
        <b>本页目录</b>
        <a v-for="s in sections" :key="s.id" :href="'#' + s.id" :class="{current: s.id === active}">{{s.name}}</a>
      </aside>
    </div>
    <dialog class="zoom" ref="zoom" aria-label="论文插图" @click.self="zoom?.close()">
      <header>
        <a v-if="figureSource" :href="figureSource" target="_blank" rel="noopener">查看原文页<ArrowUpRight /></a>
        <div class="spacer"/>
        <button @click="toggleSize" :aria-pressed="fullSize">
          <component :is="fullSize ? ZoomOut : ZoomIn" />{{ fullSize ? '适应窗口' : '原始大小' }}
        </button>
        <button title="关闭" aria-label="关闭插图" @click="zoom?.close()"><X/></button>
      </header>
      <div ref="imagePane" class="image-pane" :class="{native: fullSize}" @click.self="zoom?.close()">
        <img :src="enlarged?.src" :alt="enlarged?.alt" @click="toggleSize" />
      </div>
      <p v-if="figureText">{{ figureText }}</p>
    </dialog>
  </div>
</template>
