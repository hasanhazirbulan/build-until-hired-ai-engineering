import json
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from ai_engineering.formless.engine import JobPosting, extract
from ai_engineering.local_model import ModelUnavailable, OllamaJSON
from examples.formless.evaluate import evaluate


TEXT = "Role: AI Engineer\nCompany: Example\nSkills: Python, SQL"
VALID = {"title": "AI Engineer", "company": "Example", "location": None,
         "employment_type": None, "experience": None, "skills": ["Python", "SQL"]}


def backend(output):
    return lambda *_: json.dumps(output)


class FormlessTests(unittest.TestCase):
    def test_baseline(self):
        self.assertEqual(extract(TEXT).posting.model_dump(), VALID)

    def test_fixture(self):
        self.assertEqual(evaluate()["exact_match"], 1)

    def test_unknown(self):
        self.assertEqual(extract("No vacancy").status, "invalid_output")

    def test_empty(self):
        with self.assertRaises(ValueError):
            extract(" ")

    def test_oversize(self):
        with self.assertRaises(ValueError):
            extract("x" * 12_001)

    def test_attempt_limit(self):
        with self.assertRaises(ValueError):
            extract(TEXT, max_attempts=4)

    def test_invalid_json(self):
        self.assertEqual(extract(TEXT, lambda *_: "oops").status, "invalid_output")

    def test_extra_field(self):
        self.assertEqual(extract(TEXT, backend({**VALID, "salary": 100})).status, "invalid_output")

    def test_required_keys(self):
        self.assertEqual(extract(TEXT, backend({"title": "AI Engineer"})).status, "invalid_output")

    def test_wrong_type(self):
        self.assertEqual(extract(TEXT, backend({**VALID, "skills": "Python"})).status, "invalid_output")

    def test_invented_scalar(self):
        report = extract(TEXT, backend({**VALID, "location": "Berlin"}))
        self.assertIn("location", report.errors[0])
        self.assertIsNone(report.posting)

    def test_invented_skill(self):
        self.assertEqual(extract(TEXT, backend({**VALID, "skills": ["Java"]})).status, "invalid_output")

    def test_duplicate_skills(self):
        self.assertEqual(extract(TEXT, backend({**VALID, "skills": ["Python", "python"]})).status, "invalid_output")

    def test_blank_scalar(self):
        with self.assertRaises(ValidationError):
            JobPosting.model_validate({**VALID, "experience": " "})

    def test_retry(self):
        calls = []
        def repair(system, data, schema):
            calls.append(data)
            return "bad" if len(calls) == 1 else json.dumps(VALID)
        report = extract(TEXT, repair)
        self.assertEqual(report.attempts, 2)
        self.assertEqual(report.status, "ok")
        self.assertTrue(calls[1]["previous_errors"])

    def test_unavailable(self):
        def failed(*_):
            raise ModelUnavailable()
        result = extract(TEXT, failed)
        self.assertEqual((result.status, result.attempts), ("model_unavailable", 1))

    def test_schema_transport(self):
        with patch("ai_engineering.local_model.urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = json.dumps(
                {"message": {"content": json.dumps(VALID)}}).encode()
            result = extract(TEXT, OllamaJSON("test-model"))
        self.assertEqual(result.status, "ok")
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(json.loads(req.data)["format"], JobPosting.model_json_schema())

    def test_no_real_model_fallback(self):
        with patch("ai_engineering.local_model.urlopen", side_effect=TimeoutError):
            self.assertEqual(extract(TEXT, OllamaJSON("missing")).status, "model_unavailable")
