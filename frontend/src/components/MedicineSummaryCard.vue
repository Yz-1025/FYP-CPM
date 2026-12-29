<script setup>
import { computed, ref, watch } from 'vue'
import SourceLink from './SourceLink.vue'
import { pickLocale, productTitle } from '../utils/display'
import { placeholderAlt, placeholderImage } from '../utils/placeholderImage'
import { uiCopy } from '../utils/uiCopy'

const props = defineProps({
  item: { type: Object, required: true },
  locale: { type: String, required: true },
})

const emit = defineEmits(['select'])

const ui = computed(() => uiCopy(props.locale))

const imageIndex = ref(0)
const imageUrl = computed(() => props.item.images?.[imageIndex.value]?.url ?? null)
const placeholderSrc = computed(() => placeholderImage(props.locale))
const placeholderLabel = computed(() => placeholderAlt(props.locale))
const title = computed(() => productTitle(props.item, props.locale))
watch(
  () => props.item,
  () => {
    imageIndex.value = 0
  },
)
function onImageError() {
  imageIndex.value += 1
}
const imageCredit = computed(() => {
  const image = props.item.images?.[imageIndex.value]
  const source = image?.source || ''
  if (!source) return { label: '', href: '' }
  let label = ''
  if (source === 'hinsang' || source.includes('hinsang.com')) label = ui.value.hinsangProvided
  else if (source === 'nongs' || source.includes('purapharm.com')) label = ui.value.nongsProvided
  else if (source === 'hoitin' || source.includes('hoitin2u.com')) label = ui.value.hoitinProvided
  else if (source === 'hktv' || source.includes('hktvmall.com')) label = ui.value.hktvProvided
  else if (source === 'other') label = ui.value.otherBrandProvided
  else if (source === 'mannings' || source.includes('mannings.com')) label = ui.value.manningsProvided
  return { label, href: image?.sourceUrl || '' }
})

function packingsText() {
  const packs = props.item.packings
  if (!packs?.length) return ui.value.noData
  return packs.map((p) => pickLocale(p.description, props.locale)).join('；')
}

function fieldText(field) {
  return pickLocale(field, props.locale)
}
</script>

<template>
  <article class="medicine-card" @click="emit('select', item)">
    <div class="image-wrap">
      <img v-if="imageUrl" :src="imageUrl" :alt="title" @error="onImageError" />
      <img v-else class="placeholder-cover" :src="placeholderSrc" :alt="placeholderLabel" />
    </div>
    <div class="card-body">
      <p class="reg-no">{{ item.pcmNo }}</p>
      <h3 class="product-title">{{ title }}</h3>
      <p class="meta">{{ fieldText(item.dosageForm) }}</p>
      <p class="meta packing">{{ packingsText() }}</p>
      <SourceLink :label="imageCredit.label" :href="imageCredit.href" />
    </div>
  </article>
</template>

<style scoped>
.medicine-card {
  cursor: pointer;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100%;
  background: var(--cpm-card);
  border: 1px solid var(--cpm-line);
  border-radius: 1.15rem;
  box-shadow: var(--cpm-shadow);
  transition: transform 0.16s ease, box-shadow 0.16s ease;
}
.medicine-card:hover {
  transform: translateY(-4px);
  border-color: rgba(93, 110, 174, 0.32);
  box-shadow: 0 16px 32px rgba(36, 48, 68, 0.08);
}
.image-wrap {
  min-height: 168px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
}
.image-wrap img {
  display: block;
  width: 100%;
  height: 180px;
  object-fit: contain;
}
.card-body {
  padding: 0.9rem 1rem 1rem;
}
.product-title {
  margin: 0.45rem 0 0.4rem;
  font-size: 1.02rem;
  line-height: 1.35;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.meta {
  margin: 0;
  color: var(--cpm-muted);
  font-size: 0.86rem;
}
.packing {
  margin-top: 0.2rem;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
