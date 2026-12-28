<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchProduct } from '../api/cpm'
import SourceLink from '../components/SourceLink.vue'
import ZoomImage from '../components/ZoomImage.vue'
import { noteBlocks, pickLocale, productTitle } from '../utils/display'
import { categoryLocation, homePath, localeFromSegment } from '../utils/localePaths'
import { placeholderAlt, placeholderImage } from '../utils/placeholderImage'
import { uiCopy } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const ui = computed(() => uiCopy(locale.value))

const loading = ref(true)
const product = ref(null)
const preview = ref('')
const title = computed(() => (product.value ? productTitle(product.value, locale.value) : ''))
const placeholderSrc = computed(() => placeholderImage(locale.value))
const placeholderLabel = computed(() => placeholderAlt(locale.value))

function closePreview() {
  preview.value = ''
}

function onKeydown(event) {
  if (event.key === 'Escape') closePreview()
}

function goBack() {
  const category = typeof route.query.category === 'string' ? route.query.category : ''
  if (category) {
    router.push(categoryLocation(locale.value, category))
    return
  }
  router.push(homePath(locale.value))
}

async function load() {
  closePreview()
  loading.value = true
  const full = await fetchProduct(route.params.pcmNo)
  const packingNo = Number(route.params.packingNo)
  const packs = full?.packings ?? []
  const inRange = packs.length === 0 ? packingNo === 1 : packingNo >= 1 && packingNo <= packs.length
  if (!full || !Number.isInteger(packingNo) || !inRange) {
    product.value = null
  } else {
    const selected = packs[packingNo - 1]
    product.value = packs.length
      ? { ...full, packings: [selected], images: selected.images ?? full.images, packingNo }
      : { ...full, packingNo }
  }
  loading.value = false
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

function packingsList() {
  if (!product.value?.packings?.length) return []
  return product.value.packings.map((p) => pickLocale(p.description, locale.value))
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
    <div v-else-if="!product" class="alert alert-warning">{{ ui.notFound }}</div>

    <template v-else>
      <div class="panel mb-4">
        <div class="p-4">
          <p class="reg-no">{{ product.pcmNo }}</p>
          <h1 class="product-title h2 mb-0 mt-2">{{ title }}</h1>
        </div>
      </div>

      <div class="row g-4">
        <div class="col-lg-8">
          <div class="panel">
            <div class="card-body">
              <dl class="row detail-dl mb-0">
                <dt class="col-sm-4">{{ ui.fields.pcmNo }}</dt>
                <dd class="col-sm-8">{{ product.pcmNo }}</dd>

                <dt class="col-sm-4">{{ ui.fields.name }}</dt>
                <dd class="col-sm-8">{{ title }}</dd>

                <dt class="col-sm-4">{{ ui.fields.dosageForm }}</dt>
                <dd class="col-sm-8">{{ fieldText(product.dosageForm) }}</dd>

                <dt class="col-sm-4">{{ ui.fields.ingredients }}</dt>
                <dd class="col-sm-8 text-break">{{ fieldText(product.ingredients) }}</dd>

                <dt class="col-sm-4">{{ ui.fields.trademark }}</dt>
                <dd class="col-sm-8">{{ fieldText(product.trademark) }}</dd>

                <dt class="col-sm-4">{{ ui.fields.regHolder }}</dt>
                <dd class="col-sm-8">{{ fieldText(product.regHolder) }}</dd>

                <dt class="col-sm-4">{{ ui.fields.packings }}</dt>
                <dd class="col-sm-8">
                  <ul v-if="packingsList().length" class="mb-0 ps-3">
                    <li v-for="(line, idx) in packingsList()" :key="idx">{{ line }}</li>
                  </ul>
                  <span v-else class="text-muted">{{ ui.noData }}</span>
                </dd>

                <dt class="col-sm-4">{{ ui.fields.efficacy }}</dt>
                <dd class="col-sm-8 text-break">
                  <div>{{ fieldText(product.efficacy) }}</div>
                  <SourceLink :label="sourceNote(product.efficacy)" :href="product.efficacy.sourceUrl || ''" />
                </dd>

                <dt class="col-sm-4">{{ ui.fields.notes }}</dt>
                <dd class="col-sm-8 text-break">
                  <template v-if="noteBlocksList.length">
                    <div v-for="(block, index) in noteBlocksList" :key="index" class="notes-block">
                      <div>{{ block.text }}</div>
                      <SourceLink :label="sourceNote(block.field)" :href="block.field.sourceUrl || ''" />
                    </div>
                  </template>
                  <div v-else>{{ ui.noData }}</div>
                </dd>
              </dl>
            </div>
          </div>
        </div>

        <div class="col-lg-4">
          <div class="panel h-100">
            <div class="px-3 pt-3 fw-semibold">{{ ui.fields.images }}</div>
            <div class="card-body">
              <div v-if="product.images?.length" class="vstack gap-3">
                <figure v-for="(img, idx) in product.images" :key="idx" class="mb-0">
                  <ZoomImage :src="img.url" :alt="title" :label="ui.zoomImage" @open="preview = img.url" />
                  <figcaption v-if="imageSource(img)">
                    <SourceLink :label="imageSource(img)" :href="img.sourceUrl || ''" />
                  </figcaption>
                </figure>
              </div>
              <img v-else class="placeholder-cover" :src="placeholderSrc" :alt="placeholderLabel" />
            </div>
          </div>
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
.detail-dl dt {
  color: var(--cpm-muted);
  font-weight: 600;
}
.detail-dl dd {
  margin-bottom: 0.75rem;
}
.notes-block + .notes-block {
  margin-top: 1rem;
}
.placeholder-cover {
  display: block;
  width: 100%;
  height: auto;
  border-radius: 0.7rem;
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
