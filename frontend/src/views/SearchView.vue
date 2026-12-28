<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchProducts, searchByImage } from '../api/cpm'
import MedicineSummaryCard from '../components/MedicineSummaryCard.vue'
import { localeFromSegment, productPath } from '../utils/localePaths'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))

const query = ref('')
const page = ref(1)
const limit = ref(60)
const pageLimit = computed(() => (limit.value === 0 ? 20000 : limit.value))
const loading = ref(false)
const error = ref('')
const result = ref({ items: [], total: 0 })
const searched = ref(false)
const photoText = ref('')
const photoInput = ref(null)
const readingPhoto = ref(false)

async function load() {
  if (!query.value.trim()) return
  loading.value = true
  error.value = ''
  searched.value = true
  try {
    result.value = await fetchProducts({ q: query.value.trim(), page: page.value, limit: pageLimit.value })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function onSearch() {
  photoText.value = ''
  page.value = 1
  load()
}

async function onPhoto(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file) return
  loading.value = true
  readingPhoto.value = true
  error.value = ''
  searched.value = true
  photoText.value = ''
  try {
    const data = await searchByImage(file)
    photoText.value = data.text || ''
    query.value = data.query || ''
    result.value = data
    if (!data.text) error.value = ui.value.photoEmpty
  } catch (e) {
    result.value = { items: [], total: 0 }
    error.value = e.message === 'Failed to read image' ? ui.value.photoFailed : e.message
  } finally {
    loading.value = false
    readingPhoto.value = false
  }
}

function chooseLimit() {
  page.value = 1
  load()
}

function openProduct(item) {
  router.push(productPath(locale.value, item.pcmNo, item.packingNo || 1))
}
</script>

<template>
  <div>
    <div class="page-hero mb-4">
      <p class="kicker">Search</p>
      <h1 class="h2 fw-bold">{{ ui.searchTitle }}</h1>
      <p class="text-secondary mb-3">{{ ui.searchLead }}</p>
      <form class="row g-2" @submit.prevent="onSearch">
        <div class="col-md-9">
          <input
            v-model="query"
            type="search"
            class="form-control form-control-lg"
            :placeholder="ui.searchPlaceholder"
          />
        </div>
        <div class="col-md-3">
          <button type="submit" class="btn btn-primary btn-lg w-100">
            {{ ui.searchAction }}
          </button>
        </div>
      </form>
      <div class="photo-row">
        <input
          ref="photoInput"
          type="file"
          accept="image/*"
          class="photo-input"
          @change="onPhoto"
        />
        <button type="button" class="btn btn-outline-primary" @click="photoInput?.click()">
          {{ ui.photoAction }}
        </button>
      </div>
      <p v-if="photoText" class="photo-text">
        <span>{{ ui.photoText }}</span>
        {{ photoText }}
      </p>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="loading" class="text-center py-5 text-secondary">
      {{ readingPhoto ? ui.photoReading : ui.loading }}
    </div>

    <div v-else-if="searched">
      <p v-if="result.items.length === 0" class="text-secondary">{{ ui.notFound }}</p>
      <div v-else class="row g-3">
        <div v-for="item in result.items" :key="item.cardKey || item.pcmNo" class="col-12 col-md-6 d-flex">
          <MedicineSummaryCard :item="item" :locale="locale" @select="openProduct" />
        </div>
      </div>
      <nav v-if="result.items.length" class="pager mt-4" aria-label="Pagination">
        <button
          type="button"
          class="btn btn-outline-primary"
          :disabled="page <= 1"
          @click="page--; load()"
        >
          {{ ui.pagerPrev }}
        </button>
        <span class="text-secondary small">{{ ui.pagerInfo(page, result.total) }}</span>
        <button
          type="button"
          class="btn btn-outline-primary"
          :disabled="page * pageLimit >= result.total"
          @click="page++; load()"
        >
          {{ ui.pagerNext }}
        </button>
        <label class="page-size" for="search-page-size">
          <span>{{ ui.pageSize }}</span>
          <select id="search-page-size" v-model.number="limit" class="form-select form-select-sm" @change="chooseLimit">
            <option :value="60">60</option>
            <option :value="100">100</option>
            <option :value="200">200</option>
            <option :value="0">{{ ui.allDosage }}</option>
          </select>
        </label>
      </nav>
    </div>
  </div>
</template>

<style scoped>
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
.photo-row {
  margin-top: 0.85rem;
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
</style>
