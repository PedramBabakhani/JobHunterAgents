from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_starts():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "dashboard.py"))
    app.run()
    assert not app.exception
    assert len(app.metric) == 4
    app.sidebar.radio[0].set_value("Settings").run()
    assert not app.exception
    assert app.title[0].value == "Search preferences"
