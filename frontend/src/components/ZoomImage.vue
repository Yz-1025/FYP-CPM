<script setup>
import { ref } from 'vue'

defineProps({
  src: { type: String, required: true },
  alt: { type: String, default: '' },
  label: { type: String, default: 'Enlarge image' },
})

const emit = defineEmits(['open'])
const lens = ref(null)

function onMove(event) {
  const frame = event.currentTarget
  const rect = frame.getBoundingClientRect()
  if (!rect.width || !rect.height) return
  const size = 118
  const zoom = 2.5
  const x = Math.min(Math.max(event.clientX - rect.left, size / 2), rect.width - size / 2)
  const y = Math.min(Math.max(event.clientY - rect.top, size / 2), rect.height - size / 2)
  lens.value = {
    width: `${size}px`,
    height: `${size}px`,
    left: `${x - size / 2}px`,
    top: `${y - size / 2}px`,
    backgroundImage: `url("${event.currentTarget.dataset.src}")`,
    backgroundRepeat: 'no-repeat',
    backgroundSize: `${rect.width * zoom}px ${rect.height * zoom}px`,
    backgroundPosition: `${-(x * zoom - size / 2)}px ${-(y * zoom - size / 2)}px`,
  }
}

function onLeave() {
  lens.value = null
}
</script>

<template>
  <button
    type="button"
    class="zoom-frame"
    :data-src="src"
    :aria-label="label"
    @mousemove="onMove"
    @mouseleave="onLeave"
    @click="emit('open')"
  >
    <img :src="src" :alt="alt" />
    <span v-if="lens" class="lens" :style="lens" aria-hidden="true"></span>
  </button>
</template>

<style scoped>
.zoom-frame {
  position: relative;
  display: block;
  width: 100%;
  padding: 0;
  border: 0;
  background: #fff;
  cursor: zoom-in;
  border-radius: 0.7rem;
  overflow: hidden;
}
.zoom-frame img {
  display: block;
  width: 100%;
  height: auto;
}
.lens {
  position: absolute;
  border-radius: 50%;
  border: 3px solid #fff;
  box-shadow:
    0 10px 24px rgba(36, 48, 68, 0.28),
    0 0 0 1px rgba(93, 110, 174, 0.45);
  pointer-events: none;
}
</style>
