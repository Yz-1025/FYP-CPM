<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppFooter from './AppFooter.vue'
import CategoryNav from './CategoryNav.vue'
import HeaderSearch from './HeaderSearch.vue'
import LanguageNav from './LanguageNav.vue'
import { homePath, localeFromSegment } from '../utils/localePaths'
import { siteTitle } from '../utils/uiCopy'

const route = useRoute()
const router = useRouter()

const locale = computed(() => localeFromSegment(route.params.langSegment))
const brandTitle = computed(() => siteTitle(locale.value))

function goHome() {
  router.push(homePath(locale.value))
}
</script>

<template>
  <div class="app-layout d-flex flex-column min-vh-100">
    <header class="app-header sticky-top">
      <div class="container py-3 header-grid">
        <button type="button" class="site-brand" @click="goHome">
          {{ brandTitle }}
        </button>
        <HeaderSearch class="header-search" />
        <div class="header-actions">
          <CategoryNav />
          <LanguageNav />
        </div>
      </div>
    </header>

    <main class="container flex-grow-1 py-4">
      <slot />
    </main>

    <AppFooter :locale="locale" />
  </div>
</template>

<style scoped>
.app-header {
  background: rgba(255, 255, 255, 0.82);
  border-bottom: 1px solid rgba(93, 110, 174, 0.12);
  backdrop-filter: blur(16px);
}
.header-grid {
  display: grid;
  grid-template-columns: auto minmax(16rem, 1fr) auto;
  align-items: center;
  gap: 0.85rem;
}
.header-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
.site-brand {
  border: 0;
  background: transparent;
  padding: 0;
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--cpm-ink);
  line-height: 1.3;
  text-align: left;
  max-width: 12rem;
}
.site-brand:hover {
  color: var(--cpm-cinnabar);
}
@media (max-width: 991px) {
  .header-grid {
    grid-template-columns: 1fr auto;
  }
  .site-brand {
    grid-column: 1;
    grid-row: 1;
    max-width: none;
  }
  .header-actions {
    grid-column: 2;
    grid-row: 1;
  }
  .header-search {
    grid-column: 1 / -1;
    grid-row: 2;
  }
}
</style>
