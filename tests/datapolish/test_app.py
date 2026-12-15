from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_demo_ui_loads_and_applies_duplicate_removal():
    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "apps/datapolish/app.py").run(timeout=20)
    assert not app.exception
    assert app.metric[0].value == "1000"
    duplicate = next(widget for widget in app.checkbox if widget.label == "Remove duplicate rows")
    duplicate.check().run(timeout=20)
    assert not app.exception
    comparison = app.dataframe[1].value
    assert comparison.loc["rows", "after"] == 980
