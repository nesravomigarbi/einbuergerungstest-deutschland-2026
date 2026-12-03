# frozen_string_literal: true

require_relative "lib/einbuergerungstest_deutschland/version"

Gem::Specification.new do |spec|
  spec.name = "einbuergerungstest_deutschland"
  spec.version = EinbuergerungstestDeutschland::VERSION
  spec.authors = ["Nesra Vomigarbi"]

  spec.summary = "Official Einbürgerungstest / Leben in Deutschland question catalogue (460 questions) and Destatis naturalisation statistics 2025 as CSV."
  spec.description = <<~TEXT
    Bundles all 460 questions of the official BAMF catalogue for the
    Einbürgerungstest and the test "Leben in Deutschland" (300 nationwide,
    160 state-specific), the EinbTestV test rules, BAMF test results 2009–2025
    and Destatis naturalisation statistics as CSV files. Answers are not included.
    Dataset DOI: 10.5281/zenodo.24777935.
  TEXT
  spec.homepage = "https://einbuergerungstest-pruefung.de/en/"
  spec.license = "CC-BY-4.0"
  spec.required_ruby_version = ">= 2.7.0"

  spec.metadata["homepage_uri"] = spec.homepage
  spec.metadata["source_code_uri"] = "https://github.com/nesravomigarbi/einbuergerungstest-deutschland-2026"
  spec.metadata["documentation_uri"] = "https://github.com/nesravomigarbi/einbuergerungstest-deutschland-2026/tree/main/packages/ruby"
  spec.metadata["bug_tracker_uri"] = "https://github.com/nesravomigarbi/einbuergerungstest-deutschland-2026/issues"
  spec.metadata["allowed_push_host"] = "https://rubygems.org"

  spec.files = Dir.chdir(__dir__) do
    Dir["lib/**/*", "data/**/*", "LICENSE", "README.md", "CITATION.cff"].select { |path| File.file?(path) }
  end
  spec.require_paths = ["lib"]
  spec.add_dependency "csv", ">= 3.0"
end
