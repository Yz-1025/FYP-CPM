<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchFacets, fetchProducts } from '../api/cpm'
import CatalogFilters from '../components/CatalogFilters.vue'
import MedicineSummaryCard from '../components/MedicineSummaryCard.vue'
import PagerBar from '../components/PagerBar.vue'
import { homeQuery, parseHomeQuery } from '../utils/listQuery'
import { localeFromSegment, productPath } from '../utils/localePaths'
import { restoreScroll, saveScroll } from '../utils/scrollRestore'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))
const filters = computed(() => parseHomeQuery(route.query))

const loading = ref(true)
const error = ref('')
const result = ref({ items: [], total: 0 })
const facets = ref({ total: 0, withPhoto: 0, withoutPhoto: 0, forms: [] })

function replaceFilters(next) {
  router.replace({ query: homeQuery(next) })
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    result.value = await fetchProducts({
      page: filters.value.page,
      limit: filters.value.limit,
      dosage: filters.value.dosage,
      photo: filters.value.photo,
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
    query: { from: route.fullPath },
  })
}

onMounted(async () => {
  try {
    facets.value = await fetchFacets()
  } catch (e) {
    error.value = e.message
  }
  load()
})

watch(
  () => route.fullPath,
  () => {
    if (route.name === 'home') load()
  },
)
</script>

<template>
  <div>
    <div class="page-hero mb-4">
      <p class="kicker">Hong Kong CPM</p>
      <h1 class="display-6 fw-bold mb-2">{{ ui.homeTitle }}</h1>
      <p class="lead text-secondary mb-0">{{ ui.homeLead }}</p>
    </div>

    <CatalogFilters
      class="mb-4"
      :ui="ui"
      :locale="locale"
      :forms="facets.forms"
      :dosage="filters.dosage"
      :photo="filters.photo"
      @update:dosage="replaceFilters({ ...filters, dosage: $event, page: 1 })"
      @update:photo="replaceFilters({ ...filters, photo: $event, page: 1 })"
      @clear="replaceFilters({ dosage: '', photo: '', page: 1, limit: filters.limit })"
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
