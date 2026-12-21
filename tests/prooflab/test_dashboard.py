"""Smoke test the actual Streamlit UI, when the optional dependency is installed."""
from pathlib import Path
import unittest

try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None


@unittest.skipIf(AppTest is None, "Install the dashboard requirements")
class DashboardTests(unittest.TestCase):
    def test_saved_report_and_filter(self):
        root = Path(__file__).resolve().parents[2]
        app = AppTest.from_file(str(root / "apps/prooflab/app.py")).run(timeout=20)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "PASS")
        self.assertEqual(app.metric[1].value, "110/120")
        app.selectbox[1].select("rag").run(timeout=20)
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox[1].value, "rag")
