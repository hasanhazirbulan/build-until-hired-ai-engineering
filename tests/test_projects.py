import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from ai_engineering import maths
from ai_engineering.inspector import inspect_csv
from ai_engineering.validation import validate_csv

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


class DatasetTests(unittest.TestCase):
    def csv(self, content):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "data.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_inspect_demo(self):
        result = inspect_csv(EXAMPLES / "customers.csv", "churn")
        self.assertEqual(result["row_count"], 4)
        self.assertEqual(result["columns"]["income"]["missing"], 1)
        self.assertEqual(result["columns"]["age"]["max"], 51)
        self.assertEqual(result["target"]["classes"]["yes"]["fraction"], 0.25)

    def test_empty_and_duplicate_rows(self):
        result = inspect_csv(self.csv("a,b\n1,\n1,\n"), "b")
        self.assertEqual(result["duplicate_rows"], 1)
        self.assertEqual(result["columns"]["b"]["type"], "unknown")
        self.assertEqual(result["target"]["classes"], {})
        self.assertEqual(inspect_csv(self.csv("a\n"))["row_count"], 0)

    def test_malformed_csv(self):
        for content in ("a,a\n1,2\n", "a,b\n1\n", "", 'a\n"unterminated'):
            with self.subTest(content=content), self.assertRaises(Exception) as error:
                inspect_csv(self.csv(content))
            self.assertIn(type(error.exception).__name__, {"ValueError", "Error"})

    def test_bom_and_quoted_cells(self):
        data = self.csv('\ufeffid,label\n1,"a,b"\n')
        self.assertEqual(inspect_csv(data, "label")["target"]["classes"]["a,b"]["count"], 1)
        with self.assertRaises(ValueError):
            inspect_csv(data, "absent")

    def test_schema_example(self):
        schema = json.loads((EXAMPLES / "customers.schema.json").read_text())
        self.assertTrue(validate_csv(EXAMPLES / "customers.csv", schema)["valid"])
        report = validate_csv(EXAMPLES / "customers-invalid.csv", schema)
        self.assertFalse(report["valid"])
        self.assertEqual(len(report["errors"]), 9)
        self.assertIn({"row": 2, "column": "id", "code": "unique"}, report["errors"])

    def test_header_and_optional_values(self):
        schema = {"columns": {"a": {"type": "integer", "required": True},
                              "b": {"type": "boolean"}}}
        self.assertEqual(validate_csv(self.csv("b,c\n,1\n"), schema)["errors"], [
            {"row": None, "column": "a", "code": "missing_column"},
            {"row": None, "column": "c", "code": "extra_column"},
        ])

    def test_invalid_schema_and_nonfinite_cell(self):
        for rules in ({"type": []}, {"type": "string", "min": 1},
                      {"type": "integer", "min": 2, "max": 1},
                      {"type": "integer", "allowed": [True]}):
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                validate_csv(self.csv("a\n1\n"), {"columns": {"a": rules}})
        schema = {"columns": {"a": {"type": "number"}}}
        self.assertEqual(validate_csv(self.csv("a\ninf\n"), schema)["errors"][0]["code"], "type")


class MathTests(unittest.TestCase):
    def test_statistics(self):
        self.assertEqual(maths.mean(iter([1, 2, 3])), 2)
        self.assertAlmostEqual(maths.variance([1, 2, 3]), 2 / 3)
        self.assertEqual(maths.variance([1, 2, 3], sample=True), 1)
        self.assertAlmostEqual(maths.stddev([1, 2, 3]), math.sqrt(2 / 3))

    def test_scaling(self):
        self.assertEqual(maths.minmax([-1e308, 0, 1e308]), (0, 0.5, 1))
        self.assertEqual(maths.minmax([2, 2]), (0, 0))
        self.assertEqual(maths.zscore([2, 2]), (0, 0))
        scaled = maths.zscore([1, 2, 3])
        self.assertAlmostEqual(maths.mean(scaled), 0)
        self.assertAlmostEqual(maths.variance(scaled), 1)

    def test_vector_operations(self):
        self.assertEqual(maths.dot([1, 2], [3, 4]), 11)
        self.assertEqual(maths.euclidean([0, 0], [3, 4]), 5)
        self.assertAlmostEqual(maths.cosine([2, 2], [-4, -4]), -1)
        self.assertAlmostEqual(maths.cosine([1, 0], [0, 1]), 0)
        self.assertAlmostEqual(maths.cosine([1e308, 1e308], [1e-308, 1e-308]), 1)

    def test_invalid_inputs(self):
        for function, args in ((maths.mean, ([],)), (maths.mean, ([math.nan],)),
                               (maths.dot, ([1], [1, 2])),
                               (maths.cosine, ([0], [1]))):
            with self.subTest(function=function), self.assertRaises(ValueError):
                function(*args)
        with self.assertRaises(ValueError):
            maths.variance([1], sample=True)


class CliTests(unittest.TestCase):
    def run_cli(self, *arguments):
        return subprocess.run([sys.executable, "-m", "ai_engineering", *arguments],
                              cwd=ROOT, capture_output=True, text=True)

    def test_exit_codes_and_streams(self):
        schema = "examples/customers.schema.json"
        for csv, status in (("customers.csv", 0), ("customers-invalid.csv", 1)):
            output = self.run_cli("validate", f"examples/{csv}", schema)
            self.assertEqual(output.returncode, status)
            self.assertEqual(json.loads(output.stdout)["valid"], status == 0)
        output = self.run_cli("inspect", "absent.csv")
        self.assertEqual(output.returncode, 2)
        self.assertEqual(output.stdout, "")
        self.assertIn("Error", output.stderr)

    def test_profile_and_math_commands(self):
        output = self.run_cli("inspect", "examples/customers.csv", "--target", "churn")
        self.assertEqual(json.loads(output.stdout)["row_count"], 4)
        output = self.run_cli("math", "1", "2", "3")
        self.assertEqual(json.loads(output.stdout)["mean"], 2)
