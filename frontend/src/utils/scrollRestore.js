const PREFIX = 'cpm.scroll:'

export function saveScroll(path, y = window.scrollY) {
  try {
    sessionStorage.setItem(PREFIX + path, String(y))
  } catch {
    // Ignore storage failures.
  }
}

export function restoreScroll(path) {
  try {
    const raw = sessionStorage.getItem(PREFIX + path)
    if (raw == null) return
    const y = Number(raw)
    if (Number.isFinite(y)) {
      requestAnimationFrame(() => window.scrollTo(0, y))
    }
  } catch {
    // Ignore storage failures.
  }
}

export const PHOTO_SEARCH_KEY = 'cpm.lastPhotoSearch'

export function savePhotoSearch(payload) {
  try {
    sessionStorage.setItem(PHOTO_SEARCH_KEY, JSON.stringify(payload))
  } catch {
    // Ignore storage failures.
  }
}

export function readPhotoSearch() {
  try {
    const raw = sessionStorage.getItem(PHOTO_SEARCH_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function clearPhotoSearch() {
  try {
    sessionStorage.removeItem(PHOTO_SEARCH_KEY)
  } catch {
    // Ignore storage failures.
  }
}
