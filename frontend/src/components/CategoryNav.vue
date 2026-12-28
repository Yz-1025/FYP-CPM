<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchCategories } from '../api/cpm'
import { categoryLocation, localeFromSegment } from '../utils/localePaths'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))
const currentName = computed(() => (route.name === 'category' && typeof route.params.name === 'string' ? route.params.name : ''))

const root = ref(null)
const searchInput = ref(null)
const open = ref(false)
const query = ref('')
const loading = ref(false)
const error = ref('')
const items = ref([])

const filtered = computed(() => {
  const needle = query.value.trim().toLowerCase()
  if (!needle) return items.value
  return items.value.filter((row) => {
    return [row.zh, row.en, row.sc].some((text) => text && text.toLowerCase().includes(needle))
  })
})

function titleOf(row) {
  if (locale.value === 'en') return row.en || row.zh
  if (locale.value === 'sc') return row.sc || row.zh
  return row.zh
}

function subtitleOf(row) {
  const title = titleOf(row)
  if (locale.value === 'en') return row.zh && row.zh !== title ? row.zh : ''
  return row.en && row.en !== title ? row.en : ''
}

async function ensureLoaded() {
  if (items.value.length || loading.value) return
  loading.value = true
  error.value = ''
  try {
    const data = await fetchCategories()
    items.value = data.items || []
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

async function toggle() {
  open.value = !open.value
  if (open.value) {
    await ensureLoaded()
    searchInput.value?.focus()
  }
}

function choose(row) {
  open.value = false
  query.value = ''
  router.push(categoryLocation(locale.value, row.zh))
}

function onPointerDown(event) {
  if (!open.value) return
  if (root.value && !root.value.contains(event.target)) open.value = false
}

function onKeydown(event) {
  if (event.key === 'Escape') open.value = false
}

watch(
  () => route.fullPath,
  () => {
    open.value = false
  },
)

onMounted(() => {
  document.addEventListener('pointerdown', onPointerDown)
  document.addEventListener('keydown', onKeydown)
})
onUnmounted(() => {
  document.removeEventListener('pointerdown', onPointerDown)
  document.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <div ref="root" class="category-nav">
    <button
      type="button"
      class="btn btn-outline-primary cat-btn"
      :class="{ current: currentName }"
      :aria-expanded="open"
      @click="toggle"
    >
      {{ ui.navCategories }}
    </button>
    <div v-if="open" class="category-panel">
      <input
        ref="searchInput"
        v-model="query"
        type="search"
        class="form-control"
        :placeholder="ui.categorySearch"
        :aria-label="ui.categorySearch"
      />
      <p v-if="loading" class="panel-note">{{ ui.loading }}</p>
      <p v-else-if="error" class="panel-note">{{ error }}</p>
      <p v-else-if="filtered.length === 0" class="panel-note">{{ ui.categoryEmpty }}</p>
      <ul v-else class="category-list">
        <li v-for="row in filtered" :key="row.zh">
          <button type="button" class="category-item" :class="{ active: row.zh === currentName }" @click="choose(row)">
            <span class="item-text">
              <span class="item-title">{{ titleOf(row) }}</span>
              <span v-if="subtitleOf(row)" class="item-sub">{{ subtitleOf(row) }}</span>
            </span>
            <span class="item-count">{{ row.count }}</span>
          </button>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.category-nav {
  position: relative;
}
.cat-btn {
  border-radius: 999px;
  font-weight: 600;
}
.cat-btn.current {
  background: #eef0f8;
}
.category-panel {
  position: absolute;
  z-index: 30;
  top: calc(100% + 0.45rem);
  left: 0;
  width: min(22rem, calc(100vw - 2rem));
  padding: 0.7rem;
  background: #fff;
  border: 1px solid var(--cpm-line);
  border-radius: 1rem;
  box-shadow: var(--cpm-shadow);
}
.panel-note {
  margin: 0.75rem 0.2rem 0.3rem;
  color: var(--cpm-muted);
  font-size: 0.9rem;
}
.category-list {
  list-style: none;
  margin: 0.55rem 0 0;
  padding: 0;
  max-height: min(60vh, 26rem);
  overflow: auto;
}
.category-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  width: 100%;
  padding: 0.45rem 0.55rem;
  border: 0;
  border-radius: 0.7rem;
  background: transparent;
  color: var(--cpm-ink);
  text-align: left;
}
.category-item:hover,
.category-item.active {
  background: #eef0f8;
}
.item-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.item-title {
  font-weight: 600;
  line-height: 1.35;
}
.item-sub {
  color: var(--cpm-muted);
  font-size: 0.78rem;
  line-height: 1.3;
}
.item-count {
  margin-left: auto;
  color: var(--cpm-green-deep);
  font-size: 0.82rem;
  font-weight: 700;
}
</style>
