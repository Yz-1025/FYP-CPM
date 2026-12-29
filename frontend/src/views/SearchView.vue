<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchProducts, searchByImage } from '../api/cpm'
import MedicineSummaryCard from '../components/MedicineSummaryCard.vue'
import PagerBar from '../components/PagerBar.vue'
import { parseSearchQuery, searchQuery } from '../utils/listQuery'
import { localeFromSegment, productPath } from '../utils/localePaths'
import { addSearchHistory } from '../utils/searchHistory'
import { readPhotoSearch, restoreScroll, savePhotoSearch, saveScroll } from '../utils/scrollRestore'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))
const filters = computed(() => parseSearchQuery(route.query))

const loading = ref(false)
const error = ref('')
const result = ref({ items: [], total: 0 })
const photoText = ref('')
const photoInput = ref(null)
const readingPhoto = ref(false)

const searched = computed(() => Boolean(filters.value.q) || Boolean(photoText.value) || Boolean(error.value))

function applyPhotoState() {
  const stored = readPhotoSearch()
  if (!stored) {
    photoText.value = ''
    return
  }
  photoText.value = stored.text || ''
  if (stored.error) error.value = stored.error
}

async function load() {
  applyPhotoState()
  if (!filters.value.q) {
    result.value = { items: [], total: 0 }
    loading.value = false
    return
  }
  loading.value = true
  if (!readPhotoSearch()?.error) error.value = ''
  try {
    result.value = await fetchProducts({
      q: filters.value.q,
      page: filters.value.page,
      limit: filters.value.limit,
    })
    restoreScroll(route.fullPath)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function replaceFilters(next) {
  router.replace({ query: searchQuery(next) })
}

async function onPhoto(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file) return
  loading.value = true
  readingPhoto.value = true
  error.value = ''
  photoText.value = ''
  try {
    const data = await searchByImage(file)
    const q = (data.query || '').trim()
    photoText.value = data.text || ''
    savePhotoSearch({ text: data.text || '', query: q, error: data.text ? '' : ui.value.photoEmpty })
    if (q) addSearchHistory(q)
    replaceFilters({ q, page: 1, limit: filters.value.limit })
    if (!data.text) error.value = ui.value.photoEmpty
  } catch (e) {
    result.value = { items: [], total: 0 }
    error.value = e.message === 'Failed to read image' ? ui.value.photoFailed : e.message
  } finally {
    loading.value = false
    readingPhoto.value = false
  }
}

function openProduct(item) {
  saveScroll(route.fullPath)
  router.push({
    path: productPath(locale.value, item.pcmNo, item.packingNo || 1),
    query: { from: route.fullPath },
  })
}

onMounted(load)
watch(
  () => route.fullPath,
  () => {
    if (route.name !== 'search') return
    load()
  },
)
</script>

<template>
  <div>
    <div class="page-hero mb-4">
      <p class="kicker">Search</p>
      <h1 class="h2 fw-bold">
        {{ filters.q ? ui.searchResultsFor(filters.q) : ui.searchTitle }}
      </h1>
      <p class="text-secondary mb-3">{{ filters.q ? ui.resultCount(result.total) : ui.searchIdle }}</p>
      <div class="photo-row">
        <input
          ref="photoInput"
          type="file"
          accept="image/*"
          class="photo-input"
          @change="onPhoto"
        />
        <button type="button" class="btn btn-outline-primary" @click="photoInput?.click()">
          {{ readingPhoto ? ui.photoReading : ui.photoAction }}
        </button>
      </div>
      <p v-if="photoText" class="photo-text">
        <span>{{ ui.photoText }}</span>
        {{ photoText }}
      </p>
    </div>

    <div v-if="error" class="alert alert-danger d-flex justify-content-between align-items-center gap-3">
      <span>{{ error }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger" @click="load">{{ ui.retry }}</button>
    </div>
    <div v-if="loading" class="text-center py-5 text-secondary">
      {{ readingPhoto ? ui.photoReading : ui.loading }}
    </div>

    <div v-else-if="searched">
      <p v-if="filters.q && result.items.length === 0" class="text-secondary">{{ ui.searchEmptyHint }}</p>
      <div v-else-if="result.items.length" class="product-grid">
        <MedicineSummaryCard
          v-for="item in result.items"
          :key="item.cardKey || item.pcmNo"
          :item="item"
          :locale="locale"
          @select="openProduct"
        />
      </div>
      <PagerBar
        v-if="result.items.length"
        class="mt-4"
        :page="filters.page"
        :total="result.total"
        :limit="filters.limit"
        :ui="ui"
        @update:page="replaceFilters({ ...filters, page: $event })"
        @update:limit="replaceFilters({ ...filters, limit: $event, page: 1 })"
      />
    </div>
  </div>
</template>

<style scoped>
.photo-row {
  margin-top: 0.2rem;
}
.photo-input {
  display: none;
}
.photo-text {
  margin: 0.85rem 0 0;
  color: var(--cpm-muted);
  white-space: pre-wrap;
}
.photo-text span {
  display: block;
  font-weight: 600;
  color: var(--cpm-ink);
}
.product-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.9rem;
}
@media (min-width: 992px) {
  .product-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
@media (min-width: 1200px) {
  .product-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}
</style>
