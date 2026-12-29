import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from "url";
import express, { Router } from "express";
import { getCollection } from "../db.js";
import { mapProduct } from "../mapProduct.js";
import { buildSuggestFilter, mapSuggestItem } from "../suggestQuery.js";

const OCR_URL = process.env.OCR_URL || "http://127.0.0.1:5055/ocr";
const OCR_HEALTH = OCR_URL.replace(/\/ocr\/?$/, "/health");
const backendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");

async function ocrReady() {
  try {
    const res = await fetch(OCR_HEALTH);
    return res.ok;
  } catch {
    return false;
  }
}

async function ensureOcr() {
  if (await ocrReady()) return;
  if (process.env.NODE_ENV === "production" && process.env.OCR_AUTOSTART !== "1") {
    throw new Error("OCR service unavailable");
  }
  const python =
    process.env.OCR_PYTHON || (process.platform === "win32" ? "python" : "python3");
  const child = spawn(python, ["ocr_server.py"], {
    cwd: backendDir,
    detached: true,
    stdio: "ignore",
  });
  child.unref();
  for (let attempt = 0; attempt < 90; attempt += 1) {
    await new Promise((resolve) => setTimeout(resolve, 1000));
    if (await ocrReady()) return;
  }
  throw new Error("OCR service unavailable");
}

const router = Router();
let categoryCache;

function pickLabel(counts) {
  let best = "";
  let bestCount = -1;
  for (const [text, count] of counts) {
    if (!text) continue;
    if (count > bestCount || (count === bestCount && text.localeCompare(best, "zh-Hant") < 0)) {
      best = text;
      bestCount = count;
    }
  }
  return best;
}

async function sharedNameSet(col, names) {
  const unique = [...new Set(names.filter(Boolean))];
  if (!unique.length) return new Set();
  const rows = await col
    .aggregate([
      { $match: { "display.name.zh": { $in: unique } } },
      { $group: { _id: "$display.name.zh", n: { $sum: 1 } } },
      { $match: { n: { $gt: 1 } } },
    ])
    .toArray();
  return new Set(rows.map((row) => row._id));
}

router.get("/health", (_req, res) => {
  res.json({ ok: true });
});

router.get("/facets", async (_req, res, next) => {
  try {
    const col = getCollection();
    const rows = await col
      .aggregate([
        {
          $group: {
            _id: {
              zh: "$display.dosageForm.zh",
              en: "$display.dosageForm.en",
              sc: "$display.dosageForm.sc",
            },
            total: { $sum: 1 },
            withPhoto: {
              $sum: {
                $cond: [
                  {
                    $or: [
                      { $gt: [{ $size: { $ifNull: ["$display.images", []] } }, 0] },
                      {
                        $gt: [
                          {
                            $size: {
                              $filter: {
                                input: { $ifNull: ["$display.packings", []] },
                                as: "p",
                                cond: { $gt: [{ $size: { $ifNull: ["$$p.images", []] } }, 0] },
                              },
                            },
                          },
                          0,
                        ],
                      },
                    ],
                  },
                  1,
                  0,
                ],
              },
            },
          },
        },
        { $sort: { total: -1 } },
      ])
      .toArray();

    const forms = rows.map((row) => ({
      zh: row._id?.zh || "",
      en: row._id?.en || "",
      sc: row._id?.sc || "",
      total: row.total,
      withPhoto: row.withPhoto,
      withoutPhoto: row.total - row.withPhoto,
    }));
    const withPhoto = forms.reduce((sum, row) => sum + row.withPhoto, 0);
    const total = forms.reduce((sum, row) => sum + row.total, 0);
    res.json({
      total,
      withPhoto,
      withoutPhoto: total - withPhoto,
      forms,
    });
  } catch (err) {
    next(err);
  }
});

router.get("/categories", async (_req, res, next) => {
  try {
    if (!categoryCache) {
      const col = getCollection();
      const rows = await col
        .aggregate([
          {
            $group: {
              _id: {
                zh: "$display.name.zh",
                en: "$display.name.en",
                sc: "$display.name.sc",
              },
              n: { $sum: 1 },
            },
          },
        ])
        .toArray();
      const byName = new Map();
      for (const row of rows) {
        const zh = row._id?.zh || "";
        if (!zh) continue;
        let bucket = byName.get(zh);
        if (!bucket) {
          bucket = { n: 0, en: new Map(), sc: new Map() };
          byName.set(zh, bucket);
        }
        bucket.n += row.n;
        const en = row._id?.en || "";
        const sc = row._id?.sc || "";
        if (en) bucket.en.set(en, (bucket.en.get(en) || 0) + row.n);
        if (sc) bucket.sc.set(sc, (bucket.sc.get(sc) || 0) + row.n);
      }
      const items = [...byName.entries()]
        .map(([zh, bucket]) => ({
          zh,
          en: pickLabel(bucket.en),
          sc: pickLabel(bucket.sc) || zh,
          count: bucket.n,
        }))
        .sort((a, b) => b.count - a.count || a.zh.localeCompare(b.zh, "zh-Hant"));
      categoryCache = { total: items.length, items };
    }
    res.json(categoryCache);
  } catch (err) {
    next(err);
  }
});

router.get("/suggest", async (req, res, next) => {
  try {
    const filter = buildSuggestFilter(req.query.q);
    if (!filter) {
      res.json({ items: [] });
      return;
    }
    const col = getCollection();
    const docs = await col
      .find(filter)
      .project({
        pcmNo: 1,
        "display.name": 1,
        "display.trademark": 1,
      })
      .limit(8)
      .toArray();
    res.json({ items: docs.map(mapSuggestItem) });
  } catch (err) {
    next(err);
  }
});

router.get("/", async (req, res, next) => {
  try {
    const page = Math.max(1, Number(req.query.page) || 1);
    const limit = Math.min(96, Math.max(1, Number(req.query.limit) || 24));
    const skip = (page - 1) * limit;
    const q = (req.query.q || "").trim();
    const dosage = (req.query.dosage || "").trim();
    const photo = (req.query.photo || "").trim();
    const name = (req.query.name || "").trim();

    const col = getCollection();
    const filter = {};
    if (q) {
      filter.$or = [
        { pcmNo: { $regex: q, $options: "i" } },
        { "display.name.zh": { $regex: q, $options: "i" } },
        { "display.name.en": { $regex: q, $options: "i" } },
        { "display.trademark.zh": { $regex: q, $options: "i" } },
        { "display.trademark.en": { $regex: q, $options: "i" } },
        { "display.trademark.sc": { $regex: q, $options: "i" } },
      ];
    }
    if (dosage) {
      filter["display.dosageForm.zh"] = dosage;
    }
    if (name) {
      filter["display.name.zh"] = name;
    }
    if (photo === "yes") {
      const clauses = [];
      if (filter.$or) clauses.push({ $or: filter.$or });
      if (dosage) clauses.push({ "display.dosageForm.zh": dosage });
      if (name) clauses.push({ "display.name.zh": name });
      clauses.push({
        $or: [
          { "display.images.0": { $exists: true } },
          { "display.packings.images.0": { $exists: true } },
        ],
      });
      const docs = await col.find({ $and: clauses }).sort({ _id: 1 }).toArray();
      const cards = docs.flatMap((doc) => {
        const packings = doc.display?.packings?.length ? doc.display.packings : [null];
        const ownsImages = (doc.display?.packings ?? []).some((item) => Array.isArray(item?.images));
        return packings.flatMap((packing, index) => {
          const images =
            packing && Array.isArray(packing.images)
              ? packing.images
              : ownsImages
                ? []
                : Array.isArray(doc.display?.images)
                  ? doc.display.images
                  : [];
          return images.length ? [{ doc, packing, index }] : [];
        });
      });
      const pageCards = cards.slice(skip, skip + limit);
      const sharedNames = await sharedNameSet(
        col,
        pageCards.map((card) => card.doc.display?.name?.zh),
      );
      res.json({
        page,
        limit,
        total: cards.length,
        items: pageCards.map((card) =>
          mapProduct(
            card.doc,
            sharedNames,
            card.packing ? [card.packing] : [],
            card.index + 1,
          ),
        ),
      });
      return;
    }

    const photoMatch = photo === "no" ? [{ $match: { cardHasImage: false } }] : [];

    const cardStages = [
      { $match: filter },
      { $sort: { _id: 1 } },
      {
        $addFields: {
          packingRows: {
            $cond: [
              { $gt: [{ $size: { $ifNull: ["$display.packings", []] } }, 0] },
              "$display.packings",
              [null],
            ],
          },
        },
      },
      { $unwind: { path: "$packingRows", includeArrayIndex: "packingIndex" } },
      {
        $addFields: {
          cardHasImage: {
            $cond: [
              { $isArray: "$packingRows.images" },
              { $gt: [{ $size: "$packingRows.images" }, 0] },
              { $gt: [{ $size: { $ifNull: ["$display.images", []] } }, 0] },
            ],
          },
        },
      },
      ...photoMatch,
      { $sort: { _id: 1, packingIndex: 1 } },
    ];
    const [countRows, items] = await Promise.all([
      col.aggregate([...cardStages, { $count: "total" }]).toArray(),
      col.aggregate([...cardStages, { $skip: skip }, { $limit: limit }]).toArray(),
    ]);
    const sharedNames = await sharedNameSet(
      col,
      items.map((doc) => doc.display?.name?.zh),
    );

    res.json({
      page,
      limit,
      total: countRows[0]?.total ?? 0,
      items: items.map((doc) =>
        mapProduct(
          doc,
          sharedNames,
          doc.packingRows ? [doc.packingRows] : [],
          (doc.packingIndex ?? 0) + 1,
        ),
      ),
    });
  } catch (err) {
    next(err);
  }
});

function registrationNumbers(text) {
  const found = String(text || "").toUpperCase().match(/HKC[-\s]?\d{4,6}/g) || [];
  return [...new Set(found.map((code) => `HKC-${code.replace(/\D/g, "").padStart(5, "0")}`))];
}

function textCandidates(lines) {
  const candidates = [];
  const cleaned = lines.map((line) => String(line || "").trim()).filter(Boolean);
  for (let index = 0; index < cleaned.length; index += 1) {
    const raw = cleaned[index];
    const compact = raw.replace(/\s+/g, "");
    const joined = index + 1 < cleaned.length ? `${compact}${cleaned[index + 1].replace(/\s+/g, "")}` : "";
    for (const value of [raw, compact, joined]) {
      if (value.length >= 4 && !candidates.includes(value)) candidates.push(value);
    }
  }
  return candidates.sort((a, b) => b.length - a.length);
}

async function cardsForFilterOnce(col, filter, limit) {
  const cardStages = [
    { $match: filter },
    { $sort: { _id: 1 } },
    {
      $addFields: {
        packingRows: {
          $cond: [
            { $gt: [{ $size: { $ifNull: ["$display.packings", []] } }, 0] },
            "$display.packings",
            [null],
          ],
        },
      },
    },
    { $unwind: { path: "$packingRows", includeArrayIndex: "packingIndex" } },
    { $limit: limit },
  ];
  const items = await col.aggregate(cardStages).toArray();
  const sharedNames = await sharedNameSet(
    col,
    items.map((doc) => doc.display?.name?.zh),
  );
  return items.map((doc) =>
    mapProduct(
      doc,
      sharedNames,
      doc.packingRows ? [doc.packingRows] : [],
      (doc.packingIndex ?? 0) + 1,
    ),
  );
}

function escapeRegex(q) {
  return q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function keywordFilter(q) {
  const escaped = escapeRegex(q);
  return {
    $or: [
      { pcmNo: { $regex: escaped, $options: "i" } },
      { "display.name.zh": { $regex: escaped, $options: "i" } },
      { "display.name.en": { $regex: escaped, $options: "i" } },
      { "display.trademark.zh": { $regex: escaped, $options: "i" } },
      { "display.trademark.en": { $regex: escaped, $options: "i" } },
      { "display.trademark.sc": { $regex: escaped, $options: "i" } },
    ],
  };
}

function keywordFilterAny(candidates) {
  return { $or: candidates.flatMap((candidate) => keywordFilter(candidate).$or) };
}

function itemHaystack(item) {
  return [
    item.pcmNo,
    item.name?.zh,
    item.name?.en,
    item.name?.sc,
    item.trademark?.zh,
    item.trademark?.en,
    item.trademark?.sc,
  ]
    .filter(Boolean)
    .join("\n")
    .toLowerCase();
}

function scoreItem(item, candidates) {
  const haystack = itemHaystack(item);
  let score = 0;
  let query = "";
  for (const candidate of candidates) {
    if (haystack.includes(candidate.toLowerCase()) && candidate.length > score) {
      score = candidate.length;
      query = candidate;
    }
  }
  return { score, query };
}

async function cardsForFilter(col, filter, limit) {
  for (let attempt = 0; attempt < 4; attempt += 1) {
    try {
      return await cardsForFilterOnce(col, filter, limit);
    } catch (err) {
      const message = String(err?.message || err);
      const retry = err?.code === 16500 || err?.statusCode === 429 || /16500|429|TooManyRequests/.test(message);
      if (!retry || attempt === 3) throw err;
      const wait = Number((message.match(/RetryAfterMs=(\d+)/) || [])[1] || 400);
      await new Promise((resolve) => setTimeout(resolve, wait + 80));
    }
  }
  return [];
}

router.post(
  "/image-search",
  express.raw({ type: () => true, limit: "8mb" }),
  async (req, res, next) => {
    try {
      if (!Buffer.isBuffer(req.body) || req.body.length === 0) {
        res.status(400).json({ error: "Image required" });
        return;
      }

      let ocrResponse;
      try {
        await ensureOcr();
        ocrResponse = await fetch(OCR_URL, {
          method: "POST",
          headers: { "Content-Type": "application/octet-stream" },
          body: req.body,
        });
      } catch {
        res.status(503).json({ error: "OCR service unavailable" });
        return;
      }
      const ocr = await ocrResponse.json();
      if (!ocrResponse.ok) {
        res.status(502).json({ error: ocr.error || "OCR failed" });
        return;
      }

      const lines = Array.isArray(ocr.lines) ? ocr.lines : [];
      const text = lines.join("\n");
      const col = getCollection();
      const codes = registrationNumbers(text);
      let query = "";
      let items = [];

      if (codes.length) {
        query = codes[0];
        items = await cardsForFilter(col, { pcmNo: { $in: codes } }, 60);
      }

      if (!items.length) {
        let best = null;
        for (const candidate of textCandidates(lines).slice(0, 8)) {
          const matched = await cardsForFilter(col, keywordFilter(candidate), 60);
          if (!matched.length || matched.length > 12) continue;
          if (!best || candidate.length > best.query.length) {
            best = { query: candidate, items: matched };
          }
        }
        if (best) {
          query = best.query;
          items = best.items;
        }
      }

      res.json({
        text,
        query,
        page: 1,
        limit: 60,
        total: items.length,
        items,
      });
    } catch (err) {
      next(err);
    }
  },
);

router.get("/:pcmNo", async (req, res, next) => {
  try {
    const col = getCollection();
    const doc = await col.findOne({ pcmNo: req.params.pcmNo });
    if (!doc) {
      res.status(404).json({ error: "Product not found" });
      return;
    }
    const sharedNames = await sharedNameSet(col, [doc.display?.name?.zh]);
    res.json(mapProduct(doc, sharedNames));
  } catch (err) {
    next(err);
  }
});

export default router;
