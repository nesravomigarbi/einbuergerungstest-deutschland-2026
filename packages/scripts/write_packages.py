#!/usr/bin/env python3
"""Write the language packages (Python, npm, Rust, Ruby, PHP) for the DE dataset.
Run from the dataset folder: python3 packages/scripts/write_packages.py
All packages bundle the 14 CSV files from data/ unchanged."""
import json, os, shutil, glob, textwrap

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PKG = os.path.join(ROOT, 'packages')
meta = json.load(open(os.path.join(ROOT, 'metadata.json'), encoding='utf-8'))
VERSION = '1.0.0'
DOI = meta['doi']; CDOI = meta['concept_doi']
HOME = 'https://einbuergerungstest-pruefung.de/en/'
REPO = 'https://github.com/nesravomigarbi/einbuergerungstest-deutschland-2026'
PHPREPO = 'https://github.com/nesravomigarbi/einbuergerungstest-deutschland-php'
TITLE = meta['title']
SUMMARY = 'Official Einbürgerungstest / Leben in Deutschland question catalogue (460 questions) and Destatis naturalisation statistics 2025 as CSV.'
CSVS = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'data', '*.csv')))
TABLES = [c[:-4] for c in CSVS]
LICENSE_TXT = open(os.path.join(ROOT, 'LICENSE'), encoding='utf-8').read()
CITATION = open(os.path.join(ROOT, 'CITATION.cff'), encoding='utf-8').read()

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)

def copy_data(dest):
    os.makedirs(dest, exist_ok=True)
    for c in CSVS:
        shutil.copyfile(os.path.join(ROOT, 'data', c), os.path.join(dest, c))

USAGE = {
 'python': ('pip install einbuergerungstest-deutschland', '''```python
import einbuergerungstest_deutschland as ed

print(len(ed.questions()))                 # 460
bayern = ed.questions(bundesland="Bayern")   # 10 state questions
q = ed.question("DE-ALLG-001")
print(q["frage"], q["antwort_a"])
rows = ed.table("lid_test_ergebnisse_2009_2025")   # any CSV as a list of dicts
print(ed.TABLES)
```'''),
 'npm': ('npm install einbuergerungstest-deutschland', '''```js
import { questions, question, table, TABLES, DOI } from "einbuergerungstest-deutschland";

console.log(questions().length);                       // 460
const bayern = questions({ bundesland: "Bayern" });    // 10 state questions
console.log(question("DE-ALLG-001").frage);
const results = table("lid_test_ergebnisse_2009_2025"); // any CSV as an array of objects
```'''),
 'rust': ('cargo add einbuergerungstest-deutschland', '''```rust
use einbuergerungstest_deutschland as ed;

fn main() {
    assert_eq!(ed::questions(None).len(), 460);
    let bayern = ed::questions(Some("Bayern"));          // 10 state questions
    let q = ed::question("DE-ALLG-001").unwrap();
    println!("{}", q["frage"]);
    let csv: &str = ed::raw_csv("lid_test_ergebnisse_2009_2025").unwrap();
    let rows = ed::table("lid_test_ergebnisse_2009_2025").unwrap();
    println!("{} {} {}", bayern.len(), csv.len(), rows.len());
}
```'''),
 'ruby': ('gem install einbuergerungstest_deutschland', '''```ruby
require "einbuergerungstest_deutschland"

EinbuergerungstestDeutschland.questions.size                       # => 460
EinbuergerungstestDeutschland.questions(bundesland: "Bayern")       # 10 state questions
EinbuergerungstestDeutschland.question("DE-ALLG-001")["frage"]
EinbuergerungstestDeutschland.table("lid_test_ergebnisse_2009_2025") # any CSV as an array of hashes
```'''),
 'php': ('composer require nesravomigarbi/einbuergerungstest-deutschland', '''```php
use NesraVomigarbi\\EinbuergerungstestDeutschland\\Dataset;

count(Dataset::questions());                    // 460
Dataset::questions('Bayern');                   // 10 state questions
Dataset::question('DE-ALLG-001')['frage'];
Dataset::table('lid_test_ergebnisse_2009_2025'); // any CSV as an array of rows
```'''),
}

def readme(lang):
    inst, use = USAGE[lang]
    tables = '\n'.join(f'- `{t}`' for t in TABLES)
    return f'''# einbuergerungstest-deutschland

{SUMMARY}

Data package for the dataset *{TITLE}* (version {VERSION}).

- **DOI:** [{DOI}](https://doi.org/{DOI}) (all versions: [{CDOI}](https://doi.org/{CDOI}))
- **Zenodo:** {meta['zenodo_url']}
- **Source repository:** {REPO}
- **License:** CC BY 4.0 (see `LICENSE`)

It bundles all 460 questions of the official BAMF catalogue (as of 7 May 2025: 300 nationwide and 160 state-specific, 10 per Land), the test rules from the Einbürgerungstestverordnung, BAMF results of the test "Leben in Deutschland" 2009–2025, and Destatis naturalisation statistics (1961–2025 series and 2025 detail tables). The correct answers are **not** included, because the official PDF does not mark them. Images from image questions are not included.

## Install

```bash
{inst}
```

## Usage

{use}

`questions()` returns every question; with a Land name it returns the 10 state questions of that Land. Every value is a string exactly as in the CSV files.

## Tables

{tables}

Column descriptions and sources are in the [dataset README]({REPO}#readme).

## Sources

BAMF (Gesamtfragenkatalog zum Test „Leben in Deutschland“ und zum „Einbürgerungstest“; Integrationskursgeschäftsstatistik 2025), Einbürgerungstestverordnung (Anlage 1), Statistisches Bundesamt (Destatis), Statistischer Bericht Einbürgerungsstatistiken 2025, Datenlizenz Deutschland – Namensnennung – Version 2.0. The package is independent and not affiliated with any German authority.

## Citation

> {meta['suggested_citation']}

Interactive practice tool built on this dataset: [Einbürgerungstest Prüfung]({HOME})
'''

KEYWORDS = ['einbuergerungstest', 'leben-in-deutschland', 'germany', 'naturalisation', 'citizenship', 'bamf', 'destatis', 'open-data', 'dataset']

# ---------------------------------------------------------------- Python (repo root)
def python(dest):
    w(os.path.join(dest, 'pyproject.toml'), f'''[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "einbuergerungstest-deutschland"
version = "{VERSION}"
description = "{SUMMARY}"
readme = "PACKAGE_README.md"
license = "CC-BY-4.0"
license-files = ["LICENSE"]
authors = [{{ name = "Nesra Vomigarbi" }}]
maintainers = [{{ name = "Nesra Vomigarbi" }}]
keywords = ["Einbürgerungstest", "Leben in Deutschland", "German citizenship test", "naturalisation", "Einbürgerung", "BAMF", "Destatis", "open data", "Germany", "dataset"]
classifiers = [
  "Development Status :: 5 - Production/Stable",
  "Intended Audience :: Education",
  "Intended Audience :: Science/Research",
  "Natural Language :: German",
  "Programming Language :: Python :: 3",
  "Topic :: Education",
  "Topic :: Sociology",
  "Typing :: Typed",
]
requires-python = ">=3.9"
dependencies = []

[project.urls]
Homepage = "{HOME}"
Repository = "{REPO}"
Documentation = "{REPO}#readme"
"Bug Tracker" = "{REPO}/issues"
DOI = "https://doi.org/{DOI}"

[tool.hatch.build.targets.sdist]
include = ["src/einbuergerungstest_deutschland", "data/*.csv", "tests", "PACKAGE_README.md", "LICENSE", "CITATION.cff"]

[tool.hatch.build.targets.wheel]
packages = ["src/einbuergerungstest_deutschland"]

[tool.hatch.build.targets.wheel.force-include]
"data" = "einbuergerungstest_deutschland/data"
''')
    w(os.path.join(dest, 'PACKAGE_README.md'), readme('python'))
    w(os.path.join(dest, 'src/einbuergerungstest_deutschland/py.typed'), '')
    w(os.path.join(dest, 'src/einbuergerungstest_deutschland/__init__.py'), f'''"""{SUMMARY}"""

from __future__ import annotations

import csv
import io
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Dict, List, Optional

__version__ = "{VERSION}"
__author__ = "Nesra Vomigarbi"
__doi__ = "{DOI}"
DOI = "{DOI}"
CONCEPT_DOI = "{CDOI}"
HOMEPAGE = "{HOME}"
TABLES = {json.dumps(TABLES, ensure_ascii=False)}
QUESTIONS_TABLE = "einbuergerungstest_fragen_offiziell"

Row = Dict[str, str]


def _read_text(name: str) -> str:
    resource = files("einbuergerungstest_deutschland").joinpath("data", name + ".csv")
    if resource.is_file():
        return resource.read_text(encoding="utf-8")
    # source checkout: data/ lives at the repository root
    return (Path(__file__).resolve().parents[2] / "data" / (name + ".csv")).read_text(encoding="utf-8")


def raw_csv(name: str) -> str:
    """Return one bundled CSV file as text."""
    if name.endswith(".csv"):
        name = name[:-4]
    if name not in TABLES:
        raise KeyError(f"unknown table: {{name}} (see TABLES)")
    return _read_text(name)


@lru_cache(maxsize=None)
def _table(name: str) -> tuple:
    return tuple(csv.DictReader(io.StringIO(raw_csv(name))))


def table(name: str) -> List[Row]:
    """Return one bundled CSV file as a list of dicts (all values are strings)."""
    return [dict(row) for row in _table(name[:-4] if name.endswith(".csv") else name)]


def questions(bundesland: Optional[str] = None) -> List[Row]:
    """All 460 catalogue questions, or the 10 state questions of one Land."""
    rows = table(QUESTIONS_TABLE)
    if bundesland is None:
        return rows
    key = bundesland.strip().lower()
    if key in ("bundesweit", "allgemein", "i"):
        return [r for r in rows if r["teil"] == "I"]
    selected = [r for r in rows if r["bundesland"].lower() == key]
    if not selected:
        raise ValueError(f"unknown Bundesland: {{bundesland}} (see bundeslaender())")
    return selected


def question(frage_id: str) -> Optional[Row]:
    """One question by its ID, e.g. 'DE-ALLG-001'."""
    for row in table(QUESTIONS_TABLE):
        if row["frage_id"] == frage_id:
            return row
    return None


def bundeslaender() -> List[str]:
    """The 16 Länder that have state-specific questions."""
    return sorted({{r["bundesland"] for r in table(QUESTIONS_TABLE) if r["bundesland"]}})


__all__ = ["DOI", "CONCEPT_DOI", "HOMEPAGE", "TABLES", "raw_csv", "table", "questions", "question", "bundeslaender"]
''')
    w(os.path.join(dest, 'tests/test_dataset.py'), '''import einbuergerungstest_deutschland as ed


def test_counts():
    assert len(ed.questions()) == 460
    assert len(ed.questions("bundesweit")) == 300
    assert len(ed.questions("Bayern")) == 10
    assert len(ed.bundeslaender()) == 16
    assert ed.question("DE-ALLG-001")["teil"] == "I"
    for name in ed.TABLES:
        assert ed.table(name)
''')
    w(os.path.join(dest, '.github/workflows/publish-pypi.yml'), '''name: Publish to PyPI

on:
  workflow_dispatch:

jobs:
  pypi:
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write
      contents: read
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Build
        run: |
          python -m pip install build
          python -m build

      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          packages-dir: dist/
''')

# ---------------------------------------------------------------- npm
def npm(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('npm'))
    pkg = {
      'name': 'einbuergerungstest-deutschland', 'version': VERSION, 'description': SUMMARY,
      'author': {'name': 'Nesra Vomigarbi', 'url': HOME},
      'license': 'CC-BY-4.0', 'homepage': HOME,
      'repository': {'type': 'git', 'url': f'git+{REPO}.git', 'directory': 'packages/npm'},
      'bugs': {'url': f'{REPO}/issues'},
      'keywords': KEYWORDS + ['Einbürgerungstest', 'Leben in Deutschland'],
      'type': 'module', 'main': './src/index.cjs', 'module': './src/index.js', 'types': './types/index.d.ts',
      'exports': {'.': {'types': './types/index.d.ts', 'import': './src/index.js', 'require': './src/index.cjs'},
                  './data/*': './data/*', './package.json': './package.json'},
      'files': ['src', 'data', 'types', 'LICENSE', 'README.md', 'CITATION.cff'],
      'engines': {'node': '>=18'}, 'scripts': {'test': 'node --test test/test.js'},
    }
    w(os.path.join(d, 'package.json'), json.dumps(pkg, ensure_ascii=False, indent=2) + '\n')
    core = f'''const VERSION = "{VERSION}";
const DOI = "{DOI}";
const CONCEPT_DOI = "{CDOI}";
const HOMEPAGE = "{HOME}";
const TABLES = {json.dumps(TABLES, ensure_ascii=False)};
const QUESTIONS_TABLE = "einbuergerungstest_fragen_offiziell";

function parseCsv(text) {{
  const rows = [];
  let row = [], field = "", inQuotes = false;
  for (let i = 0; i < text.length; i++) {{
    const c = text[i];
    if (inQuotes) {{
      if (c === '"') {{
        if (text[i + 1] === '"') {{ field += '"'; i++; }} else inQuotes = false;
      }} else field += c;
    }} else if (c === '"') inQuotes = true;
    else if (c === ",") {{ row.push(field); field = ""; }}
    else if (c === "\\n") {{ row.push(field); rows.push(row); row = []; field = ""; }}
    else if (c !== "\\r") field += c;
  }}
  if (field !== "" || row.length) {{ row.push(field); rows.push(row); }}
  const [header, ...body] = rows;
  return body.map((r) => Object.fromEntries(header.map((h, j) => [h, r[j] ?? ""])));
}}

function makeApi(readText) {{
  const cache = new Map();
  const norm = (name) => (name.endsWith(".csv") ? name.slice(0, -4) : name);
  function rawCsv(name) {{
    name = norm(name);
    if (!TABLES.includes(name)) throw new Error(`unknown table: ${{name}} (see TABLES)`);
    return readText(name + ".csv");
  }}
  function table(name) {{
    name = norm(name);
    if (!cache.has(name)) cache.set(name, parseCsv(rawCsv(name)));
    return cache.get(name).map((r) => ({{ ...r }}));
  }}
  function questions(opts = {{}}) {{
    const rows = table(QUESTIONS_TABLE);
    const land = typeof opts === "string" ? opts : opts.bundesland;
    if (!land) return rows;
    const key = land.trim().toLowerCase();
    if (["bundesweit", "allgemein", "i"].includes(key)) return rows.filter((r) => r.teil === "I");
    const sel = rows.filter((r) => r.bundesland.toLowerCase() === key);
    if (!sel.length) throw new Error(`unknown Bundesland: ${{land}}`);
    return sel;
  }}
  function question(id) {{
    return table(QUESTIONS_TABLE).find((r) => r.frage_id === id) ?? null;
  }}
  function bundeslaender() {{
    return [...new Set(table(QUESTIONS_TABLE).map((r) => r.bundesland).filter(Boolean))].sort();
  }}
  return {{ VERSION, DOI, CONCEPT_DOI, HOMEPAGE, TABLES, rawCsv, table, questions, question, bundeslaender }};
}}
'''
    w(os.path.join(d, 'src/index.js'), '''import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
''' + core + '''
const api = makeApi((file) => readFileSync(join(here, "..", "data", file), "utf8"));
export const { rawCsv, table, questions, question, bundeslaender } = api;
export { VERSION, DOI, CONCEPT_DOI, HOMEPAGE, TABLES };
export default api;
''')
    w(os.path.join(d, 'src/index.cjs'), '''"use strict";
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
''' + core + '''
module.exports = makeApi((file) => readFileSync(join(__dirname, "..", "data", file), "utf8"));
''')
    w(os.path.join(d, 'types/index.d.ts'), '''export type Row = Record<string, string>;
export declare const VERSION: string;
export declare const DOI: string;
export declare const CONCEPT_DOI: string;
export declare const HOMEPAGE: string;
export declare const TABLES: string[];
export declare function rawCsv(name: string): string;
export declare function table(name: string): Row[];
export declare function questions(opts?: string | { bundesland?: string }): Row[];
export declare function question(id: string): Row | null;
export declare function bundeslaender(): string[];
declare const api: {
  VERSION: string; DOI: string; CONCEPT_DOI: string; HOMEPAGE: string; TABLES: string[];
  rawCsv: typeof rawCsv; table: typeof table; questions: typeof questions; question: typeof question; bundeslaender: typeof bundeslaender;
};
export default api;
''')
    w(os.path.join(d, 'test/test.js'), '''import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import * as ed from "../src/index.js";
const cjs = createRequire(import.meta.url)("../src/index.cjs");

test("counts", () => {
  assert.equal(ed.questions().length, 460);
  assert.equal(ed.questions({ bundesland: "Bayern" }).length, 10);
  assert.equal(ed.questions("bundesweit").length, 300);
  assert.equal(ed.bundeslaender().length, 16);
  assert.equal(ed.question("DE-ALLG-001").teil, "I");
  assert.equal(cjs.questions().length, 460);
  for (const t of ed.TABLES) assert.ok(ed.table(t).length > 0);
});
''')

# ---------------------------------------------------------------- Rust
def rust(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('rust'))
    w(os.path.join(d, 'Cargo.toml'), f'''[package]
name = "einbuergerungstest-deutschland"
version = "{VERSION}"
edition = "2021"
rust-version = "1.63"
description = "{SUMMARY}"
license = "CC-BY-4.0"
authors = ["Nesra Vomigarbi"]
homepage = "{HOME}"
repository = "{REPO}"
documentation = "https://docs.rs/einbuergerungstest-deutschland"
readme = "README.md"
keywords = ["einbuergerungstest", "germany", "naturalisation", "open-data", "dataset"]
categories = ["science"]
include = ["src/**/*", "data/**/*", "README.md", "LICENSE", "CITATION.cff"]

[dependencies]

[lib]
name = "einbuergerungstest_deutschland"
path = "src/lib.rs"
''')
    consts = '\n'.join(f'    ("{t}", include_str!("../data/{t}.csv")),' for t in TABLES)
    w(os.path.join(d, 'src/lib.rs'), f'''//! {SUMMARY}
//!
//! Dataset DOI: [{DOI}](https://doi.org/{DOI}). License: CC BY 4.0.
//! Every value is returned as a string exactly as in the bundled CSV files.

use std::collections::BTreeMap;

pub const VERSION: &str = "{VERSION}";
pub const DOI: &str = "{DOI}";
pub const CONCEPT_DOI: &str = "{CDOI}";
pub const HOMEPAGE: &str = "{HOME}";
pub const QUESTIONS_TABLE: &str = "einbuergerungstest_fragen_offiziell";

/// One CSV row: column name to value.
pub type Row = BTreeMap<String, String>;

const FILES: &[(&str, &str)] = &[
{consts}
];

/// Names of all bundled tables (CSV file names without `.csv`).
pub fn tables() -> Vec<&'static str> {{
    FILES.iter().map(|(n, _)| *n).collect()
}}

/// One bundled CSV file as text.
pub fn raw_csv(name: &str) -> Option<&'static str> {{
    let name = name.strip_suffix(".csv").unwrap_or(name);
    FILES.iter().find(|(n, _)| *n == name).map(|(_, t)| *t)
}}

fn parse_csv(text: &str) -> Vec<Vec<String>> {{
    let mut rows = Vec::new();
    let mut row = Vec::new();
    let mut field = String::new();
    let mut in_quotes = false;
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {{
        if in_quotes {{
            if c == '"' {{
                if chars.peek() == Some(&'"') {{
                    field.push('"');
                    chars.next();
                }} else {{
                    in_quotes = false;
                }}
            }} else {{
                field.push(c);
            }}
        }} else {{
            match c {{
                '"' => in_quotes = true,
                ',' => row.push(std::mem::take(&mut field)),
                '\\n' => {{
                    row.push(std::mem::take(&mut field));
                    rows.push(std::mem::take(&mut row));
                }}
                '\\r' => {{}}
                _ => field.push(c),
            }}
        }}
    }}
    if !field.is_empty() || !row.is_empty() {{
        row.push(field);
        rows.push(row);
    }}
    rows
}}

/// One bundled CSV file parsed into rows.
pub fn table(name: &str) -> Option<Vec<Row>> {{
    let mut rows = parse_csv(raw_csv(name)?).into_iter();
    let header = rows.next()?;
    Some(
        rows.map(|r| {{
            header
                .iter()
                .enumerate()
                .map(|(i, h)| (h.clone(), r.get(i).cloned().unwrap_or_default()))
                .collect()
        }})
        .collect(),
    )
}}

/// All 460 catalogue questions (`None`), the 300 nationwide ones (`Some("bundesweit")`)
/// or the 10 state questions of one Land (e.g. `Some("Bayern")`).
pub fn questions(bundesland: Option<&str>) -> Vec<Row> {{
    let rows = table(QUESTIONS_TABLE).unwrap_or_default();
    match bundesland {{
        None => rows,
        Some(land) => {{
            let key = land.trim().to_lowercase();
            if key == "bundesweit" || key == "allgemein" || key == "i" {{
                rows.into_iter().filter(|r| r["teil"] == "I").collect()
            }} else {{
                rows.into_iter().filter(|r| r["bundesland"].to_lowercase() == key).collect()
            }}
        }}
    }}
}}

/// One question by ID, e.g. `"DE-ALLG-001"`.
pub fn question(frage_id: &str) -> Option<Row> {{
    questions(None).into_iter().find(|r| r["frage_id"] == frage_id)
}}

/// The 16 Länder with state-specific questions.
pub fn bundeslaender() -> Vec<String> {{
    let mut v: Vec<String> = questions(None).into_iter().map(|r| r["bundesland"].clone()).filter(|s| !s.is_empty()).collect();
    v.sort();
    v.dedup();
    v
}}

#[cfg(test)]
mod tests {{
    use super::*;

    #[test]
    fn counts() {{
        assert_eq!(questions(None).len(), 460);
        assert_eq!(questions(Some("bundesweit")).len(), 300);
        assert_eq!(questions(Some("Bayern")).len(), 10);
        assert_eq!(bundeslaender().len(), 16);
        assert_eq!(question("DE-ALLG-001").unwrap()["teil"], "I");
        for t in tables() {{
            assert!(!table(t).unwrap().is_empty());
        }}
    }}
}}
''')

# ---------------------------------------------------------------- Ruby
def ruby(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('ruby'))
    w(os.path.join(d, 'lib/einbuergerungstest_deutschland/version.rb'), f'''# frozen_string_literal: true

module EinbuergerungstestDeutschland
  VERSION = "{VERSION}"
end
''')
    w(os.path.join(d, 'lib/einbuergerungstest_deutschland.rb'), f'''# frozen_string_literal: true

require "csv"
require_relative "einbuergerungstest_deutschland/version"

# {SUMMARY}
module EinbuergerungstestDeutschland
  DOI = "{DOI}"
  CONCEPT_DOI = "{CDOI}"
  HOMEPAGE = "{HOME}"
  TABLES = {json.dumps(TABLES)}.freeze
  QUESTIONS_TABLE = "einbuergerungstest_fragen_offiziell"
  DATA_DIR = File.expand_path("../data", __dir__)

  module_function

  def raw_csv(name)
    name = name.to_s.delete_suffix(".csv")
    raise ArgumentError, "unknown table: #{{name}}" unless TABLES.include?(name)

    File.read(File.join(DATA_DIR, "#{{name}}.csv"), encoding: "UTF-8")
  end

  def table(name)
    @cache ||= {{}}
    key = name.to_s.delete_suffix(".csv")
    @cache[key] ||= CSV.parse(raw_csv(key), headers: true).map(&:to_h).freeze
    @cache[key].map(&:dup)
  end

  def questions(bundesland: nil)
    rows = table(QUESTIONS_TABLE)
    return rows if bundesland.nil?

    key = bundesland.strip.downcase
    return rows.select {{ |r| r["teil"] == "I" }} if %w[bundesweit allgemein i].include?(key)

    sel = rows.select {{ |r| r["bundesland"].to_s.downcase == key }}
    raise ArgumentError, "unknown Bundesland: #{{bundesland}}" if sel.empty?

    sel
  end

  def question(frage_id)
    table(QUESTIONS_TABLE).find {{ |r| r["frage_id"] == frage_id }}
  end

  def bundeslaender
    table(QUESTIONS_TABLE).map {{ |r| r["bundesland"] }}.compact.reject(&:empty?).uniq.sort
  end
end
''')
    w(os.path.join(d, 'einbuergerungstest_deutschland.gemspec'), f'''# frozen_string_literal: true

require_relative "lib/einbuergerungstest_deutschland/version"

Gem::Specification.new do |spec|
  spec.name = "einbuergerungstest_deutschland"
  spec.version = EinbuergerungstestDeutschland::VERSION
  spec.authors = ["Nesra Vomigarbi"]

  spec.summary = "{SUMMARY}"
  spec.description = <<~TEXT
    Bundles all 460 questions of the official BAMF catalogue for the
    Einbürgerungstest and the test "Leben in Deutschland" (300 nationwide,
    160 state-specific), the EinbTestV test rules, BAMF test results 2009–2025
    and Destatis naturalisation statistics as CSV files. Answers are not included.
    Dataset DOI: {DOI}.
  TEXT
  spec.homepage = "{HOME}"
  spec.license = "CC-BY-4.0"
  spec.required_ruby_version = ">= 2.7.0"

  spec.metadata["homepage_uri"] = spec.homepage
  spec.metadata["source_code_uri"] = "{REPO}"
  spec.metadata["documentation_uri"] = "{REPO}/tree/main/packages/ruby"
  spec.metadata["bug_tracker_uri"] = "{REPO}/issues"
  spec.metadata["allowed_push_host"] = "https://rubygems.org"

  spec.files = Dir.chdir(__dir__) do
    Dir["lib/**/*", "data/**/*", "LICENSE", "README.md", "CITATION.cff"].select {{ |path| File.file?(path) }}
  end
  spec.require_paths = ["lib"]
  spec.add_dependency "csv", ">= 3.0"
end
''')
    w(os.path.join(d, 'test/test_dataset.rb'), '''# frozen_string_literal: true

require "minitest/autorun"
require_relative "../lib/einbuergerungstest_deutschland"

class TestDataset < Minitest::Test
  def test_counts
    assert_equal 460, EinbuergerungstestDeutschland.questions.size
    assert_equal 300, EinbuergerungstestDeutschland.questions(bundesland: "bundesweit").size
    assert_equal 10, EinbuergerungstestDeutschland.questions(bundesland: "Bayern").size
    assert_equal 16, EinbuergerungstestDeutschland.bundeslaender.size
    assert_equal "I", EinbuergerungstestDeutschland.question("DE-ALLG-001")["teil"]
    EinbuergerungstestDeutschland::TABLES.each { |t| refute_empty EinbuergerungstestDeutschland.table(t) }
  end
end
''')

# ---------------------------------------------------------------- PHP
def php(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION.replace(REPO, PHPREPO))
    w(os.path.join(d, 'README.md'), readme('php').replace(f'- **Source repository:** {REPO}', f'- **Source repository:** {PHPREPO} (dataset: {REPO})'))
    comp = {
      'name': 'nesravomigarbi/einbuergerungstest-deutschland', 'description': SUMMARY, 'type': 'library',
      'license': 'CC-BY-4.0',
      'keywords': ['Einbürgerungstest', 'Leben in Deutschland', 'German citizenship test', 'naturalisation', 'BAMF', 'Destatis', 'open data', 'Germany', 'dataset'],
      'homepage': HOME,
      'authors': [{'name': 'Nesra Vomigarbi', 'homepage': HOME, 'role': 'Developer'}],
      'support': {'source': PHPREPO, 'docs': f'{PHPREPO}#readme', 'issues': f'{PHPREPO}/issues'},
      'require': {'php': '>=8.1'},
      'autoload': {'psr-4': {'NesraVomigarbi\\EinbuergerungstestDeutschland\\': 'src/'}},
    }
    w(os.path.join(d, 'composer.json'), json.dumps(comp, ensure_ascii=False, indent=4) + '\n')
    tables_php = ', '.join(f"'{t}'" for t in TABLES)
    w(os.path.join(d, 'src/Dataset.php'), f'''<?php

declare(strict_types=1);

namespace NesraVomigarbi\\EinbuergerungstestDeutschland;

use InvalidArgumentException;

/**
 * {SUMMARY}
 * Dataset DOI: {DOI}. License: CC BY 4.0.
 */
final class Dataset
{{
    public const VERSION = '{VERSION}';
    public const DOI = '{DOI}';
    public const CONCEPT_DOI = '{CDOI}';
    public const HOMEPAGE = '{HOME}';
    public const QUESTIONS_TABLE = 'einbuergerungstest_fragen_offiziell';
    public const TABLES = [{tables_php}];

    /** @var array<string, list<array<string, string>>> */
    private static array $cache = [];

    public static function dataDir(): string
    {{
        return dirname(__DIR__) . '/data';
    }}

    public static function rawCsv(string $name): string
    {{
        $name = preg_replace('/\\.csv$/', '', $name);
        if (!in_array($name, self::TABLES, true)) {{
            throw new InvalidArgumentException("unknown table: $name");
        }}
        return (string) file_get_contents(self::dataDir() . "/$name.csv");
    }}

    /** @return list<array<string, string>> */
    public static function table(string $name): array
    {{
        $name = (string) preg_replace('/\\.csv$/', '', $name);
        if (!isset(self::$cache[$name])) {{
            self::rawCsv($name);
            $fh = fopen(self::dataDir() . "/$name.csv", 'r');
            $header = fgetcsv($fh, null, ',', '"', '');
            $rows = [];
            while (($r = fgetcsv($fh, null, ',', '"', '')) !== false) {{
                if ($r === [null]) {{
                    continue;
                }}
                $rows[] = array_combine($header, array_pad(array_map('strval', $r), count($header), ''));
            }}
            fclose($fh);
            self::$cache[$name] = $rows;
        }}
        return self::$cache[$name];
    }}

    /** @return list<array<string, string>> */
    public static function questions(?string $bundesland = null): array
    {{
        $rows = self::table(self::QUESTIONS_TABLE);
        if ($bundesland === null) {{
            return $rows;
        }}
        $key = mb_strtolower(trim($bundesland));
        if (in_array($key, ['bundesweit', 'allgemein', 'i'], true)) {{
            return array_values(array_filter($rows, fn ($r) => $r['teil'] === 'I'));
        }}
        $sel = array_values(array_filter($rows, fn ($r) => mb_strtolower($r['bundesland']) === $key));
        if ($sel === []) {{
            throw new InvalidArgumentException("unknown Bundesland: $bundesland");
        }}
        return $sel;
    }}

    /** @return array<string, string>|null */
    public static function question(string $frageId): ?array
    {{
        foreach (self::table(self::QUESTIONS_TABLE) as $r) {{
            if ($r['frage_id'] === $frageId) {{
                return $r;
            }}
        }}
        return null;
    }}

    /** @return list<string> */
    public static function bundeslaender(): array
    {{
        $l = array_values(array_unique(array_filter(array_column(self::table(self::QUESTIONS_TABLE), 'bundesland'))));
        sort($l);
        return $l;
    }}
}}
''')
    w(os.path.join(d, 'tests/smoke.php'), '''<?php
require __DIR__ . '/../src/Dataset.php';
use NesraVomigarbi\\EinbuergerungstestDeutschland\\Dataset;
assert(count(Dataset::questions()) === 460) || exit(1);
assert(count(Dataset::questions('Bayern')) === 10) || exit(1);
assert(count(Dataset::questions('bundesweit')) === 300) || exit(1);
assert(count(Dataset::bundeslaender()) === 16) || exit(1);
assert(Dataset::question('DE-ALLG-001')['teil'] === 'I') || exit(1);
foreach (Dataset::TABLES as $t) { if (!Dataset::table($t)) exit(1); }
echo "ok\\n";
''')
    w(os.path.join(d, '.gitignore'), 'vendor/\ncomposer.lock\n')

if __name__ == '__main__':
    import sys
    python(os.path.join(PKG, 'python'))
    npm(os.path.join(PKG, 'npm')); rust(os.path.join(PKG, 'rust')); ruby(os.path.join(PKG, 'ruby')); php(os.path.join(PKG, 'php'))
    print('written', TABLES)
