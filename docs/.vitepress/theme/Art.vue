<script setup lang="ts">
import type { Paper } from '../../papers.data'
import { computed } from 'vue'
import { withBase } from 'vitepress'
const props = defineProps<{ paper: Paper }>()
// Wireframe illustrations keep uncatalogued covers distinct from paper figures.
const theme = computed(() => {
  const key = [...props.paper.title].reduce((a, b) => (a * 31 + b.charCodeAt(0)) % 9973, 0)
  return { hue: [237, 254, 201, 173, 222, 345, 32, 275][key % 8], key }
})
</script>

<template>
  <div class="art" :style="{ '--hue': theme.hue }">
    <img v-if="paper.teaser" :src="withBase(paper.teaser)" :style="{objectPosition: paper.position || 'center'}" alt="" loading="lazy" />
    <svg v-else viewBox="0 0 180 108" fill="none" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <g transform="translate(90 54)" stroke="currentColor" stroke-width=".75">
        <ellipse v-for="i in 38" :key="i"
          :rx="42 + theme.key%12" :ry="14 + theme.key%14"
          :cx="13 * Math.sin(i * .065)" :cy="19 * Math.cos(i * .09)"
          :transform="'rotate(' + (theme.key%90 + (theme.key%5+1)*i*1.1) + ')'"/>
      </g>
    </svg>
  </div>
</template>
