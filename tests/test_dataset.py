import einbuergerungstest_deutschland as ed


def test_counts():
    assert len(ed.questions()) == 460
    assert len(ed.questions("bundesweit")) == 300
    assert len(ed.questions("Bayern")) == 10
    assert len(ed.bundeslaender()) == 16
    assert ed.question("DE-ALLG-001")["teil"] == "I"
    for name in ed.TABLES:
        assert ed.table(name)
