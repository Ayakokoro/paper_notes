<script setup lang="ts">
import { onMounted, ref } from 'vue'
const canvas = ref<HTMLCanvasElement>()
onMounted(() => {
  const ctx = canvas.value!.getContext('2d')!
  ctx.scale(2, 2)
  const gradient = ctx.createLinearGradient(0, 0, 760, 30)
  gradient.addColorStop(0, 'rgba(127,113,251,0)')
  gradient.addColorStop(.34, 'rgba(119,83,242,.58)')
  gradient.addColorStop(.66, 'rgba(77,83,226,.87)')
  gradient.addColorStop(1, 'rgba(63,157,249,.45)')
  ctx.strokeStyle = gradient
  function point(x: number, z: number) {
    const u = (x - 470) / 116, v = z * 3.4 - 1.3
    const h = (1.4 * Math.exp(-.7*u*u - .57*v*v)
      - .82 * Math.exp(-2*(u-1.14)**2 - .75*(v-.35)**2)
      + 1.24 * Math.exp(-.62*(u-2.28)**2 - 1.1*(v-.92)**2)
      + .56 * Math.cos(1.2*u + 1.1*v) * Math.exp(-.3*(u+1.8)**2))
    return [x + 100*z - 63, 80 + 72*z - h*57] as const
  }
  ctx.lineWidth = .85
  for (let j=0; j<=46; ++j) {
    ctx.beginPath()
    for (let i=0; i<=900; i+=2) ctx.lineTo(...point(i, j/46))
    ctx.stroke()
  }
  ctx.lineWidth = .5
  for (let i=0; i<=900; i+=9) {
    ctx.beginPath()
    for (let j=0; j<=46; ++j) ctx.lineTo(...point(i, j/46))
    ctx.stroke()
  }
})
</script>

<template>
  <canvas aria-hidden="true" width="1520" height="320" ref="canvas" />
</template>
