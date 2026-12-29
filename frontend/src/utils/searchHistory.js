export const SEARCH_HISTORY_KEY = 'cpm.searchHistory'
export const SEARCH_HISTORY_LIMIT = 8

function storageOrNull(storage) {
  if (storage) return storage
  try {
    return globalThis.localStorage
  } catch {
    return null
  }
}

export function readSearchHistory(storage) {
  const store = storageOrNull(storage)
  if (!store) return []
  try {
    const raw = store.getItem(SEARCH_HISTORY_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed)) return []
    return parsed.filter((item) => typeof item === 'string' && item.trim()).slice(0, SEARCH_HISTORY_LIMIT)
  } catch {
    return []
  }
}

function writeSearchHistory(items, storage) {
  const store = storageOrNull(storage)
  if (!store) return
  try {
    if (!items.length) {
      store.removeItem(SEARCH_HISTORY_KEY)
      return
    }
    store.setItem(SEARCH_HISTORY_KEY, JSON.stringify(items.slice(0, SEARCH_HISTORY_LIMIT)))
  } catch {
    // Search still works if history cannot be saved.
  }
}

export function addSearchHistory(query, storage) {
  const value = String(query || '').trim()
  if (!value) return readSearchHistory(storage)
  const next = [value, ...readSearchHistory(storage).filter((item) => item !== value)].slice(
    0,
    SEARCH_HISTORY_LIMIT,
  )
  writeSearchHistory(next, storage)
  return next
}

export function removeSearchHistory(query, storage) {
  const value = String(query || '').trim()
  const next = readSearchHistory(storage).filter((item) => item !== value)
  writeSearchHistory(next, storage)
  return next
}

export function clearSearchHistory(storage) {
  writeSearchHistory([], storage)
  return []
}
