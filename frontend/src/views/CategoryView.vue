<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchCategories, fetchProducts } from '../api/cpm'
import MedicineSummaryCard from '../components/MedicineSummaryCard.vue'
import { homePath, localeFromSegment } from '../utils/localePaths'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))
const name = computed(() => (typeof route.params.name === 'string' ? route.params.name : ''))

const page = ref(1)
const limit = ref(60)
const pageLimit = computed(() => (limit.value === 0 ? 20000 : limit.value))
const loading = ref(true)
const error = ref('')
const result = ref({ items: [], total: 0 })
const photo = ref('')
const categoryRow = ref(null)

function titleOf(row) {
  if (!row) return name.value
  if (locale.value === 'en') return row.en || row.zh
  if (locale.value === 'sc') return row.sc || row.zh
  return row.zh
}

const heading = computed(() => titleOf(categoryRow.value))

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
      page: page.value,
      limit: pageLimit.value,
      photo: photo.value,
      name: name.value,
    })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function applyFilter() {
  if (page.value !== 1) {
    page.value = 1
    return
  }
  load()
}

function openProduct(item) {
  router.push({
    name: 'product',
    params: {
      langSegment: route.params.langSegment,
      pcmNo: item.pcmNo,
      packingNo: String(item.packingNo || 1),
    },
    query: { category: name.value },
  })
}

onMounted(() => {
  loadCategories()
  load()
})

watch(name, () => {
  photo.value = ''
  categoryRow.value = null
  loadCategories()
  if (page.value !== 1) page.value = 1
  else load()
})

watch(page, () => {
  if (name.value) load()
})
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

    <section class="filter-bar mb-4">
      <label class="form-label" for="photo-filter">{{ ui.colPhoto }}</label>
      <select id="photo-filter" v-model="photo" class="form-select photo-select" @change="applyFilter">
        <option value="">{{ ui.allDosage }}</option>
        <option value="yes">{{ ui.colWithPhoto }}</option>
        <option value="no">{{ ui.colWithoutPhoto }}</option>
      </select>
    </section>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="loading" class="text-center py-5 text-secondary">{{ ui.loading }}</div>
    <p v-else-if="result.items.length === 0" class="text-secondary">{{ ui.emptyFilter }}</p>

    <div v-else class="row g-3">
      <div v-for="item in result.items" :key="item.cardKey || item.pcmNo" class="col-12 col-md-6 d-flex">
        <MedicineSummaryCard :item="item" :locale="locale" @select="openProduct" />
      </div>
    </div>

    <nav v-if="!loading && result.items.length" class="pager mt-4" aria-label="Pagination">
      <button type="button" class="btn btn-outline-primary" :disabled="page <= 1" @click="page--">
        {{ ui.pagerPrev }}
      </button>
      <span class="text-secondary small">{{ ui.pagerInfo(page, result.total) }}</span>
      <button
        type="button"
        class="btn btn-outline-primary"
        :disabled="page * pageLimit >= result.total"
        @click="page++"
      >
        {{ ui.pagerNext }}
      </button>
      <label class="page-size" for="page-size">
        <span>{{ ui.pageSize }}</span>
        <select id="page-size" v-model.number="limit" class="form-select form-select-sm" @change="applyFilter">
          <option :value="60">60</option>
          <option :value="100">100</option>
          <option :value="200">200</option>
          <option :value="0">{{ ui.allDosage }}</option>
        </select>
      </label>
    </nav>
  </div>
</template>

<style scoped>
.filter-bar {
  padding: 1.1rem 1.25rem 1.2rem;
}
.photo-select {
  max-width: 16rem;
}
.pager {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 0.75rem 1rem;
}
.page-size {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  margin: 0;
  color: var(--cpm-muted);
  font-size: 0.9rem;
}
.page-size select {
  width: auto;
}
</style>
