"""Automated dashboard integration tests."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "dashboard.py"


def test_dashboard_starts(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'test_dashboard.db'}"
    monkeypatch.setenv("DATABASE_URL", database_url)

    app = AppTest.from_file(str(APP_PATH), default_timeout=30)
    app.run()

    assert not app.exception
    assert app.title[0].value == "Career Intelligence Workspace"


def test_live_discovery_page(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'test_discovery.db'}"
    monkeypatch.setenv("DATABASE_URL", database_url)

    app = AppTest.from_file(str(APP_PATH), default_timeout=30)
    app.run()

    app.sidebar.radio[0].set_value("Live Discovery").run()

    assert not app.exception
    assert app.title[0].value == "Live Job Discovery"


def test_source_management_page(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'test_sources.db'}"
    monkeypatch.setenv("DATABASE_URL", database_url)

    app = AppTest.from_file(str(APP_PATH), default_timeout=30)
    app.run()

    app.sidebar.radio[0].set_value("Source Management").run()

    assert not app.exception
    assert app.title[0].value == "Source Management"
