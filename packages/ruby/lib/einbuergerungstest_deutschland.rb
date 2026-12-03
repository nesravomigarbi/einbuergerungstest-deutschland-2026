# frozen_string_literal: true

require "csv"
require_relative "einbuergerungstest_deutschland/version"

# Official Einbürgerungstest / Leben in Deutschland question catalogue (460 questions) and Destatis naturalisation statistics 2025 as CSV.
module EinbuergerungstestDeutschland
  DOI = "10.5281/zenodo.24777935"
  CONCEPT_DOI = "10.5281/zenodo.24777934"
  HOMEPAGE = "https://einbuergerungstest-pruefung.de/en/"
  TABLES = ["antraege_verfahren_einbuergerungen_2025_laender", "bevoelkerung_auslaender_einbuergerungen_1961_2025", "einbuergerungen_2025_alter_geschlecht", "einbuergerungen_2025_aufenthaltsdauer", "einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht", "einbuergerungen_2025_rechtsgrund", "einbuergerungen_bundeslaender_2021_2025", "einbuergerungen_staatsangehoerigkeit_2021_2025", "einbuergerungstest_fakten", "einbuergerungstest_fragen_offiziell", "einbuergerungstest_fragenkatalog_uebersicht", "lid_test_ergebnisse_2009_2025", "quellen", "verfahrenserledigungen_2025_laender_art"].freeze
  QUESTIONS_TABLE = "einbuergerungstest_fragen_offiziell"
  DATA_DIR = File.expand_path("../data", __dir__)

  module_function

  def raw_csv(name)
    name = name.to_s.delete_suffix(".csv")
    raise ArgumentError, "unknown table: #{name}" unless TABLES.include?(name)

    File.read(File.join(DATA_DIR, "#{name}.csv"), encoding: "UTF-8")
  end

  def table(name)
    @cache ||= {}
    key = name.to_s.delete_suffix(".csv")
    @cache[key] ||= CSV.parse(raw_csv(key), headers: true).map(&:to_h).freeze
    @cache[key].map(&:dup)
  end

  def questions(bundesland: nil)
    rows = table(QUESTIONS_TABLE)
    return rows if bundesland.nil?

    key = bundesland.strip.downcase
    return rows.select { |r| r["teil"] == "I" } if %w[bundesweit allgemein i].include?(key)

    sel = rows.select { |r| r["bundesland"].to_s.downcase == key }
    raise ArgumentError, "unknown Bundesland: #{bundesland}" if sel.empty?

    sel
  end

  def question(frage_id)
    table(QUESTIONS_TABLE).find { |r| r["frage_id"] == frage_id }
  end

  def bundeslaender
    table(QUESTIONS_TABLE).map { |r| r["bundesland"] }.compact.reject(&:empty?).uniq.sort
  end
end
