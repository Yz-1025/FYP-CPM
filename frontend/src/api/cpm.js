export async function fetchFacets() {
  const res = await fetch('/api/cpm/facets')
  if (!res.ok) {
    throw new Error('Failed to load categories')
  }
  return res.json()
}

let categoryRequest

export function fetchCategories() {
  if (!categoryRequest) {
    categoryRequest = fetch('/api/cpm/categories')
      .then((res) => {
        if (!res.ok) throw new Error('Failed to load categories')
        return res.json()
      })
      .catch((error) => {
        categoryRequest = null
        throw error
      })
  }
  return categoryRequest
}

export async function fetchSuggest(q) {
  const params = new URLSearchParams({ q })
  const res = await fetch(`/api/cpm/suggest?${params}`)
  if (!res.ok) {
    throw new Error('Failed to load suggestions')
  }
  return res.json()
}

export async function fetchProducts({ q = '', page = 1, limit = 24, dosage = '', photo = '', name = '' } = {}) {
  const params = new URLSearchParams({ page: String(page), limit: String(limit) })
  if (q) params.set('q', q)
  if (dosage) params.set('dosage', dosage)
  if (photo) params.set('photo', photo)
  if (name) params.set('name', name)

  const res = await fetch(`/api/cpm?${params}`)
  if (!res.ok) {
    throw new Error('Failed to load products')
  }
  return res.json()
}

export async function searchByImage(file) {
  const res = await fetch('/api/cpm/image-search', {
    method: 'POST',
    headers: { 'Content-Type': file.type || 'application/octet-stream' },
    body: file,
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data.error || 'Failed to read image')
  }
  return data
}

export async function fetchProduct(pcmNo) {
  const res = await fetch(`/api/cpm/${encodeURIComponent(pcmNo)}`)
  if (res.status === 404) return null
  if (!res.ok) {
    throw new Error('Failed to load product')
  }
  return res.json()
}
