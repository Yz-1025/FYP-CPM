export const DEFAULT_PAGE_SIZE = 24
export const PAGE_SIZE_OPTIONS = [24, 48, 96]

function asPositiveInt(value, fallback) {
  const number = Number(value)
  return Number.isInteger(number) && number > 0 ? number : fallback
}

function asPageSize(value) {
  const number = asPositiveInt(value, DEFAULT_PAGE_SIZE)
  return PAGE_SIZE_OPTIONS.includes(number) ? number : DEFAULT_PAGE_SIZE
}

function asPhoto(value) {
  return value === 'yes' || value === 'no' ? value : ''
}

export function parseHomeQuery(query = {}) {
  return {
    dosage: typeof query.dosage === 'string' ? query.dosage : '',
    photo: asPhoto(query.photo),
    page: asPositiveInt(query.page, 1),
    limit: asPageSize(query.limit),
  }
}

export function homeQuery({ dosage = '', photo = '', page = 1, limit = DEFAULT_PAGE_SIZE } = {}) {
  const next = {}
  if (dosage) next.dosage = dosage
  if (photo === 'yes' || photo === 'no') next.photo = photo
  if (page > 1) next.page = String(page)
  if (limit !== DEFAULT_PAGE_SIZE) next.limit = String(limit)
  return next
}

export function parseSearchQuery(query = {}) {
  return {
    q: typeof query.q === 'string' ? query.q.trim() : '',
    page: asPositiveInt(query.page, 1),
    limit: asPageSize(query.limit),
  }
}

export function searchQuery({ q = '', page = 1, limit = DEFAULT_PAGE_SIZE } = {}) {
  const next = {}
  if (q) next.q = q
  if (page > 1) next.page = String(page)
  if (limit !== DEFAULT_PAGE_SIZE) next.limit = String(limit)
  return next
}

export function parseCategoryQuery(query = {}) {
  return {
    photo: asPhoto(query.photo),
    page: asPositiveInt(query.page, 1),
    limit: asPageSize(query.limit),
  }
}

export function categoryQuery({ photo = '', page = 1, limit = DEFAULT_PAGE_SIZE } = {}) {
  const next = {}
  if (photo === 'yes' || photo === 'no') next.photo = photo
  if (page > 1) next.page = String(page)
  if (limit !== DEFAULT_PAGE_SIZE) next.limit = String(limit)
  return next
}
