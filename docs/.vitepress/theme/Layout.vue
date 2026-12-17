<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted, watch, nextTick, type Component } from 'vue'
import { useData, useRouter, withBase } from 'vitepress'
import { LibraryBig, BookOpenText, Bookmark, Search, Sun, Moon, Menu, X, CircleHelp,
  Box, Aperture, Waves, Film, Image, Layers, MousePointer2, Shapes, Printer, Ellipsis,
  PanelLeftClose, PanelLeftOpen, ChevronDown } from 'lucide-vue-next'
import { data, type Paper } from '../../papers.data'
import Library from './Library.vue'
import Reader from './Reader.vue'

const { page, isDark } = useData()
const router = useRouter()
const home = withBase('/')
const publicSite = import.meta.env.VITE_PUBLIC_SITE === 'true'
const reportPath = 'reports/siggraph-asia-2026.md'
const isReport = computed(() => page.value.relativePath === reportPath)
const current = computed(() => data.find(p => p.url.replace(/\.html$/, '') === '/' + page.value.relativePath.replace(/\.md$/, '')))
const mobileNav = ref(false), folded = ref(false)
const help = ref<HTMLDialogElement>(), search = ref<HTMLInputElement>()
const collection = ref('全部论文'), conference = ref(''), category = ref('')
const year = ref(''), track = ref(''), order = ref('默认排序'), mode = ref('grid'), pageNo = ref(1)
const query = ref('')
const saved = ref(new Set<string>())
const conferences = ['SIGGRAPH', 'SIGGRAPH Asia', 'EGSR']
const groups: Record<string, Component> = {
  Rendering: Aperture, Geometry: Box, Simulation: Waves, Animation: Film,
  Imaging: Image, Appearance: Layers, Fabrication: Printer, Interaction: MousePointer2, Other: Ellipsis
}
const categories = [...new Set([...Object.keys(groups), ...data.map(p=>p.category)])]
  .filter(c => data.some(p => p.category === c))
const shelves = computed(() => [
  { name: '全部论文', icon: LibraryBig, n: data.length },
  { name: '精读笔记', icon: BookOpenText, n: data.filter(p => p.status === 'completed').length },
  { name: '我的收藏', icon: Bookmark, n: data.filter(p => saved.value.has(p.url)).length }
])
const scope = computed(() => data.filter(p => {
  if (collection.value === '精读笔记' && p.status !== 'completed') return false
  if (collection.value === '我的收藏' && !saved.value.has(p.url)) return false
  return (!year.value || String(p.year) === year.value) && (!track.value || p.track === track.value)
}))
const paperIndex = new Map(data.map(p => [p.url, [
  p.title, ...p.authors, ...p.tags, p.conference, p.year, p.category, p.session, p.doi,
  ...(p.institutions || []), p.summary, p.text
].join(' ').toLowerCase()]))
const matches = computed(() => {
  const words = query.value.trim().toLowerCase().split(/\s+/).filter(Boolean)
  return scope.value.filter(p => words.every(w => paperIndex.get(p.url)!.includes(w)))
})
const byConf = (p: Paper) => !conference.value || p.conference === conference.value
const byCategory = (p: Paper) => !category.value || p.category === category.value
const filtered = computed(() => {
  const items = matches.value.filter(p => byConf(p) && byCategory(p))
  if (order.value === '标题 A–Z') items.sort((a,b) => a.title.localeCompare(b.title, 'en'))
  else if (order.value.startsWith('年份')) items.sort((a,b) => (order.value.includes('从新') ? b.year-a.year : a.year-b.year))
  return items
})
const active = computed(() => !!(query.value || year.value || track.value || conference.value || category.value))
const title = computed(() => query.value ? '搜索结果' : [conference.value, category.value].filter(Boolean).join(' · ') || collection.value)

function backToList() {
  mobileNav.value = false
  if (current.value || isReport.value || page.value.isNotFound) router.go(home)
  else window.scrollTo(0, 0)
}
function reset(name = '全部论文') {
  query.value = year.value = track.value = conference.value = category.value = ''
  collection.value = name
  pageNo.value = 1
  backToList()
}
function toggleFilter(key: 'category'|'conference', value: string) {
  const selected = key === 'category' ? category : conference
  selected.value = selected.value === value ? '' : value
  backToList()
}
function toggleSave(url: string) {
  if (saved.value.has(url)) saved.value.delete(url)
  else saved.value.add(url)
  localStorage.setItem('paper-notes:saved', JSON.stringify([...saved.value]))
}
function byTag(tag: string) {
  reset()
  query.value = tag
}
function onKey(ev: KeyboardEvent) {
  if (help.value?.open) return
  if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') {
    ev.preventDefault()
    mobileNav.value = false
    search.value?.focus()
    search.value?.select()
  }
  if (ev.key === 'Escape') {
    mobileNav.value = false
    search.value?.blur()
    if (!current.value) query.value = ''
  }
}
onMounted(() => {
  try {
    saved.value = new Set(JSON.parse(localStorage.getItem('paper-notes:saved') || '[]'))
    if (localStorage.getItem('paper-notes:layout') === 'list') mode.value = 'list'
  } catch { /* Damaged preferences shouldn't prevent reading. */ }
  window.addEventListener('keydown', onKey)
})
onUnmounted(() => window.removeEventListener('keydown', onKey))
watch(mode, val => localStorage.setItem('paper-notes:layout', val))
watch([query, category, conference, year, track, order, collection], () => {
  pageNo.value = 1
  if (!current.value) window.scrollTo(0,0)
})
watch(query, async () => {
  if (current.value || isReport.value) { await router.go(home); await nextTick(); search.value?.focus() }
})
</script>

<template>
  <div class="shell" :class="{folded, 'nav-open': mobileNav}">
    <header class="top">
      <button class="mobile icon" @click="mobileNav = !mobileNav" aria-label="切换导航"><Menu/></button>
      <a class="brand" :href="home" @click.prevent="reset()"><img :src="withBase('/mark.svg')" alt=""/>Paper Notes</a>
      <button class="fold icon" @click="folded = !folded" :aria-label="folded ? '展开侧栏' : '收起侧栏'">
        <component :is="folded ? PanelLeftOpen : PanelLeftClose" />
      </button>
      <label class="search">
        <Search :size="18" />
        <input ref="search" v-model="query" type="text" aria-label="搜索论文" placeholder="搜索论文、作者、关键词…" @keydown.enter="backToList" />
        <button v-if="query" @click="query = ''" title="清空搜索"><X :size="16"/></button>
        <kbd v-else>Ctrl K</kbd>
      </label>
      <div class="spacer"/>
      <button class="icon" @click="help?.showModal()" title="使用说明" aria-label="使用说明"><CircleHelp /></button>
      <button class="icon" @click="isDark = !isDark" :title="isDark ? '浅色模式' : '深色模式'">
        <Sun v-if="isDark"/><Moon v-else/>
      </button>
    </header>
    <div v-if="mobileNav" class="backdrop" @click="mobileNav=false"/>
    <aside class="sidebar">
      <nav aria-label="论文导航">
        <button v-for="s in shelves" :key="s.name" @click="reset(s.name)" class="side-link"
          :class="{selected: !isReport && collection === s.name && !(collection === '全部论文' && (category || conference))}">
          <component :is="s.icon" />{{ s.name }}<span>{{ s.n }}</span>
        </button>
        <details open>
          <summary>会议<ChevronDown /></summary>
          <button class="side-link" v-for="c of conferences" :key="c" :class="{selected: conference === c}"
            @click="toggleFilter('conference',c)">
            <b class="dot" :data-venue="c"></b>{{ c }}
            <span>{{ matches.filter(p => p.conference === c && byCategory(p)).length }}</span>
          </button>
        </details>
        <a v-if="publicSite" class="side-link report-link" :class="{selected: isReport}"
           :href="withBase('/' + reportPath.replace(/\.md$/, '.html'))" @click="mobileNav = false">
          <BookOpenText/>SIGGRAPH Asia 2026 导读
        </a>
        <details open>
          <summary>研究方向<ChevronDown /></summary>
          <button class="side-link" v-for="c of categories" :key="c" :class="{selected: category === c}"
            @click="toggleFilter('category',c)">
            <component :is="groups[c] || Shapes" />{{ c }}
            <span>{{ matches.filter(p => p.category === c && byConf(p)).length }}</span>
          </button>
        </details>
      </nav>
    </aside>

    <main>
      <div v-if="page.isNotFound" class="empty"><h1>未找到这篇笔记</h1><a :href="home">返回论文库</a></div>
      <div v-else-if="isReport" class="reader report">
        <div class="reader-nav"><button @click="reset()">← 返回论文库</button></div>
        <article class="markdown"><Content /></article>
      </div>
      <Reader v-else-if="current" :key="current.url" :paper="current" :papers="filtered"
        :saved="saved.has(current.url)" @save="toggleSave(current.url)" @back="backToList" @tag="byTag" />
      <Library v-else :papers="filtered" :title="title" :saved="saved" :active-filters="active"
        v-model:year="year" v-model:track="track" v-model:mode="mode" v-model:order="order" v-model:page-no="pageNo"
        @save="toggleSave" @clear="reset()"/>
    </main>

    <dialog ref="help" @click.self="help?.close()">
      <div>
        <button class="icon" @click="help?.close()" title="关闭"><X/></button>
        <h2>使用说明</h2>
        <h3>查找论文</h3>
        <p>按 <kbd>Ctrl K</kbd> 搜索标题、作者、标签和笔记全文。用空格组合关键词，再按会议、研究方向、年份或发表轨道筛选。</p>
        <h3>阅读和收藏</h3>
        <p>蓝色书本标记表示已有中文精读。其余条目提供论文或项目入口。收藏保存在当前浏览器和站点地址下。</p>
        <h3>收录范围</h3>
        <p>题录来自 <a href="https://kesen.realtimerendering.com/" target="_blank" rel="noopener">Ke-Sen Huang 的公开索引</a>、Crossref 和会议日程，部分年份尚未收全。研究方向按分会场和题名初分，导读与精读由 Codex 辅助整理，数据请以原文为准。</p>
        <p v-if="!publicSite">在项目 README 中查看增量同步和生成精读的方法。</p>
      </div>
    </dialog>
  </div>
</template>
