<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  ui: { type: Object, required: true },
  locale: { type: String, required: true },
  forms: { type: Array, default: () => [] },
  dosage: { type: String, default: '' },
  photo: { type: String, default: '' },
  showDosage: { type: Boolean, default: true },
})

const emit = defineEmits(['update:dosage', 'update:photo', 'clear'])
const expanded = ref(false)

function dosageLabel(row) {
  if (props.locale === 'en') return row.en || row.zh
  if (props.locale === 'sc') return row.sc || row.zh
  return row.zh
}

const visibleForms = computed(() => (expanded.value ? props.forms : props.forms.slice(0, 8)))
const hasMore = computed(() => props.forms.length > 8)
const chips = computed(() => {
  const items = []
  if (props.dosage) {
    const row = props.forms.find((form) => form.zh === props.dosage)
    items.push({ key: 'dosage', label: row ? dosageLabel(row) : props.dosage })
  }
  if (props.photo === 'yes') items.push({ key: 'photo', label: props.ui.colWithPhoto })
  if (props.photo === 'no') items.push({ key: 'photo', label: props.ui.colWithoutPhoto })
  return items
})

function chooseDosage(value) {
  emit('update:dosage', value)
}

function togglePhoto(value) {
  emit('update:photo', props.photo === value ? '' : value)
}

function removeChip(key) {
  if (key === 'dosage') emit('update:dosage', '')
  if (key === 'photo') emit('update:photo', '')
}
</script>

<template>
  <section class="filter-bar">
    <div v-if="showDosage" class="dosage-row" :class="{ expanded }">
      <button
        type="button"
        class="dosage-option"
        :class="{ active: dosage === '' }"
        @click="chooseDosage('')"
      >
        {{ ui.allDosage }}
      </button>
      <button
        v-for="row in visibleForms"
        :key="row.zh"
        type="button"
        class="dosage-option"
        :class="{ active: dosage === row.zh }"
        @click="chooseDosage(row.zh)"
      >
        {{ dosageLabel(row) }}
        <span class="count">{{ row.total }}</span>
      </button>
      <button
        v-if="hasMore"
        type="button"
        class="dosage-option more"
        @click="expanded = !expanded"
      >
        {{ expanded ? ui.lessDosage : ui.moreDosage }}
      </button>
    </div>

    <div class="photo-row">
      <button
        type="button"
        class="dosage-option"
        :class="{ active: photo === 'yes' }"
        @click="togglePhoto('yes')"
      >
        {{ ui.colWithPhoto }}
      </button>
      <button
        type="button"
        class="dosage-option"
        :class="{ active: photo === 'no' }"
        @click="togglePhoto('no')"
      >
        {{ ui.colWithoutPhoto }}
      </button>
    </div>

    <div v-if="chips.length" class="chip-row">
      <button
        v-for="chip in chips"
        :key="chip.key"
        type="button"
        class="filter-chip"
        @click="removeChip(chip.key)"
      >
        {{ chip.label }} ×
      </button>
      <button type="button" class="clear-all" @click="emit('clear')">{{ ui.clearFilters }}</button>
    </div>
  </section>
</template>

<style scoped>
.filter-bar {
  padding: 1rem 1.15rem 1.1rem;
}
.dosage-row,
.photo-row,
.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}
.dosage-row {
  flex-wrap: nowrap;
  overflow-x: auto;
  padding-bottom: 0.2rem;
}
.dosage-row.expanded {
  flex-wrap: wrap;
}
.photo-row,
.chip-row {
  margin-top: 0.75rem;
}
.dosage-option {
  border: 1px solid rgba(93, 110, 174, 0.22);
  background: #fff;
  color: var(--cpm-ink);
  border-radius: 999px;
  padding: 0.28rem 0.78rem;
  font-size: 0.9rem;
  white-space: nowrap;
}
.dosage-option.active {
  background: #5d6eae;
  border-color: transparent;
  color: #fff;
}
.dosage-option .count {
  margin-left: 0.3rem;
  opacity: 0.8;
  font-size: 0.8rem;
}
.filter-chip,
.clear-all {
  border: 0;
  background: #eef0f8;
  color: var(--cpm-green-deep);
  border-radius: 999px;
  padding: 0.22rem 0.7rem;
  font-size: 0.86rem;
  font-weight: 600;
}
.clear-all {
  background: transparent;
  color: var(--cpm-cinnabar);
}
</style>
