<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchCategories, fetchProducts } from '../api/cpm'
import CatalogFilters from '../components/CatalogFilters.vue'
import MedicineSummaryCard from '../components/MedicineSummaryCard.vue'
import PagerBar from '../components/PagerBar.vue'
import { categoryQuery, parseCategoryQuery } from '../utils/listQuery'
import { homePath, localeFromSegment, productPath } from '../utils/localePaths'
import { restoreScroll, saveScroll } from '../utils/scrollRestore'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))
const name = computed(() => (typeof route.params.name === 'string' ? route.params.name : ''))
const filters = computed(() => parseCategoryQuery(route.query))

const loading = ref(true)
const error = ref('')
const result = ref({ items: [], total: 0 })
const categoryRow = ref(null)

function titleOf(row) {
  if (!row) return name.value
  if (locale.value === 'en') return row.en || row.zh
  if (locale.value === 'sc') return row.sc || row.zh
  return row.zh
}

const heading = computed(() => titleOf(categoryRow.value))

function replaceFilters(next) {
  router.replace({ query: categoryQuery(next) })
}

async function loadCategories() {
  try {
    const data = await fetchCategories()
    categoryRow.value = data.items.find((row) => row.zh === name.value) || null
  } catch {
    categoryRow.value = null
  }
}

async function load() {
  if (!name.value) return
  loading.value = true
  error.value = ''
  try {
    result.value = await fetchProducts({
      page: filters.value.page,
      limit: filters.value.limit,
      photo: filters.value.photo,
      name: name.value,
    })
    restoreScroll(route.fullPath)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function openProduct(item) {
  saveScroll(route.fullPath)
  router.push({
    path: productPath(locale.value, item.pcmNo, item.packingNo || 1),
    query: { from: route.fullPath, category: name.value },
  })
}

onMounted(() => {
  loadCategories()
  load()
})

watch(
  () => [name.value, route.fullPath],
  () => {
    if (route.name !== 'category') return
    loadCategories()
    load()
  },
)
</script>

<template>
  <div>
    <button type="button" class="btn btn-link back-link ps-0 mb-3" @click="router.push(homePath(locale))">
      ← {{ ui.backToHome }}
    </button>

    <div class="page-hero mb-4">
      <h1 class="display-6 fw-bold mb-2">{{ heading }}</h1>
      <p v-if="categoryRow" class="text-secondary mb-0">{{ ui.categoryCount(categoryRow.count) }}</p>
    </div>

    <CatalogFilters
      class="mb-4"
      :ui="ui"
      :locale="locale"
      :photo="filters.photo"
      :show-dosage="false"
      @update:photo="replaceFilters({ ...filters, photo: $event, page: 1 })"
      @clear="replaceFilters({ photo: '', page: 1, limit: filters.limit })"
    />

    <div v-if="error" class="alert alert-danger d-flex justify-content-between align-items-center gap-3">
      <span>{{ error }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger" @click="load">{{ ui.retry }}</button>
    </div>
    <div v-if="loading" class="text-center py-5 text-secondary">{{ ui.loading }}</div>
    <template v-else>
      <p class="result-count">{{ ui.resultCount(result.total) }}</p>
      <p v-if="result.items.length === 0" class="text-secondary">{{ ui.emptyFilter }}</p>
      <div v-else class="product-grid">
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
    </template>
  </div>
</template>

<style scoped>
.result-count {
  margin: 0 0 0.85rem;
  color: var(--cpm-muted);
  font-weight: 600;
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
