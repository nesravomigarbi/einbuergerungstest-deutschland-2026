//! Official Einbürgerungstest / Leben in Deutschland question catalogue (460 questions) and Destatis naturalisation statistics 2025 as CSV.
//!
//! Dataset DOI: [10.5281/zenodo.24777935](https://doi.org/10.5281/zenodo.24777935). License: CC BY 4.0.
//! Every value is returned as a string exactly as in the bundled CSV files.

use std::collections::BTreeMap;

pub const VERSION: &str = "1.0.0";
pub const DOI: &str = "10.5281/zenodo.24777935";
pub const CONCEPT_DOI: &str = "10.5281/zenodo.24777934";
pub const HOMEPAGE: &str = "https://einbuergerungstest-pruefung.de/en/";
pub const QUESTIONS_TABLE: &str = "einbuergerungstest_fragen_offiziell";

/// One CSV row: column name to value.
pub type Row = BTreeMap<String, String>;

const FILES: &[(&str, &str)] = &[
    ("antraege_verfahren_einbuergerungen_2025_laender", include_str!("../data/antraege_verfahren_einbuergerungen_2025_laender.csv")),
    ("bevoelkerung_auslaender_einbuergerungen_1961_2025", include_str!("../data/bevoelkerung_auslaender_einbuergerungen_1961_2025.csv")),
    ("einbuergerungen_2025_alter_geschlecht", include_str!("../data/einbuergerungen_2025_alter_geschlecht.csv")),
    ("einbuergerungen_2025_aufenthaltsdauer", include_str!("../data/einbuergerungen_2025_aufenthaltsdauer.csv")),
    ("einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht", include_str!("../data/einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht.csv")),
    ("einbuergerungen_2025_rechtsgrund", include_str!("../data/einbuergerungen_2025_rechtsgrund.csv")),
    ("einbuergerungen_bundeslaender_2021_2025", include_str!("../data/einbuergerungen_bundeslaender_2021_2025.csv")),
    ("einbuergerungen_staatsangehoerigkeit_2021_2025", include_str!("../data/einbuergerungen_staatsangehoerigkeit_2021_2025.csv")),
    ("einbuergerungstest_fakten", include_str!("../data/einbuergerungstest_fakten.csv")),
    ("einbuergerungstest_fragen_offiziell", include_str!("../data/einbuergerungstest_fragen_offiziell.csv")),
    ("einbuergerungstest_fragenkatalog_uebersicht", include_str!("../data/einbuergerungstest_fragenkatalog_uebersicht.csv")),
    ("lid_test_ergebnisse_2009_2025", include_str!("../data/lid_test_ergebnisse_2009_2025.csv")),
    ("quellen", include_str!("../data/quellen.csv")),
    ("verfahrenserledigungen_2025_laender_art", include_str!("../data/verfahrenserledigungen_2025_laender_art.csv")),
];

/// Names of all bundled tables (CSV file names without `.csv`).
pub fn tables() -> Vec<&'static str> {
    FILES.iter().map(|(n, _)| *n).collect()
}

/// One bundled CSV file as text.
pub fn raw_csv(name: &str) -> Option<&'static str> {
    let name = name.strip_suffix(".csv").unwrap_or(name);
    FILES.iter().find(|(n, _)| *n == name).map(|(_, t)| *t)
}

fn parse_csv(text: &str) -> Vec<Vec<String>> {
    let mut rows = Vec::new();
    let mut row = Vec::new();
    let mut field = String::new();
    let mut in_quotes = false;
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {
        if in_quotes {
            if c == '"' {
                if chars.peek() == Some(&'"') {
                    field.push('"');
                    chars.next();
                } else {
                    in_quotes = false;
                }
            } else {
                field.push(c);
            }
        } else {
            match c {
                '"' => in_quotes = true,
                ',' => row.push(std::mem::take(&mut field)),
                '\n' => {
                    row.push(std::mem::take(&mut field));
                    rows.push(std::mem::take(&mut row));
                }
                '\r' => {}
                _ => field.push(c),
            }
        }
    }
    if !field.is_empty() || !row.is_empty() {
        row.push(field);
        rows.push(row);
    }
    rows
}

/// One bundled CSV file parsed into rows.
pub fn table(name: &str) -> Option<Vec<Row>> {
    let mut rows = parse_csv(raw_csv(name)?).into_iter();
    let header = rows.next()?;
    Some(
        rows.map(|r| {
            header
                .iter()
                .enumerate()
                .map(|(i, h)| (h.clone(), r.get(i).cloned().unwrap_or_default()))
                .collect()
        })
        .collect(),
    )
}

/// All 460 catalogue questions (`None`), the 300 nationwide ones (`Some("bundesweit")`)
/// or the 10 state questions of one Land (e.g. `Some("Bayern")`).
pub fn questions(bundesland: Option<&str>) -> Vec<Row> {
    let rows = table(QUESTIONS_TABLE).unwrap_or_default();
    match bundesland {
        None => rows,
        Some(land) => {
            let key = land.trim().to_lowercase();
            if key == "bundesweit" || key == "allgemein" || key == "i" {
                rows.into_iter().filter(|r| r["teil"] == "I").collect()
            } else {
                rows.into_iter().filter(|r| r["bundesland"].to_lowercase() == key).collect()
            }
        }
    }
}

/// One question by ID, e.g. `"DE-ALLG-001"`.
pub fn question(frage_id: &str) -> Option<Row> {
    questions(None).into_iter().find(|r| r["frage_id"] == frage_id)
}

/// The 16 Länder with state-specific questions.
pub fn bundeslaender() -> Vec<String> {
    let mut v: Vec<String> = questions(None).into_iter().map(|r| r["bundesland"].clone()).filter(|s| !s.is_empty()).collect();
    v.sort();
    v.dedup();
    v
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counts() {
        assert_eq!(questions(None).len(), 460);
        assert_eq!(questions(Some("bundesweit")).len(), 300);
        assert_eq!(questions(Some("Bayern")).len(), 10);
        assert_eq!(bundeslaender().len(), 16);
        assert_eq!(question("DE-ALLG-001").unwrap()["teil"], "I");
        for t in tables() {
            assert!(!table(t).unwrap().is_empty());
        }
    }
}
