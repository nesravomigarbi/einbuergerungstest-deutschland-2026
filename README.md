# German Naturalisation Test 2026 (Einbürgerungstest / Leben in Deutschland): Official 460-Question Catalogue and Naturalisation Statistics 2025

**Version 1.0.0 · Data checked on 3 December 2026 · License: CC BY 4.0**
**Author:** Nesra Vomigarbi, Einbürgerungstest Prüfung ([einbuergerungstest-pruefung.de](https://einbuergerungstest-pruefung.de/en/))  
**DOI:** [10.5281/zenodo.24777935](https://doi.org/10.5281/zenodo.24777935) (all versions: [10.5281/zenodo.24777934](https://doi.org/10.5281/zenodo.24777934)) · Zenodo record: https://zenodo.org/records/24777935
Einbürgerungstest Prüfung is an independent exam-preparation site. It is not a government service and does not speak for any German authority.

## Summary

People who apply for German citizenship by naturalisation must show knowledge of the legal and social order and the living conditions in Germany. The standard proof is the nationwide *Einbürgerungstest*: one question paper with 33 multiple-choice questions, 60 minutes, at least 17 correct answers (Einbürgerungstestverordnung, § 1). The papers are drawn from an official catalogue that the Federal Office for Migration and Refugees (BAMF) publishes as a PDF. The same catalogue feeds the test "Leben in Deutschland" at the end of the integration course.

This dataset:

1. puts all 460 questions of the catalogue (as of 7 May 2025) in one table: 300 nationwide questions (Teil I) and 160 state-specific questions (Teil II, 10 for each of the 16 Länder), with stable IDs, PDF page numbers and a content key;
2. flags the 25 questions that depend on an image and the 20 rows that share their wording with another question;
3. adds the test rules from the Einbürgerungstestverordnung and BAMF results of the "Leben in Deutschland" test, 2009–2025;
4. adds the official Destatis naturalisation statistics: the long series 1981–2025, and 2025 by Land, former nationality, sex, age, legal basis and length of residence, plus the new 2025 statistics on applications and procedures completed.

Answers are **not** included: the official PDF does not mark the correct answer. Only official sources are used. Derived values are labelled.

## Key figures (calculated from the files)

| | Value |
|---|---|
| Questions in the catalogue | 460 (300 nationwide + 160 state-specific) |
| Distinct question wordings | 447 (the same wording appears in 20 rows, always with different answer options) |
| Questions with images | 25 (20 with image answers, 5 with a photo or image in the question stem) |
| Naturalisations in Germany, 2025 | 333,343 (2024: 292,020; 2021: 131,595) |
| Largest former nationalities, 2025 | Syrien 65,775, Türkei 34,185, Russische Föderation 19,736, Irak 13,792, Afghanistan 10,883 |
| Largest Länder, 2025 | Nordrhein-Westfalen 76,156, Bayern 59,573, Baden-Württemberg 39,790 |
| Naturalisation applications, 2025 | 469,597 |
| Procedures completed, 2025 | 372,127: 333,087 naturalisations, 11,970 rejections, 17,525 withdrawals, 9,542 other |
| Test "Leben in Deutschland", 2025 | 318,633 participants; 285,605 passed with 15+ points; 272,727 with 17+ points (85.6 %, derived) |

## Files

| File | Rows | Content |
|---|---|---|
| `data/einbuergerungstest_fragen_offiziell.csv` | 460 | One row per question of the official catalogue (4 answer options, no answer key) |
| `data/einbuergerungstest_fragenkatalog_uebersicht.csv` | 18 | Questions per section (nationwide + 16 Länder + total) |
| `data/einbuergerungstest_fakten.csv` | 13 | Test rules (EinbTestV) and catalogue facts, each with a source |
| `data/lid_test_ergebnisse_2009_2025.csv` | 33 | BAMF: participants and results of the test "Leben in Deutschland", 2009–2025 |
| `data/bevoelkerung_auslaender_einbuergerungen_1961_2025.csv` | 141 | Destatis 12511-17: population, foreign population and naturalisations, long series |
| `data/einbuergerungen_bundeslaender_2021_2025.csv` | 90 | Destatis 12511-18: naturalisations by Land and from abroad, 2021–2025 |
| `data/einbuergerungen_staatsangehoerigkeit_2021_2025.csv` | 540 | Destatis 12511-19: naturalisations by former nationality, 2021–2025 |
| `data/einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht.csv` | 5,508 | Destatis 12511-24: 2025 by Land × former nationality × sex |
| `data/einbuergerungen_2025_rechtsgrund.csv` | 4,212 | Destatis 12511-25: 2025 by former nationality × sex × legal basis (StAG) |
| `data/einbuergerungen_2025_aufenthaltsdauer.csv` | 756 | Destatis 12511-23: 2025 by former nationality × length of residence |
| `data/einbuergerungen_2025_alter_geschlecht.csv` | 228 | Destatis 12511-21: 2025 by age (single years) × sex |
| `data/antraege_verfahren_einbuergerungen_2025_laender.csv` | 162 | Destatis 12511-b01: applications, procedures completed and naturalisations 2025 by Land × sex |
| `data/verfahrenserledigungen_2025_laender_art.csv` | 270 | Destatis 12511-15: procedures completed 2025 by Land × sex × outcome |
| `data/quellen.csv` | 6 | Source list with URLs and licence notes |
| `metadata.json` | – | Title, description, keywords and citation, reused on every platform |
| `scripts/` | – | Python scripts that rebuild the tables from the raw sources |

All files are UTF-8 CSV with a header row, `\n` line endings and no BOM. Empty cells mean "no value" (see limitations). Booleans are `True`/`False`.

## Column dictionary

### einbuergerungstest_fragen_offiziell.csv
| Column | Description |
|---|---|
| `frage_id` | `DE-ALLG-001`… for the nationwide part, `DE-<Bundesland>-01`… for the state parts: catalogue section plus the question number ("Aufgabe") printed in the PDF |
| `teil`, `bereich` | `I` / `bundesweit` or `II` / `bundesland` |
| `bundesland` | Land for Teil II (empty for Teil I) |
| `aufgabe_nr` | Number of the "Aufgabe" in its section (1–300, or 1–10 per Land) |
| `pdf_seite` | Page of the BAMF PDF where the question starts |
| `frage` | Question text as published. For image answers the suffix `[Antworten sind Abbildungen: Bild 1-4]` is added by us |
| `antwort_a` … `antwort_d` | The four answer options in published order. The PDF does not mark the correct one. For image answers the cells hold `Bild 1`…`Bild 4`; for DE-ALLG-130 the options are the ballot-paper numbers 1–4 |
| `anzahl_antworten` | Always 4 |
| `enthaelt_bild`, `bild_art` | `ja`/`nein`; `antworten` = the answer options are images, `frage` = the question refers to a photo. The images themselves are **not** included |
| `bild_nachweis` | Photo credit or reference printed with the question (e.g. "© Deutscher Bundestag/…", "In Anlehnung an Bundeswahlordnung (BWO), Anlage 26"), moved out of the question text |
| `frage_key` | First 10 hex characters of the SHA-1 of the normalised question text (lower case, only letters and digits) |
| `gleicher_fragetext_in` | IDs of other rows with the same question text (the answer options differ) |
| `stand_katalog`, `quelle_url`, `abgerufen_am` | Provenance |

### einbuergerungstest_fragenkatalog_uebersicht.csv
`bereich`, `bundesland`, `teil`, `anzahl_fragen`, `davon_mit_bild`, `fragen_pro_fragebogen` (30 nationwide + 3 state-specific = 33), `erste_frage_id`, `letzte_frage_id`, `quelle`, `abgerufen_am`.

### einbuergerungstest_fakten.csv
`fakt_id`, `beschreibung`, `wert`, `einheit`, `bezug`, `quelle`, `quelle_url`, `hinweis`, `abgerufen_am`.

### lid_test_ergebnisse_2009_2025.csv
`jahr` (2009–2015 are summed in the source), `gruppe` / `gruppe_code` (`intern`, `extern`, `summe`), `teilnehmende`, `bestanden_15_oder_mehr`, `bestanden_prozent_15_oder_mehr_veroeffentlicht` (as printed by BAMF), `darunter_15_16_punkte` and `darunter_17_oder_mehr_punkte` (only published for 2021–2025), `anteil_17_oder_mehr_prozent_berechnet` (derived: 17+ divided by participants), `quelle`, `quelle_url`, `abgerufen_am`. 17 points are the threshold for naturalisation, 15 for the integration-course proof. The figures describe the test "Leben in Deutschland", not the Einbürgerungstest itself; BAMF publishes no separate pass rate for the Einbürgerungstest.

### Destatis tables
All Destatis files keep the published category labels, which Destatis writes in ASCII (`Tuerkei`, `Thueringen`, `Einbuergerungen_aus_dem_Ausland`). Added columns: `bundesland` (the same Land name with umlauts), `ist_aggregat` (`True` for continent, EU or total rows that have no nationality key), `quelle_tabelle` (table number in the Destatis report). `staatsangehoerigkeitsschluessel` is the Destatis nationality key; it is empty where the source says `Kein_Staatsangehoerigkeitsschluessel`. `geschlecht` is `Insgesamt`, `Maennlich` or `Weiblich`.

## Method

- **Catalogue:** the BAMF PDF (191 pages, "Stand: 07.05.2025") was converted with `pdftotext` and parsed with `scripts/parse_bamf.py`. Each "Aufgabe" block gives the question and four options; two checkbox glyph styles occur in the PDF and both are handled. Checks: 300 nationwide questions numbered 1–300 without gaps, 16 × 10 state questions numbered 1–10, every question has exactly 4 options, no page footers or checkbox glyphs left in the text, all IDs unique.
- **Cross-check against the legal text:** 390 of the 460 question texts also appear word for word in Anlage 1 of the consolidated EinbTestV at gesetze-im-internet.de. The remaining 70 differ in details, for example gender forms ("Ausländer / Ausländerinnen" instead of "Ausländerinnen/Ausländer") or changed wording; we did not trace every difference. The consolidated legal text may lag behind the 2025 catalogue. We use the BAMF PDF as the current version.
- **Destatis tables:** the "CSV-Tabellen" sheets of the Statistischer Bericht (Excel file) were read with openpyxl. Padding spaces were trimmed, `.` ("Kein Wert vorhanden") became an empty cell, dates became ISO, and a cell truncated in the source (`Einbuergerungen_aus_dem_`, 2025) was completed to `Einbuergerungen_aus_dem_Ausland` (value 11,515; it matches Ausland / Insgesamt in table 12511-b01). No figure was changed.
- **BAMF test results:** typed from tables V-1 and V-2 of the BAMF report and validated: intern + extern = Summe, 15–16 points + 17+ points = passed, and the percentages recompute to the published ones within 0.1 point.
- **Consistency checks:** `_raw/consistency_report.txt` in the build folder lists every cross-table check. Most match exactly. A few sums differ by 1–10 persons (see limitations).

## Known limitations

- Answers are not included. The official catalogue does not mark them, and the real test papers (100 papers drawn from the catalogue) are not published.
- Images (coats of arms, EU flag, ballot papers, press photos) are not reproduced. 25 questions need the PDF to be answered; five of them carry press-photo credits (Deutscher Bundestag, Bundesregierung), which are kept in `bild_nachweis`.
- The PDF notes that wording of single questions and answers can differ slightly from the original test questions.
- 20 rows share their wording with another row (7 wordings, for example "Welches Bundesland ist ein Stadtstaat?" with different options). They are kept as published.
- **Destatis totals are not additive.** From 2025 Destatis protects results with the cell-key method (each result may be slightly changed at random); for 2018–2024 it used rounding to multiples of five. Destatis states that totals can differ from the sum of the cells. In this dataset, for example, the 16 Länder plus "from abroad" sum to 333,345 in 2025 against a published total of 333,343, and the ages in table 12511-21 sum to 333,350. We publish the figures as printed and do not adjust them.
- The length-of-residence table (12511-23) shows 321,829 as its total for 2025, not 333,343. Destatis does not explain the gap in the report; it is close to the 333,343 minus 11,515 naturalisations from abroad, but that is our observation, not a statement by Destatis.
- 2019 shows 128,905 naturalisations in total but 61,560 men + 67,340 women = 128,900 (as published).
- The application statistics are new in 2025 (reform of the nationality law 2024). Destatis warns of possible under-recording of applications for technical reasons.
- Long series: 1981–1989 are for the former federal territory (`Frueheres_Bundesgebiet`), 1990 onwards for Germany. Population and foreign-population columns are filled only for the reference dates Destatis lists (see `stichtag_oder_jahr`).
- The Destatis report was published on 3 June 2026; table 12511-15 was corrected on 23 November 2026. This dataset uses the version downloaded on 2026-12-03.

## Sources

All checked on 3 December 2026.

1. BAMF, *Gesamtfragenkatalog zum Test „Leben in Deutschland“ und zum „Einbürgerungstest“*, Stand 07.05.2025. Page: https://www.bamf.de/SharedDocs/Anlagen/DE/Integration/Einbuergerung/gesamtfragenkatalog-lebenindeutschland.html · PDF: https://www.bamf.de/SharedDocs/Anlagen/DE/Integration/Einbuergerung/gesamtfragenkatalog-lebenindeutschland.pdf?__blob=publicationFile
2. *Einbürgerungstestverordnung (EinbTestV)*, Anlage 1 (Gesamtkatalog) and §§ 1–4, https://www.gesetze-im-internet.de/einbtestv/BJNR164900008.html
3. Statistisches Bundesamt (Destatis), *Statistischer Bericht – Einbürgerungsstatistiken: Antragstellungen, Verfahrenserledigungen, Einbürgerungen 2025* (EVAS 12511, article no. 2010210257005), https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Migration-Integration/Publikationen/Downloads-Migration/statistischer-bericht-einbuergerungen-2010210257005.html · Excel: https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Migration-Integration/Publikationen/Downloads-Migration/statistischer-bericht-einbuergerungen-2010210257005.xlsx?__blob=publicationFile&v=5
4. Destatis, *Copyright für Datenbank Genesis-Online* (Datenlizenz Deutschland – Namensnennung – Version 2.0), https://www.destatis.de/DE/Service/Impressum/copyright-genesis-online.html · licence text: https://www.govdata.de/dl-de/by-2-0
5. BAMF, *Bericht zur Integrationskursgeschäftsstatistik für das Jahr 2025* (Abfragestand 1 April 2026), tables V-1 and V-2, https://www.bamf.de/SharedDocs/Anlagen/DE/Statistik/Integrationskurszahlen/Bundesweit/2025-integrationskursgeschaeftsstatistik_bund.pdf?__blob=publicationFile&v=2

## License and citation

The compilation, keys, flags and derived tables are released under **CC BY 4.0**.

- Question texts are part of Anlage 1 to the Einbürgerungstestverordnung, an official work without copyright protection under § 5 Abs. 1 UrhG. BAMF publishes the catalogue as a PDF; we cite BAMF as the publisher.
- Destatis figures: © Statistisches Bundesamt (Destatis), 2026. Reproduction and distribution, also in part, are permitted with source attribution (Impressum of the Statistischer Bericht). For GENESIS-Online data Destatis uses the Datenlizenz Deutschland – Namensnennung – Version 2.0 (dl-de/by-2-0). The data here were reformatted and the tables selected by us; values were not changed. Datenquelle: Statistisches Bundesamt (Destatis), Statistischer Bericht Einbürgerungsstatistiken 2025, abgerufen am 2026-12-03, Datenlizenz by-2-0, eigene Darstellung.
- BAMF figures (test results) are facts quoted with attribution; the BAMF report text itself is not reproduced. BAMF pages carry a general copyright notice, so check the BAMF terms if you reuse the report beyond these figures.

> Vomigarbi, N. (2026). *German Naturalisation Test 2026 (Einbürgerungstest / Leben in Deutschland): Official 460-Question Catalogue and Naturalisation Statistics 2025* (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24777935

Interactive practice tool built on this dataset: [Einbürgerungstest Prüfung](https://einbuergerungstest-pruefung.de/en/)

Interaktives Übungstool auf Basis dieser Daten: [Einbürgerungstest Prüfung](https://einbuergerungstest-pruefung.de/)

## Also available on

- [Zenodo (DOI 10.5281/zenodo.24777935)](https://doi.org/10.5281/zenodo.24777935)
- [Figshare (DOI 10.6084/m9.figshare.35204380)](https://doi.org/10.6084/m9.figshare.35204380)
- [Mendeley Data (DOI 10.17632/jnc6hw9n46.1)](https://doi.org/10.17632/jnc6hw9n46.1)
- [Hugging Face](https://huggingface.co/datasets/examen-civique-test/einbuergerungstest-deutschland-2026)
- [Kaggle](https://www.kaggle.com/datasets/nesravomigarbi/german-naturalisation-test-2026-and-statistics)
- [DoltHub](https://www.dolthub.com/repositories/examen-civique-test/einbuergerungstest-de-2026)
- [Wikidata (Q142367545)](https://www.wikidata.org/wiki/Q142367545)
- [Observable](https://observablehq.com/@examen-civique-test/germany-naturalisations-2010-2025-and-the-einbuergerungstest-2026)
- [Tableau Public](https://public.tableau.com/app/profile/nesra.vomigarbi/viz/Germanynaturalisations2010-2025-Einbuergerungstestdataset/Sheet1)

## Code packages

The same CSV files are bundled, unchanged, in small loader packages (all CC BY 4.0, version 1.0.0):

| Language | Package | Source |
|---|---|---|
| Python | `pip install einbuergerungstest-deutschland` | `pyproject.toml`, `src/` |
| JavaScript | `npm install einbuergerungstest-deutschland` | `packages/npm` |
| Rust | `cargo add einbuergerungstest-deutschland` | `packages/rust` |
| Ruby | `gem install einbuergerungstest_deutschland` | `packages/ruby` |
| PHP | `composer require nesravomigarbi/einbuergerungstest-deutschland` | [einbuergerungstest-deutschland-php](https://github.com/nesravomigarbi/einbuergerungstest-deutschland-php) |
