<script setup>
import { PAGE_SIZE_OPTIONS } from '../utils/listQuery'

defineProps({
  page: { type: Number, required: true },
  total: { type: Number, required: true },
  limit: { type: Number, required: true },
  ui: { type: Object, required: true },
})

const emit = defineEmits(['update:page', 'update:limit'])
</script>

<template>
  <nav class="pager" aria-label="Pagination">
    <button
      type="button"
      class="btn btn-outline-primary"
      :disabled="page <= 1"
      @click="emit('update:page', page - 1)"
    >
      {{ ui.pagerPrev }}
    </button>
    <span class="text-secondary small">{{ ui.pagerInfo(page, total) }}</span>
    <button
      type="button"
      class="btn btn-outline-primary"
      :disabled="page * limit >= total"
      @click="emit('update:page', page + 1)"
    >
      {{ ui.pagerNext }}
    </button>
    <label class="page-size">
      <span>{{ ui.pageSize }}</span>
      <select
        class="form-select form-select-sm"
        :value="limit"
        @change="emit('update:limit', Number($event.target.value))"
      >
        <option v-for="size in PAGE_SIZE_OPTIONS" :key="size" :value="size">{{ size }}</option>
      </select>
    </label>
  </nav>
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
</style>
