<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchFacets, fetchProducts } from '../api/cpm'
import MedicineSummaryCard from '../components/MedicineSummaryCard.vue'
import { localeFromSegment, productPath } from '../utils/localePaths'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))

const page = ref(1)
const limit = ref(60)
const pageLimit = computed(() => (limit.value === 0 ? 20000 : limit.value))
const loading = ref(true)
const error = ref('')
const result = ref({ items: [], total: 0 })
const facets = ref({ total: 0, withPhoto: 0, withoutPhoto: 0, forms: [] })
const dosage = ref('')
const photo = ref('')

function dosageLabel(row) {
  if (locale.value === 'en') return row.en || row.zh
  if (locale.value === 'sc') return row.sc || row.zh
  return row.zh
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    result.value = await fetchProducts({
      page: page.value,
      limit: pageLimit.value,
      dosage: dosage.value,
      photo: photo.value,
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

function chooseDosage(value) {
  dosage.value = value
  applyFilter()
}

function openProduct(item) {
  router.push(productPath(locale.value, item.pcmNo, item.packingNo || 1))
}

onMounted(async () => {
  try {
    facets.value = await fetchFacets()
  } catch (e) {
    error.value = e.message
  }
  load()
})
watch(page, load)
</script>

<template>
  <div>
    <div class="page-hero mb-4">
      <p class="kicker">Hong Kong CPM</p>
      <h1 class="display-6 fw-bold mb-2">{{ ui.homeTitle }}</h1>
      <p class="lead text-secondary mb-0">{{ ui.homeLead }}</p>
    </div>

    <section class="filter-bar mb-4">
      <div class="row g-3">
        <div class="col-12">
          <div class="form-label">{{ ui.colDosage }}</div>
          <div class="dosage-options" role="listbox" :aria-label="ui.colDosage">
            <button
              type="button"
              class="dosage-option"
              :class="{ active: dosage === '' }"
              @click="chooseDosage('')"
            >
              {{ ui.allDosage }}
            </button>
            <button
              v-for="row in facets.forms"
              :key="row.zh"
              type="button"
              class="dosage-option"
              :class="{ active: dosage === row.zh }"
              @click="chooseDosage(row.zh)"
            >
              {{ dosageLabel(row) }}
            </button>
          </div>
        </div>
        <div class="col-md-4">
          <label class="form-label" for="photo-filter">{{ ui.colPhoto }}</label>
          <select id="photo-filter" v-model="photo" class="form-select" @change="applyFilter">
            <option value="">{{ ui.allDosage }}</option>
            <option value="yes">{{ ui.colWithPhoto }}</option>
            <option value="no">{{ ui.colWithoutPhoto }}</option>
          </select>
        </div>
      </div>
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
.dosage-options {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  max-height: 11.5rem;
  overflow: auto;
  padding-right: 0.2rem;
}
.dosage-option {
  border: 1px solid rgba(93, 110, 174, 0.22);
  background: #fff;
  color: var(--cpm-ink);
  border-radius: 999px;
  padding: 0.28rem 0.78rem;
  font-size: 0.9rem;
  transition: transform 0.18s ease, background 0.18s ease, color 0.18s ease;
}
.dosage-option:hover {
  transform: translateY(-1px);
  border-color: #8b97c4;
}
.dosage-option.active {
  background: #5d6eae;
  border-color: transparent;
  color: #fff;
  box-shadow: none;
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
