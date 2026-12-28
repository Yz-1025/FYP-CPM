<script setup>
import { computed } from 'vue'
import { uiCopy } from '../utils/uiCopy'

const props = defineProps({
  locale: { type: String, required: true },
})

const ui = computed(() => uiCopy(props.locale))
</script>

<template>
  <footer class="app-footer mt-auto">
    <div class="container py-4">
      <h2 class="footer-title">{{ ui.footer.warm }}</h2>
      <p class="footer-copy mb-0">{{ ui.footer.disclaimer }}</p>
    </div>
  </footer>
</template>

<style scoped>
.app-footer {
  border-top: 1px solid var(--cpm-line);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.2), rgba(236, 237, 244, 0.9));
}
.footer-title {
  margin-bottom: 0.35rem;
  font-size: 0.95rem;
  color: var(--cpm-cinnabar);
}
.footer-copy {
  max-width: 68rem;
  color: var(--cpm-muted);
  font-size: 0.86rem;
  line-height: 1.7;
}
</style>
