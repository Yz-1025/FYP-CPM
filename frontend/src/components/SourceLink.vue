<script setup>
defineProps({
  label: { type: String, default: '' },
  href: { type: String, default: '' },
})
</script>

<template>
  <a
    v-if="label && href"
    class="source-link"
    :href="href"
    target="_blank"
    rel="noopener noreferrer"
    @click.stop
  >{{ label }}</a>
  <div v-else-if="label" class="source-link">{{ label }}</div>
</template>

<style scoped>
.source-link {
  display: inline-block;
  margin-top: 0.25rem;
  font-size: 0.875em;
  color: var(--cpm-muted);
}
a.source-link {
  color: var(--cpm-green-deep);
  text-decoration: underline;
  text-underline-offset: 0.15em;
}
a.source-link:hover {
  color: var(--cpm-ink);
}
</style>
