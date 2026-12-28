/**
 * Maps a MongoDB document to the shape expected by the frontend detail/list views.
 */
function pageUrl(doc, source) {
  if (typeof source !== "string" || !source) return null;
  if (/^https?:\/\//i.test(source)) return source;
  const url = doc.retail?.[source]?.url;
  return typeof url === "string" && /^https?:\/\//i.test(url) ? url : null;
}

export function mapProduct(doc, sharedNames = new Set(), packingsOverride, packingNo = null) {
  if (!doc) return null;

  const field = (block) => ({
    zh: block?.zh ?? null,
    en: block?.en ?? null,
    sc: block?.sc ?? null,
    available: Boolean(block?.zh || block?.en || block?.sc),
    source: block?.source ?? null,
    sourceUrl: pageUrl(doc, block?.source),
  });

  const mapImages = (list) =>
    (list ?? []).map((img) => ({
      url: img.url,
      source: img.source ?? null,
      sourceUrl: pageUrl(doc, img?.source),
      caption: img.caption ?? null,
    }));

  const packings = packingsOverride ?? doc.display?.packings ?? [];
  const ownsImages = (doc.display?.packings ?? []).some((p) => Array.isArray(p?.images));
  const imagesFor = (packing) => {
    if (Array.isArray(packing?.images)) return mapImages(packing.images);
    if (ownsImages) return [];
    return mapImages(doc.display?.images);
  };

  return {
    pcmNo: doc.pcmNo,
    officialStatus: doc.official?.status ?? null,
    firstIssueDate: doc.firstIssueDate ?? null,
    sharedName: sharedNames.has(doc.display?.name?.zh),
    name: field(doc.display?.name),
    trademark: field(doc.display?.trademark),
    dosageForm: field(doc.display?.dosageForm),
    ingredients: field(doc.display?.ingredients),
    regHolder: field(doc.display?.regHolder),
    packings: packings.map((p) => ({
      id: p.id,
      description: field(p.description),
      images: imagesFor(p),
    })),
    cardKey: packingsOverride
      ? `${doc.pcmNo}#${packingsOverride[0]?.id || "0"}`
      : doc.pcmNo,
    packingNo,
    efficacy: field(doc.display?.efficacy),
    contraindications: field(doc.display?.contraindications),
    precautions: field(doc.display?.precautions),
    notes: field(doc.display?.notes),
    storage: field(doc.display?.storage),
    images: packingsOverride ? imagesFor(packings[0]) : mapImages(doc.display?.images),
  };
}
