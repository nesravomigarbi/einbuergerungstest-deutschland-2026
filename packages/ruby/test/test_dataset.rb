# frozen_string_literal: true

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
