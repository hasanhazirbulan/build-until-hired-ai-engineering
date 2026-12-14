import unittest

from ai_engineering.testing import Case, close, demo_cases, run_cases


class UtilityTestingTests(unittest.TestCase):
    def test_matches_and_failures_continue(self):
        outcomes = run_cases([
            Case("mismatch", lambda: 2, 1),
            Case("approximate", lambda: 0.1 + 0.2, 0.3, close),
            Case("exact", lambda: {"x": 1}, {"x": 1}),
        ])
        self.assertEqual([result.passed for result in outcomes], [False, True, True])
        self.assertIn("Expected 1", outcomes[0].detail)

    def test_expected_unexpected_and_missing_exceptions(self):
        def invalid():
            raise ValueError("bad input")

        outcomes = run_cases([
            Case("expected", invalid, raises=ValueError),
            Case("unexpected", invalid, raises=TypeError),
            Case("missing", lambda: 42, raises=ValueError),
        ])
        self.assertEqual([result.passed for result in outcomes], [True, False, False])

    def test_comparator_error_is_reported(self):
        result, = run_cases([Case("wrong type", lambda: "text", 3.0, close)])
        self.assertFalse(result.passed)
        self.assertIn("Comparator failed", result.detail)

    def test_real_day_three_cases(self):
        self.assertTrue(all(result.passed for result in run_cases(demo_cases())))
