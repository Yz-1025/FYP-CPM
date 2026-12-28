/** Locale-specific cover for products that have no photograph. */
export function placeholderImage(locale) {
  if (locale === 'en') return '/no-image-en.jpg'
  if (locale === 'sc') return '/no-image-sc.jpg'
  return '/no-image-zh.jpg'
}

export function placeholderAlt(locale) {
  if (locale === 'en') return 'Virtual image'
  if (locale === 'sc') return '虚拟图片'
  return '虛擬圖片'
}
