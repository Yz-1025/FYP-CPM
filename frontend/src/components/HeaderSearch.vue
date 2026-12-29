<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchSuggest, searchByImage } from '../api/cpm'
import { pickLocale } from '../utils/display'
import { localeFromSegment, searchPath } from '../utils/localePaths'
import {
  addSearchHistory,
  clearSearchHistory,
  readSearchHistory,
  removeSearchHistory,
} from '../utils/searchHistory'
import { clearPhotoSearch, savePhotoSearch } from '../utils/scrollRestore'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))

const root = ref(null)
const photoInput = ref(null)
const query = ref('')
const open = ref(false)
const history = ref([])
const suggestions = ref([])
const readingPhoto = ref(false)
let suggestTimer = 0
let suggestSeq = 0

const showHistory = computed(() => open.value && !query.value.trim() && history.value.length > 0)
const showSuggest = computed(() => open.value && query.value.trim() && suggestions.value.length > 0)

function refreshHistory() {
  history.value = readSearchHistory()
}

function suggestionLabel(item) {
  const name = pickLocale(
    { available: Boolean(item.name?.zh || item.name?.en || item.name?.sc), ...item.name },
    locale.value,
  )
  return name && name !== ui.value.noData ? name : item.pcmNo
}

function goSearch(keyword) {
  const q = String(keyword || '').trim()
  if (!q) return
  addSearchHistory(q)
  clearPhotoSearch()
  refreshHistory()
  open.value = false
  query.value = q
  router.push({ path: searchPath(locale.value), query: { q } })
}

function onSubmit() {
  goSearch(query.value)
}

function chooseHistory(item) {
  goSearch(item)
}

function chooseSuggestion(item) {
  goSearch(suggestionLabel(item))
}

function deleteHistory(item) {
  history.value = removeSearchHistory(item)
}

function clearHistory() {
  history.value = clearSearchHistory()
}

async function loadSuggestions(value) {
  const seq = ++suggestSeq
  try {
    const data = await fetchSuggest(value)
    if (seq !== suggestSeq) return
    suggestions.value = data.items || []
  } catch {
    if (seq !== suggestSeq) return
    suggestions.value = []
  }
}

function onFocus() {
  refreshHistory()
  open.value = true
}

async function onPhoto(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file) return
  readingPhoto.value = true
  try {
    const data = await searchByImage(file)
    const q = (data.query || '').trim()
    savePhotoSearch({ text: data.text || '', query: q, error: data.text ? '' : ui.value.photoEmpty })
    if (q) addSearchHistory(q)
    open.value = false
    router.push({ path: searchPath(locale.value), query: q ? { q } : {} })
  } catch (e) {
    savePhotoSearch({
      text: '',
      query: '',
      error: e.message === 'Failed to read image' ? ui.value.photoFailed : e.message,
    })
    router.push({ path: searchPath(locale.value) })
  } finally {
    readingPhoto.value = false
  }
}

function onPointerDown(event) {
  if (!open.value) return
  if (root.value && !root.value.contains(event.target)) open.value = false
}

function onKeydown(event) {
  if (event.key === 'Escape') open.value = false
}

watch(query, (value) => {
  window.clearTimeout(suggestTimer)
  const needle = value.trim()
  if (!needle) {
    suggestions.value = []
    return
  }
  suggestTimer = window.setTimeout(() => loadSuggestions(needle), 200)
})

watch(
  () => route.query.q,
  (value) => {
    if (route.name === 'search' && typeof value === 'string') query.value = value
  },
  { immediate: true },
)

onMounted(() => {
  refreshHistory()
  document.addEventListener('pointerdown', onPointerDown)
  document.addEventListener('keydown', onKeydown)
})
onUnmounted(() => {
  window.clearTimeout(suggestTimer)
  document.removeEventListener('pointerdown', onPointerDown)
  document.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <div ref="root" class="header-search">
    <form class="search-form" @submit.prevent="onSubmit">
      <i class="bi bi-search search-icon" aria-hidden="true" />
      <input
        v-model="query"
        type="search"
        class="search-input"
        :placeholder="ui.searchPlaceholder"
        :aria-label="ui.searchAction"
        autocomplete="off"
        @focus="onFocus"
      />
      <button type="submit" class="search-submit">{{ ui.searchAction }}</button>
    </form>
    <input
      ref="photoInput"
      type="file"
      accept="image/*"
      class="photo-input"
      @change="onPhoto"
    />
    <button
      type="button"
      class="photo-btn"
      :disabled="readingPhoto"
      :aria-label="ui.photoAction"
      @click="photoInput?.click()"
    >
      <i class="bi bi-camera" aria-hidden="true" />
      <span class="photo-label">{{ readingPhoto ? ui.photoReading : ui.photoAction }}</span>
    </button>

    <div v-if="showHistory" class="search-panel">
      <p class="panel-title">{{ ui.recentSearches }}</p>
      <ul class="panel-list">
        <li v-for="item in history" :key="item">
          <button type="button" class="panel-item" @click="chooseHistory(item)">{{ item }}</button>
          <button
            type="button"
            class="panel-remove"
            :aria-label="`${ui.removeHistory} ${item}`"
            @click="deleteHistory(item)"
          >
            ×
          </button>
        </li>
      </ul>
      <button type="button" class="panel-clear" @click="clearHistory">{{ ui.clearHistory }}</button>
    </div>

    <div v-else-if="showSuggest" class="search-panel">
      <ul class="panel-list">
        <li v-for="item in suggestions" :key="item.pcmNo">
          <button type="button" class="panel-item suggest-item" @click="chooseSuggestion(item)">
            <span>{{ suggestionLabel(item) }}</span>
            <span class="suggest-no">{{ item.pcmNo }}</span>
          </button>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.header-search {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex: 1 1 18rem;
  min-width: min(100%, 16rem);
}
.search-form {
  position: relative;
  display: flex;
  flex: 1;
  min-width: 0;
}
.search-icon {
  position: absolute;
  left: 0.85rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--cpm-muted);
}
.search-input {
  width: 100%;
  border: 1px solid var(--cpm-line);
  border-radius: 999px 0 0 999px;
  padding: 0.55rem 0.9rem 0.55rem 2.2rem;
  background: #fff;
  color: var(--cpm-ink);
}
.search-submit {
  border: 1px solid var(--cpm-green);
  border-left: 0;
  border-radius: 0 999px 999px 0;
  background: var(--cpm-green);
  color: #fff;
  padding: 0 1rem;
  font-weight: 600;
  white-space: nowrap;
}
.photo-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  border: 1px solid rgba(93, 110, 174, 0.4);
  background: #fff;
  color: var(--cpm-green);
  border-radius: 999px;
  padding: 0.5rem 0.8rem;
  font-weight: 600;
  white-space: nowrap;
}
.photo-input {
  display: none;
}
.search-panel {
  position: absolute;
  z-index: 40;
  top: calc(100% + 0.4rem);
  left: 0;
  right: 0;
  padding: 0.7rem;
  background: #fff;
  border: 1px solid var(--cpm-line);
  border-radius: 1rem;
  box-shadow: var(--cpm-shadow);
}
.panel-title {
  margin: 0 0.35rem 0.4rem;
  color: var(--cpm-muted);
  font-size: 0.82rem;
  font-weight: 700;
}
.panel-list {
  list-style: none;
  margin: 0;
  padding: 0;
}
.panel-list li {
  display: flex;
  align-items: center;
  gap: 0.35rem;
}
.panel-item {
  flex: 1;
  border: 0;
  background: transparent;
  text-align: left;
  padding: 0.45rem 0.5rem;
  border-radius: 0.65rem;
  color: var(--cpm-ink);
}
.panel-item:hover {
  background: #eef0f8;
}
.suggest-item {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
}
.suggest-no {
  color: var(--cpm-muted);
  font-size: 0.82rem;
}
.panel-remove,
.panel-clear {
  border: 0;
  background: transparent;
  color: var(--cpm-muted);
}
.panel-remove {
  width: 1.8rem;
  height: 1.8rem;
  border-radius: 999px;
  font-size: 1.1rem;
}
.panel-clear {
  margin-top: 0.35rem;
  padding: 0.3rem 0.5rem;
  font-size: 0.86rem;
  color: var(--cpm-green);
  font-weight: 600;
}
@media (max-width: 767px) {
  .photo-label {
    display: none;
  }
  .photo-btn {
    padding-inline: 0.7rem;
  }
}
</style>
