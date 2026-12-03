# einbuergerungstest-deutschland

Official Einbürgerungstest / Leben in Deutschland question catalogue (460 questions) and Destatis naturalisation statistics 2025 as CSV.

Data package for the dataset *German Naturalisation Test 2026 (Einbürgerungstest / Leben in Deutschland): Official 460-Question Catalogue and Naturalisation Statistics 2025* (version 1.0.0).

- **DOI:** [10.5281/zenodo.24777935](https://doi.org/10.5281/zenodo.24777935) (all versions: [10.5281/zenodo.24777934](https://doi.org/10.5281/zenodo.24777934))
- **Zenodo:** https://zenodo.org/records/24777935
- **Source repository:** https://github.com/nesravomigarbi/einbuergerungstest-deutschland-2026
- **License:** CC BY 4.0 (see `LICENSE`)

It bundles all 460 questions of the official BAMF catalogue (as of 7 May 2025: 300 nationwide and 160 state-specific, 10 per Land), the test rules from the Einbürgerungstestverordnung, BAMF results of the test "Leben in Deutschland" 2009–2025, and Destatis naturalisation statistics (1961–2025 series and 2025 detail tables). The correct answers are **not** included, because the official PDF does not mark them. Images from image questions are not included.

## Install

```bash
cargo add einbuergerungstest-deutschland
```

## Usage

```rust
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
```

`questions()` returns every question; with a Land name it returns the 10 state questions of that Land. Every value is a string exactly as in the CSV files.

## Tables

- `antraege_verfahren_einbuergerungen_2025_laender`
- `bevoelkerung_auslaender_einbuergerungen_1961_2025`
- `einbuergerungen_2025_alter_geschlecht`
- `einbuergerungen_2025_aufenthaltsdauer`
- `einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht`
- `einbuergerungen_2025_rechtsgrund`
- `einbuergerungen_bundeslaender_2021_2025`
- `einbuergerungen_staatsangehoerigkeit_2021_2025`
- `einbuergerungstest_fakten`
- `einbuergerungstest_fragen_offiziell`
- `einbuergerungstest_fragenkatalog_uebersicht`
- `lid_test_ergebnisse_2009_2025`
- `quellen`
- `verfahrenserledigungen_2025_laender_art`

Column descriptions and sources are in the [dataset README](https://github.com/nesravomigarbi/einbuergerungstest-deutschland-2026#readme).

## Sources

BAMF (Gesamtfragenkatalog zum Test „Leben in Deutschland“ und zum „Einbürgerungstest“; Integrationskursgeschäftsstatistik 2025), Einbürgerungstestverordnung (Anlage 1), Statistisches Bundesamt (Destatis), Statistischer Bericht Einbürgerungsstatistiken 2025, Datenlizenz Deutschland – Namensnennung – Version 2.0. The package is independent and not affiliated with any German authority.

## Citation

> Vomigarbi, N. (2026). German Naturalisation Test 2026 (Einbürgerungstest / Leben in Deutschland): Official 460-Question Catalogue and Naturalisation Statistics 2025 (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24777935

Interactive practice tool built on this dataset: [Einbürgerungstest Prüfung](https://einbuergerungstest-pruefung.de/en/)
