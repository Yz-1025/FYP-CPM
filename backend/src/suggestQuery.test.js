import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { buildSuggestFilter, mapSuggestItem } from "./suggestQuery.js";

describe("suggestQuery", () => {
  it("returns null for a blank query", () => {
    assert.equal(buildSuggestFilter("  "), null);
  });

  it("matches registration number, names, and trademarks only", () => {
    const filter = buildSuggestFilter("平安");
    const fields = filter.$or.map((clause) => Object.keys(clause)[0]);
    assert.deepEqual(fields, [
      "pcmNo",
      "display.name.zh",
      "display.name.en",
      "display.name.sc",
      "display.trademark.zh",
      "display.trademark.en",
      "display.trademark.sc",
    ]);
    assert.equal(fields.includes("display.ingredients.zh"), false);
  });

  it("maps a document to multilingual suggestion fields", () => {
    assert.deepEqual(
      mapSuggestItem({
        pcmNo: "HKC-00009",
        display: {
          name: { zh: "鄒健平安膏", en: "Ping On Ointment", sc: "邹健平安膏" },
          trademark: { zh: "CHOW KIN", en: "CHOW KIN", sc: "CHOW KIN" },
        },
      }),
      {
        pcmNo: "HKC-00009",
        name: { zh: "鄒健平安膏", en: "Ping On Ointment", sc: "邹健平安膏" },
        trademark: { zh: "CHOW KIN", en: "CHOW KIN", sc: "CHOW KIN" },
      },
    );
  });
});
