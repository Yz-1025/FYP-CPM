/** URL segment ↔ app locale (zh = 繁體, sc = 簡體, en = 英文) */
export const SEGMENT_BY_LOCALE = {
  zh: 'Chi',
  sc: 'Chs',
  en: 'Eng',
}

export const LOCALE_BY_SEGMENT = {
  Chi: 'zh',
  Chs: 'sc',
  Eng: 'en',
}

export function isValidSegment(segment) {
  return segment in LOCALE_BY_SEGMENT
}

export function localeFromSegment(segment) {
  return LOCALE_BY_SEGMENT[segment] ?? 'zh'
}

export function segmentFromLocale(locale) {
  return SEGMENT_BY_LOCALE[locale] ?? 'Chi'
}

export function homePath(locale) {
  return `/CPM/${segmentFromLocale(locale)}`
}

export function productPath(locale, pcmNo, packingNo = 1) {
  return `/CPM/${segmentFromLocale(locale)}/product/${encodeURIComponent(pcmNo)}/${packingNo}`
}

export function searchPath(locale) {
  return `/CPM/${segmentFromLocale(locale)}/search`
}

export function categoryLocation(locale, name) {
  return {
    name: 'category',
    params: { langSegment: segmentFromLocale(locale), name },
  }
}

/** Keep user on the same page type when switching language. */
export function pathForLocaleSwitch(route, newLocale) {
  const seg = segmentFromLocale(newLocale)
  if (route.name === 'product') {
    const packingNo = route.params.packingNo || "1"
    return {
      name: 'product',
      params: { langSegment: seg, pcmNo: route.params.pcmNo, packingNo },
      query: { ...route.query },
    }
  }
  if (route.name === 'category') {
    return {
      name: 'category',
      params: { langSegment: seg, name: route.params.name },
      query: { ...route.query },
    }
  }
  if (route.name === 'search') {
    return {
      name: 'search',
      params: { langSegment: seg },
      query: { ...route.query },
    }
  }
  return {
    name: 'home',
    params: { langSegment: seg },
    query: { ...route.query },
  }
}

import { siteTitle } from './uiCopy.js'

export function pageTitleForSegment(segment) {
  const locale = LOCALE_BY_SEGMENT[segment]
  return locale ? siteTitle(locale) : siteTitle('zh')
}
