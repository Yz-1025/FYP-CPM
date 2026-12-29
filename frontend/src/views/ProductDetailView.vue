<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchProduct } from '../api/cpm'
import SourceLink from '../components/SourceLink.vue'
import ZoomImage from '../components/ZoomImage.vue'
import { noteBlocks, pickLocale, productTitle } from '../utils/display'
import { homePath, localeFromSegment, productPath } from '../utils/localePaths'
import { placeholderAlt, placeholderImage } from '../utils/placeholderImage'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))

const loading = ref(true)
const error = ref('')
const product = ref(null)
const preview = ref('')
const imageIndex = ref(0)

const packingNo = computed(() => Number(route.params.packingNo) || 1)
const packs = computed(() => product.value?.packings ?? [])
const selectedPack = computed(() => packs.value[packingNo.value - 1] || null)
const images = computed(() => {
  if (!product.value) return []
  if (selectedPack.value?.images?.length) return selectedPack.value.images
  return product.value.images || []
})
const title = computed(() => {
  if (!product.value) return ''
  const item = selectedPack.value
    ? { ...product.value, packings: [selectedPack.value] }
    : product.value
  return productTitle(item, locale.value)
})
const placeholderSrc = computed(() => placeholderImage(locale.value))
const placeholderLabel = computed(() => placeholderAlt(locale.value))
const currentImage = computed(() => images.value[imageIndex.value] || null)

function closePreview() {
  preview.value = ''
}

function onKeydown(event) {
  if (event.key === 'Escape') closePreview()
}

function goBack() {
  const from = typeof route.query.from === 'string' ? route.query.from : ''
  if (from.startsWith('/CPM/')) {
    router.push(from)
    return
  }
  const category = typeof route.query.category === 'string' ? route.query.category : ''
  if (category) {
    router.push({
      name: 'category',
      params: { langSegment: route.params.langSegment, name: category },
    })
    return
  }
  router.push(homePath(locale.value))
}

async function load() {
  closePreview()
  loading.value = true
  error.value = ''
  imageIndex.value = 0
  try {
    const full = await fetchProduct(route.params.pcmNo)
    const currentPacking = Number(route.params.packingNo)
    const packList = full?.packings ?? []
    const inRange = packList.length === 0 ? currentPacking === 1 : currentPacking >= 1 && currentPacking <= packList.length
    product.value = !full || !Number.isInteger(currentPacking) || !inRange ? null : full
  } catch (e) {
    product.value = null
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function fieldText(field) {
  if (!product.value) return ''
  return pickLocale(field, locale.value)
}

const noteParts = computed(() => {
  if (!product.value) return []
  const labels = ui.value.fields
  return [
    { label: labels.contraindications, field: product.value.contraindications },
    { label: labels.precautions, field: product.value.precautions },
    { label: labels.noteBody, field: product.value.notes },
    { label: labels.storage, field: product.value.storage },
  ]
})

const noteBlocksList = computed(() => noteBlocks(noteParts.value, locale.value))

function packingLabel(pack) {
  return pickLocale(pack.description, locale.value)
}

function choosePacking(index) {
  router.replace({
    path: productPath(locale.value, route.params.pcmNo, index + 1),
    query: { ...route.query },
  })
}

function sourceNote(field) {
  if (!field?.available) return ''
  if (field.source === 'mannings') return ui.value.manningsProvided
  if (field.source === 'hinsang') return ui.value.hinsangProvided
  if (field.source === 'nongs') return ui.value.nongsProvided
  if (field.source === 'hoitin') return ui.value.hoitinProvided
  if (field.source === 'hktv') return ui.value.hktvProvided
  if (field.source === 'other') return ui.value.otherBrandProvided
  return ''
}

function imageSource(img) {
  const source = img?.source || ''
  if (!source) return ''
  if (source === 'hinsang' || source.includes('hinsang.com')) return ui.value.hinsangProvided
  if (source === 'nongs' || source.includes('purapharm.com')) return ui.value.nongsProvided
  if (source === 'hoitin' || source.includes('hoitin2u.com')) return ui.value.hoitinProvided
  if (source === 'hktv' || source.includes('hktvmall.com')) return ui.value.hktvProvided
  if (source === 'other') return ui.value.otherBrandProvided
  if (source === 'mannings' || source.includes('mannings.com')) return ui.value.manningsProvided
  return ''
}

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
  load()
})
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
watch(() => [route.params.pcmNo, route.params.packingNo], load)
</script>

<template>
  <div>
    <button type="button" class="btn btn-link back-link ps-0 mb-3" @click="goBack">
      ← {{ route.query.category ? ui.backProducts : ui.backHome }}
    </button>

    <div v-if="loading" class="text-center py-5 text-secondary">{{ ui.loading }}</div>
    <div v-else-if="error" class="alert alert-danger d-flex justify-content-between align-items-center gap-3">
      <span>{{ error }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger" @click="load">{{ ui.retry }}</button>
    </div>
    <div v-else-if="!product" class="alert alert-warning">{{ ui.notFound }}</div>

    <template v-else>
      <div class="detail-layout">
        <div class="panel gallery-panel">
          <div class="p-3">
            <ZoomImage
              v-if="currentImage"
              :src="currentImage.url"
              :alt="title"
              :label="ui.zoomImage"
              @open="preview = currentImage.url"
            />
            <img v-else class="placeholder-cover" :src="placeholderSrc" :alt="placeholderLabel" />
            <div v-if="images.length > 1" class="thumbs">
              <button
                v-for="(img, idx) in images"
                :key="img.url + idx"
                type="button"
                class="thumb"
                :class="{ active: idx === imageIndex }"
                @click="imageIndex = idx"
              >
                <img :src="img.url" :alt="title" />
              </button>
            </div>
            <SourceLink
              v-if="currentImage && imageSource(currentImage)"
              :label="imageSource(currentImage)"
              :href="currentImage.sourceUrl || ''"
            />
          </div>
        </div>

        <div class="panel info-panel">
          <div class="p-4">
            <p class="reg-no">{{ product.pcmNo }}</p>
            <h1 class="product-title h2 mt-2">{{ title }}</h1>
            <dl class="detail-dl">
              <div>
                <dt>{{ ui.fields.dosageForm }}</dt>
                <dd>{{ fieldText(product.dosageForm) }}</dd>
              </div>
              <div>
                <dt>{{ ui.fields.trademark }}</dt>
                <dd>{{ fieldText(product.trademark) }}</dd>
              </div>
              <div>
                <dt>{{ ui.fields.regHolder }}</dt>
                <dd>{{ fieldText(product.regHolder) }}</dd>
              </div>
              <div>
                <dt>{{ ui.fields.packings }}</dt>
                <dd>
                  <div v-if="packs.length" class="pack-row">
                    <button
                      v-for="(pack, idx) in packs"
                      :key="pack.id || idx"
                      type="button"
                      class="pack-btn"
                      :class="{ active: idx + 1 === packingNo }"
                      @click="choosePacking(idx)"
                    >
                      {{ packingLabel(pack) }}
                    </button>
                  </div>
                  <span v-else>{{ ui.noData }}</span>
                </dd>
              </div>
            </dl>
          </div>
        </div>
      </div>

      <div class="panel mt-4">
        <div class="p-4">
          <h2 class="h5">{{ ui.fields.ingredients }}</h2>
          <p class="text-break">{{ fieldText(product.ingredients) }}</p>
          <h2 class="h5 mt-4">{{ ui.fields.efficacy }}</h2>
          <p class="text-break mb-1">{{ fieldText(product.efficacy) }}</p>
          <SourceLink :label="sourceNote(product.efficacy)" :href="product.efficacy.sourceUrl || ''" />
          <h2 class="h5 mt-4">{{ ui.fields.notes }}</h2>
          <template v-if="noteBlocksList.length">
            <div v-for="(block, index) in noteBlocksList" :key="index" class="notes-block">
              <div>{{ block.text }}</div>
              <SourceLink :label="sourceNote(block.field)" :href="block.field.sourceUrl || ''" />
            </div>
          </template>
          <p v-else>{{ ui.noData }}</p>
        </div>
      </div>
    </template>

    <div v-if="preview" class="lightbox" @click.self="closePreview">
      <button type="button" class="lightbox-close" :aria-label="ui.closeZoom" @click="closePreview">×</button>
      <img :src="preview" :alt="title" />
    </div>
  </div>
</template>

<style scoped>
.detail-layout {
  display: grid;
  gap: 1rem;
}
@media (min-width: 992px) {
  .detail-layout {
    grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
    align-items: start;
  }
}
.placeholder-cover {
  display: block;
  width: 100%;
  height: auto;
  border-radius: 0.7rem;
}
.thumbs {
  display: flex;
  gap: 0.5rem;
  overflow-x: auto;
  margin-top: 0.75rem;
}
.thumb {
  width: 4.2rem;
  height: 4.2rem;
  padding: 0.2rem;
  border: 1px solid var(--cpm-line);
  border-radius: 0.6rem;
  background: #fff;
}
.thumb.active {
  border-color: var(--cpm-green);
}
.thumb img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
.detail-dl {
  margin: 1.1rem 0 0;
}
.detail-dl div + div {
  margin-top: 0.85rem;
}
.detail-dl dt {
  color: var(--cpm-muted);
  font-weight: 600;
  font-size: 0.86rem;
}
.detail-dl dd {
  margin: 0.15rem 0 0;
}
.pack-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}
.pack-btn {
  border: 1px solid rgba(93, 110, 174, 0.28);
  background: #fff;
  color: var(--cpm-ink);
  border-radius: 999px;
  padding: 0.28rem 0.75rem;
}
.pack-btn.active {
  background: #5d6eae;
  border-color: transparent;
  color: #fff;
}
.notes-block + .notes-block {
  margin-top: 1rem;
}
.lightbox {
  position: fixed;
  inset: 0;
  z-index: 1080;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2.5rem 1.5rem;
  background: rgba(24, 28, 42, 0.82);
}
.lightbox img {
  max-width: min(920px, 100%);
  max-height: 88vh;
  border-radius: 0.8rem;
  background: #fff;
}
.lightbox-close {
  position: absolute;
  top: 1rem;
  right: 1rem;
  width: 2.4rem;
  height: 2.4rem;
  border: 0;
  border-radius: 999px;
  background: #fff;
  color: var(--cpm-ink);
  font-size: 1.6rem;
  line-height: 1;
}
</style>
