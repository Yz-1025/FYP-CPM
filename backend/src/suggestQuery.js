function escapeRegex(q) {
  return q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function buildSuggestFilter(q) {
  const value = String(q || "").trim();
  if (!value) return null;
  const escaped = escapeRegex(value);
  return {
    $or: [
      { pcmNo: { $regex: escaped, $options: "i" } },
      { "display.name.zh": { $regex: escaped, $options: "i" } },
      { "display.name.en": { $regex: escaped, $options: "i" } },
      { "display.name.sc": { $regex: escaped, $options: "i" } },
      { "display.trademark.zh": { $regex: escaped, $options: "i" } },
      { "display.trademark.en": { $regex: escaped, $options: "i" } },
      { "display.trademark.sc": { $regex: escaped, $options: "i" } },
    ],
  };
}

function textBlock(block) {
  return {
    zh: block?.zh ?? null,
    en: block?.en ?? null,
    sc: block?.sc ?? null,
  };
}

export function mapSuggestItem(doc) {
  return {
    pcmNo: doc.pcmNo,
    name: textBlock(doc.display?.name),
    trademark: textBlock(doc.display?.trademark),
  };
}
