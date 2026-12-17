<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { withBase } from 'vitepress'
import { Bookmark, CalendarDays, Layers3, ChevronDown, ArrowDownWideNarrow, LayoutGrid, List,
  ChevronLeft, ChevronRight, BookOpenText, SearchX, RotateCcw } from 'lucide-vue-next'
import { data, type Paper } from '../../papers.data'
import Wave from './Wave.vue'
import Art from './Art.vue'

const props = defineProps<{
  papers: Paper[], title: string, saved: Set<string>, activeFilters: boolean
}>()
const emit = defineEmits<{ save: [url: string], clear: [] }>()
const year = defineModel<string>('year', {required: true})
const track = defineModel<string>('track', {required: true})
const order = defineModel<string>('order', {required: true})
const mode = defineModel<string>('mode', {required: true})
const pageNo = defineModel<number>('pageNo', {required: true})
const years = [...new Set(data.map(p => p.year))].sort((a,b) => b-a)
const tracks = [...new Set(data.map(p => p.track))].sort()
const ready = computed(() => props.papers.filter(p => p.status === 'completed').length)
const per = 24
const last = computed(() => Math.max(1, Math.ceil(props.papers.length / per)))
const visible = computed(() => props.papers.slice((pageNo.value-1)*per, pageNo.value*per))
const pages = computed(() => {
  const start = Math.max(1, Math.min(last.value-4, pageNo.value-2))
  return Array.from({length:Math.min(5, last.value)}, (_, i) => start+i)
})
watch(last, end => { if (pageNo.value > end) pageNo.value = end })
function turn(p: number) {
  pageNo.value = p
  window.scrollTo({ top: 0 })
}
</script>

<template>
  <div class="library">
    <section class="hero">
      <Wave />
      <div>
        <h1>{{ title }}</h1>
        <p><b>{{ papers.length.toLocaleString('en') }}</b> 篇论文 <i/> <b>{{ ready }}</b> 篇精读笔记</p>
      </div>
    </section>

    <div class="toolbar">
      <label class="control" :class="{chosen: year}">
        <CalendarDays />{{ year || '全部年份' }}<ChevronDown />
        <select v-model="year" aria-label="年份">
          <option value="">全部年份</option>
          <option v-for="y of years" :key="y" :value="String(y)">{{ y }}</option>
        </select>
      </label>
      <label class="control" :class="{chosen: track}">
        <Layers3 />{{ track === 'Unknown' ? '未注明' : track || '全部 Track' }}<ChevronDown />
        <select v-model="track" aria-label="发表轨道">
          <option value="">全部 Track</option>
          <option v-for="t of tracks" :key="t" :value="t">{{ t === 'Unknown' ? '未注明' : t }}</option>
        </select>
      </label>
      <button v-if="activeFilters" class="clear" @click="emit('clear')" title="重置筛选" aria-label="重置筛选">
        <RotateCcw/><span>重置</span>
      </button>
      <div class="spacer"/>
      <label class="control sort">
        <ArrowDownWideNarrow /><span>{{ order }}</span><ChevronDown/>
        <select v-model="order" aria-label="排序">
          <option>默认排序</option>
          <option>年份从新到旧</option>
          <option>年份从旧到新</option>
          <option>标题 A–Z</option>
        </select>
      </label>
      <div class="mode">
        <button v-for="view in ['list', 'grid']" :key="view" :aria-pressed="mode === view"
          :title="view === 'list' ? '列表视图' : '网格视图'" @click="mode = view">
          <component :is="view === 'list' ? List : LayoutGrid" />
        </button>
      </div>
    </div>

    <div v-if="visible.length" class="papers" :class="mode">
      <article v-for="p in visible" :key="p.url" class="paper">
        <Art :paper="p" />
        <div class="paper-main">
          <div class="meta">
            <span class="venue" :data-venue="p.conference">{{ p.conference }} {{ p.year }}</span>
            <i/><span>{{ p.category }}</span>
            <span v-if="p.status === 'completed'" class="noted"><BookOpenText/> 精读</span>
          </div>
          <h2><a :href="withBase(p.url)">{{ p.title }}</a></h2>
          <p class="authors">{{ p.authors.join(', ') || '作者待补充' }}</p>
          <p v-if="p.summary_source && p.status !== 'completed'" class="brief">{{ p.summary }}</p>
        </div>
        <button class="save" :aria-pressed="saved.has(p.url)" :title="saved.has(p.url) ? '取消收藏' : '收藏论文'"
          @click="emit('save', p.url)"><Bookmark /></button>
      </article>
    </div>
    <div v-else class="empty">
      <SearchX :size="34" />
      <h2>{{ title === '我的收藏' && !saved.size ? '还没有收藏论文' : '没有匹配的论文' }}</h2>
      <p>{{ title === '我的收藏' && !saved.size ? '点击论文旁的书签即可收藏。' : '试试其他关键词或放宽筛选条件。' }}</p>
      <button class="primary" @click="emit('clear')">查看全部论文</button>
    </div>
    <nav class="pagination" aria-label="分页" v-if="last > 1">
      <button :disabled="pageNo <= 1" @click="turn(pageNo-1)" title="上一页"><ChevronLeft /></button>
      <button v-for="n in pages" :key="n" :aria-current="n === pageNo ? 'page' : undefined" @click="turn(n)">{{ n }}</button>
      <template v-if="pages.at(-1) !== last">
        <span v-if="pages.at(-1)! < last-1">…</span>
        <button @click="turn(last)">{{ last }}</button>
      </template>
      <button :disabled="pageNo >= last" @click="turn(pageNo+1)" title="下一页"><ChevronRight /></button>
    </nav>
  </div>
</template>
