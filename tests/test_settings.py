from jobhunter.settings import SearchSettings


def test_search_defaults():
    settings = SearchSettings()
    assert settings.location == "Berlin"
    assert settings.remote == "Remote from Germany"
    assert "Junior" in settings.seniority
    assert "Academia" in settings.sectors
