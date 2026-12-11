import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from ai_engineering.search import search_csv

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "vectors.csv"


class SearchTests(unittest.TestCase):
    def fixture(self, content):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "vectors.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_cosine_and_deterministic_tie(self):
        report = search_csv(DEMO, [1, 0], k=2)
        self.assertEqual(report["candidate_count"], 5)
        self.assertEqual(report["features"], ["x", "y"])
        self.assertEqual(report["results"], [
            {"id": "aligned", "score": 1.0}, {"id": "same-direction", "score": 1.0},
        ])

    def test_euclidean_and_large_k(self):
        report = search_csv(DEMO, [1, 0], k=100, metric="euclidean")
        self.assertEqual(report["results"][0], {"id": "near", "score": 1.0})
        self.assertEqual(len(report["results"]), 5)

    def test_empty_dataset_and_query_errors(self):
        path = self.fixture("id,x,y\n")
        self.assertEqual(search_csv(path, [1, 0])["results"], [])
        for query, options in (([1], {}), ([0, 0], {}), ([float("nan"), 1], {}),
                               ([1, 0], {"k": 0}), ([1, 0], {"metric": "unknown"})):
            with self.subTest(query=query, options=options), self.assertRaises(ValueError):
                search_csv(path, query, **options)

    def test_invalid_rows_include_position(self):
        for record in ("a,1,0", ",1,0", "b,inf,0", "b,,0", "b,0,0"):
            path = self.fixture(f"id,x,y\na,1,0\n{record}\n")
            with self.subTest(record=record), self.assertRaisesRegex(ValueError, "Data row 2"):
                search_csv(path, [1, 0], k=1)

    def test_wrong_header_and_zero_euclidean(self):
        with self.assertRaises(ValueError):
            search_csv(self.fixture("x,id\n1,a\n"), [1])
        path = self.fixture("id,x\na,0\n")
        self.assertEqual(search_csv(path, [0], metric="euclidean")["results"][0]["score"], 0)

    def test_cli(self):
        command = [sys.executable, "-m", "ai_engineering", "search", str(DEMO)]
        success = subprocess.run(command + ["1", "0", "--k", "1"], cwd=ROOT,
                                 capture_output=True, text=True)
        self.assertEqual(success.returncode, 0)
        self.assertEqual(json.loads(success.stdout)["results"][0]["id"], "aligned")
        failure = subprocess.run(command + ["1"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(failure.returncode, 2)
        self.assertEqual(failure.stdout, "")
        self.assertIn("Expected 2 query coordinates", failure.stderr)
