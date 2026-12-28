const NOT_AVAILABLE_ZH = '暫無資料'
const NOT_AVAILABLE_EN = 'Not available'

const SENTENCE_END = /[。！？.!?]$/

function plainText(value) {
  return value
    .replace(/&nbsp;?|&#160;|&#x0*a0;/gi, ' ')
    .replace(/&amp;/gi, '&')
    .replace(/&lt;/gi, '<')
    .replace(/&gt;/gi, '>')
    .replace(/[ \t]{2,}/g, ' ')
    .trim()
}

export function noteBlocks(parts, locale) {
  const mark = locale === 'en' ? '.' : '。'
  const colon = locale === 'en' ? ': ' : '：'
  const groups = []
  const indexBySource = new Map()
  for (const part of parts) {
    if (!part.field?.available) continue
    const text = pickLocale(part.field, locale).trim()
    if (!text) continue
    const body = SENTENCE_END.test(text) ? text : `${text}${mark}`
    const piece = `${part.label}${colon}${body}`
    const source = part.field.source || ''
    let index = indexBySource.get(source)
    if (index === undefined) {
      index = groups.length
      indexBySource.set(source, index)
      groups.push({ field: part.field, pieces: [] })
    }
    groups[index].pieces.push(piece)
  }
  return groups.map((group) => ({
    text: group.pieces.join(' '),
    field: group.field,
  }))
}

export function pickLocale(field, locale) {
  if (!field?.available) {
    return locale === 'en' ? NOT_AVAILABLE_EN : NOT_AVAILABLE_ZH
  }
  const primary =
    locale === 'en' ? field.en : locale === 'sc' ? field.sc : field.zh
  if (primary) return plainText(primary)
  const fallbacks =
    locale === 'en'
      ? [field.zh, field.sc]
      : locale === 'sc'
        ? [field.zh, field.en]
        : [field.en, field.sc]
  const fallback = fallbacks.find(Boolean)
  return fallback ? plainText(fallback) : (locale === 'en' ? NOT_AVAILABLE_EN : NOT_AVAILABLE_ZH)
}

const VARIANT_FOLD = {
  黃: '黄',
  臺: '台',
  裡: '里',
  裏: '里',
  國: '国',
  萬: '万',
  醫: '医',
  藥: '药',
  靈: '灵',
  寶: '宝',
  龍: '龙',
  風: '风',
  紅: '红',
  東: '东',
  馬: '马',
  門: '门',
  長: '长',
  貝: '贝',
  車: '车',
  銀: '银',
  鐵: '铁',
  為: '为',
  無: '无',
  經: '经',
  強: '强',
  張: '张',
  師: '师',
  復: '复',
  衛: '卫',
  衞: '卫',
  著: '着',
  薑: '姜',
  羣: '群',
  峯: '峰',
  祕: '秘',
  託: '托',
  陀: '佗',
}

function compact(value) {
  return [...value.replace(/[\s\u3000]+/g, '').toLowerCase()]
    .map((char) => VARIANT_FOLD[char] || char)
    .join('')
}

function packingLabel(item, locale) {
  const packing = item?.packings?.[0]?.description
  if (!packing?.available) return ''
  const text = pickLocale(packing, locale)
  const missing = locale === 'en' ? NOT_AVAILABLE_EN : NOT_AVAILABLE_ZH
  if (!text || text === missing) return ''
  return text.replace(/\s+/g, ' ').trim()
}

export function productTitle(item, locale) {
  let name = pickLocale(item?.name, locale)
  if (item?.trademark?.available) {
    const trademark = pickLocale(item.trademark, locale)
    const missing = locale === 'en' ? NOT_AVAILABLE_EN : NOT_AVAILABLE_ZH
    if (
      trademark &&
      trademark !== missing &&
      compact(trademark) &&
      compact(trademark) !== compact(name) &&
      !compact(name).includes(compact(trademark))
    ) {
      const latin = /[A-Za-z]/.test(trademark) || /[A-Za-z]/.test(name)
      name = latin ? `${trademark} ${name}` : `${trademark}${name}`
    }
  }
  const size = packingLabel(item, locale)
  return size ? `${name} ${size}` : name
}
