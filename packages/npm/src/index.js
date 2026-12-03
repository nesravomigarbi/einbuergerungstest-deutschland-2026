import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const VERSION = "1.0.0";
const DOI = "10.5281/zenodo.24777935";
const CONCEPT_DOI = "10.5281/zenodo.24777934";
const HOMEPAGE = "https://einbuergerungstest-pruefung.de/en/";
const TABLES = ["antraege_verfahren_einbuergerungen_2025_laender", "bevoelkerung_auslaender_einbuergerungen_1961_2025", "einbuergerungen_2025_alter_geschlecht", "einbuergerungen_2025_aufenthaltsdauer", "einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht", "einbuergerungen_2025_rechtsgrund", "einbuergerungen_bundeslaender_2021_2025", "einbuergerungen_staatsangehoerigkeit_2021_2025", "einbuergerungstest_fakten", "einbuergerungstest_fragen_offiziell", "einbuergerungstest_fragenkatalog_uebersicht", "lid_test_ergebnisse_2009_2025", "quellen", "verfahrenserledigungen_2025_laender_art"];
const QUESTIONS_TABLE = "einbuergerungstest_fragen_offiziell";

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (inQuotes) {
      if (c === '"') {
        if (text[i + 1] === '"') { field += '"'; i++; } else inQuotes = false;
      } else field += c;
    } else if (c === '"') inQuotes = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") { row.push(field); rows.push(row); row = []; field = ""; }
    else if (c !== "\r") field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  const [header, ...body] = rows;
  return body.map((r) => Object.fromEntries(header.map((h, j) => [h, r[j] ?? ""])));
}

function makeApi(readText) {
  const cache = new Map();
  const norm = (name) => (name.endsWith(".csv") ? name.slice(0, -4) : name);
  function rawCsv(name) {
    name = norm(name);
    if (!TABLES.includes(name)) throw new Error(`unknown table: ${name} (see TABLES)`);
    return readText(name + ".csv");
  }
  function table(name) {
    name = norm(name);
    if (!cache.has(name)) cache.set(name, parseCsv(rawCsv(name)));
    return cache.get(name).map((r) => ({ ...r }));
  }
  function questions(opts = {}) {
    const rows = table(QUESTIONS_TABLE);
    const land = typeof opts === "string" ? opts : opts.bundesland;
    if (!land) return rows;
    const key = land.trim().toLowerCase();
    if (["bundesweit", "allgemein", "i"].includes(key)) return rows.filter((r) => r.teil === "I");
    const sel = rows.filter((r) => r.bundesland.toLowerCase() === key);
    if (!sel.length) throw new Error(`unknown Bundesland: ${land}`);
    return sel;
  }
  function question(id) {
    return table(QUESTIONS_TABLE).find((r) => r.frage_id === id) ?? null;
  }
  function bundeslaender() {
    return [...new Set(table(QUESTIONS_TABLE).map((r) => r.bundesland).filter(Boolean))].sort();
  }
  return { VERSION, DOI, CONCEPT_DOI, HOMEPAGE, TABLES, rawCsv, table, questions, question, bundeslaender };
}

const api = makeApi((file) => readFileSync(join(here, "..", "data", file), "utf8"));
export const { rawCsv, table, questions, question, bundeslaender } = api;
export { VERSION, DOI, CONCEPT_DOI, HOMEPAGE, TABLES };
export default api;
