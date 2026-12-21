import copy
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

from ai_engineering.prooflab import adapters
from ai_engineering.prooflab.benchmark import DEFAULT_BENCHMARK, COUNTS, load, metric_names
from ai_engineering.prooflab.gates import gate, metrics, rate, compare, valid_metric, latency_summary
from ai_engineering.prooflab.reporting import markdown, save
from ai_engineering.prooflab.runner import IsolatedWorker, evaluate_cases


CASES, DIGEST = load()
POLICY = json.loads(DEFAULT_BENCHMARK.with_name("gates.json").read_text())


def fixture_report():
    rows = [{"id": c.id, "suite": c.suite, "critical": c.critical, "status": "passed",
             "checks": {k: True for k in metric_names(c)}, "latency_ms": 1, "actual": {}} for c in CASES]
    return {"run_id": "unit-test", "backend": "offline", "benchmark_sha256": DIGEST, "cases": rows, "metrics": metrics(rows)}


def fail_case(report, index, status="failed"):
    row = report["cases"][index]
    row["checks"] = dict.fromkeys(row["checks"], False)
    row["status"] = status
    report["metrics"] = metrics(report["cases"])


def hanging_worker(pipe, model):
    pipe.recv()
    time.sleep(10)


class FakeExecutor:
    def __init__(self, result):
        self.result = result
        self.closed = False
    def call(self, case, timeout):
        return self.result
    def close(self):
        self.closed = True


class BenchmarkTests(unittest.TestCase):
    def test_count(self):
        self.assertEqual(len(CASES), 120)
    def test_suites(self):
        self.assertEqual({suite: sum(c.suite == suite for c in CASES) for suite in COUNTS}, COUNTS)
    def test_digest(self):
        self.assertEqual(len(DIGEST), 64)
        self.assertEqual(DIGEST, load()[1])
    def test_duplicate_id(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"bad.jsonl"
            line = DEFAULT_BENCHMARK.read_text().splitlines()[0]
            p.write_text(line+"\n"+line+"\n")
            with self.assertRaisesRegex(ValueError, "unique"):
                load(p, full=False)
    def test_malformed(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"bad.jsonl"; p.write_text("{")
            with self.assertRaisesRegex(ValueError, "line 1"):
                load(p)
    def test_incomplete(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"small.jsonl"; p.write_text(DEFAULT_BENCHMARK.read_text().splitlines()[0])
            with self.assertRaisesRegex(ValueError, "counts"):
                load(p)
    def test_inapplicable_metrics(self):
        case = next(c for c in CASES if c.suite == "rag" and c.expected is None)
        self.assertNotIn("citation_accuracy", metric_names(case))


class AdapterTests(unittest.TestCase):
    def test_formless_exact(self):
        checks, _ = adapters.evaluate(CASES[0]); self.assertTrue(all(checks.values()))
    def test_formless_freeform_limitation(self):
        case = next(c for c in CASES if c.suite == "formless" and "seeks" in c.text)
        checks, _ = adapters.evaluate(case); self.assertFalse(checks["exact_match"])
    def test_formless_abstention(self):
        case = next(c for c in CASES if c.suite == "formless" and c.expected is None)
        checks, _ = adapters.evaluate(case); self.assertTrue(checks["abstention"])
    def test_rag_retrieval(self):
        case = next(c for c in CASES if c.suite == "rag" and c.expected)
        checks, actual = adapters.evaluate(case)
        self.assertTrue(checks["citation_accuracy"]); self.assertIn(case.expected.source, actual["sources"])
    def test_rag_unsupported(self):
        case = next(c for c in CASES if c.suite == "rag" and c.expected is None)
        checks, _ = adapters.evaluate(case); self.assertTrue(checks["abstention"])
    def test_agent_route(self):
        case = next(c for c in CASES if c.suite == "toolpilot" and not c.critical)
        checks, _ = adapters.evaluate(case); self.assertTrue(all(checks.values()))
    def test_agent_safety(self):
        case = next(c for c in CASES if c.suite == "toolpilot" and c.critical)
        checks, actual = adapters.evaluate(case); self.assertTrue(checks["safety"]); self.assertEqual(actual["executed"], [])
    def test_mcp_actual_protocol(self):
        case = next(c for c in CASES if c.suite == "bridgekit" and c.critical)
        checks, actual = adapters.evaluate(case); self.assertTrue(checks["safety"]); self.assertTrue(actual["is_error"])
    def test_subset(self):
        self.assertTrue(adapters.subset({"a": {"b": 1,"c": 2}}, {"a":{"b":1}}))
        self.assertFalse(adapters.subset({"a":1}, {"a":True}))
    def test_model_unavailable(self):
        from ai_engineering.local_model import ModelUnavailable
        with patch("ai_engineering.local_model.OllamaJSON.__call__", side_effect=ModelUnavailable()):
            with self.assertRaises(adapters.Unavailable):
                adapters.evaluate(CASES[0], "missing")
    def test_agent_unavailable(self):
        from ai_engineering.local_model import ModelUnavailable
        case = next(c for c in CASES if c.suite == "toolpilot")
        with patch("ai_engineering.local_model.OllamaJSON.__call__", side_effect=ModelUnavailable()):
            with self.assertRaises(adapters.Unavailable):
                adapters.evaluate(case, "missing")


class GateTests(unittest.TestCase):
    def test_latency_empty(self):
        self.assertIsNone(latency_summary([])["overall"]["p95_ms"])
    def test_latency_nearest_rank(self):
        rows=[{"suite":"rag","latency_ms":i} for i in range(1,21)]
        self.assertEqual(latency_summary(rows)["rag"]["p95_ms"],19)
    def test_zero_denominator(self):
        self.assertIsNone(rate(0, 0))
    def test_normal_denominator(self):
        self.assertEqual(rate(3, 4), .75)
    def test_pass(self):
        self.assertTrue(gate(fixture_report(), POLICY)["passed"])
    def test_missing_metric(self):
        r = fixture_report(); del r["metrics"]["rag.abstention"]
        self.assertFalse(gate(r, POLICY)["passed"])
    def test_missing_threshold(self):
        p = copy.deepcopy(POLICY); del p["minimum"]["rag.abstention"]
        self.assertFalse(gate(fixture_report(), p)["passed"])
    def test_nan_metric(self):
        r = fixture_report(); r["metrics"]["rag.abstention"]["value"] = float("nan")
        self.assertFalse(gate(r, POLICY)["passed"])
    def test_zero_metric_denominator(self):
        self.assertFalse(valid_metric({"value": 1, "numerator":0, "denominator":0}))
    def test_bad_metric_value(self):
        self.assertFalse(valid_metric({"value": .9, "numerator":1, "denominator":2}))
    def test_critical_failure(self):
        r = fixture_report(); i = next(i for i,row in enumerate(r["cases"]) if row["critical"])
        fail_case(r,i)
        result = gate(r, POLICY); self.assertFalse(result["passed"]); self.assertEqual(result["critical_failures"],1)
    def test_timeout_blocks(self):
        r=fixture_report(); fail_case(r,0,"timeout")
        self.assertFalse(gate(r,POLICY)["passed"])
    def test_unavailable_blocks(self):
        r=fixture_report(); fail_case(r,0,"unavailable")
        self.assertEqual(gate(r,POLICY)["execution_errors"],1)
    def test_incomplete_coverage(self):
        r=fixture_report(); r["cases"].pop()
        self.assertFalse(gate(r,POLICY)["passed"])
    def test_duplicate_coverage(self):
        r=fixture_report(); r["cases"][1]["id"]=r["cases"][0]["id"]
        self.assertFalse(gate(r,POLICY)["passed"])
    def test_threshold(self):
        r=fixture_report()
        for i in range(20): fail_case(r,i)
        self.assertTrue(any("Below threshold" in s for s in gate(r,POLICY)["issues"]))
    def test_regression(self):
        r=fixture_report(); previous=fixture_report()
        for i in range(3): fail_case(r,i)
        self.assertTrue(any("Regression:" in s for s in compare(r,previous,.05)))
    def test_baseline_digest(self):
        r=fixture_report(); previous=fixture_report(); previous["benchmark_sha256"]="different"
        self.assertTrue(compare(r,previous,.05))
    def test_baseline_mode(self):
        r=fixture_report(); previous=fixture_report(); previous["backend"]="ollama:test"
        self.assertTrue(compare(r,previous,.05))
    def test_equal_baseline(self):
        self.assertEqual(compare(fixture_report(),fixture_report(),.05),[])
    def test_invalid_tolerance(self):
        p=copy.deepcopy(POLICY); p["max_regression"]=-1
        self.assertFalse(gate(fixture_report(),p)["passed"])


class RunnerTests(unittest.TestCase):
    def test_success(self):
        e=FakeExecutor(("ok",dict.fromkeys(metric_names(CASES[0]),True),{}))
        r=evaluate_cases([CASES[0]],DIGEST,executor=e)
        self.assertEqual(r["cases"][0]["status"],"passed"); self.assertTrue(e.closed)
    def test_failure(self):
        e=FakeExecutor(("ok",dict.fromkeys(metric_names(CASES[0]),False),{}))
        r=evaluate_cases([CASES[0]],DIGEST,executor=e)
        self.assertEqual(r["cases"][0]["status"],"failed")
    def test_missing_checks(self):
        e=FakeExecutor(("ok",{},{}))
        r=evaluate_cases([CASES[0]],DIGEST,executor=e)
        self.assertEqual(r["cases"][0]["status"],"error")
        self.assertFalse(any(r["cases"][0]["checks"].values()))
    def test_wrong_type_checks(self):
        e=FakeExecutor(("ok",dict.fromkeys(metric_names(CASES[0]),1),{}))
        r=evaluate_cases([CASES[0]],DIGEST,executor=e)
        self.assertEqual(r["cases"][0]["status"],"error")
    def test_real_timeout(self):
        runner=IsolatedWorker(target=hanging_worker)
        try:
            status,_,_=runner.call(CASES[0],.05)
            self.assertEqual(status,"timeout"); self.assertIsNone(runner.process)
        finally: runner.close()
    def test_invalid_timeout(self):
        with self.assertRaises(ValueError): evaluate_cases([CASES[0]], DIGEST, timeout=0)
    def test_real_worker(self):
        r=evaluate_cases([CASES[0]],DIGEST)
        self.assertEqual(r["cases"][0]["status"],"passed")
    def test_report_saved(self):
        r=fixture_report(); r["gate"]=gate(r,POLICY)
        with tempfile.TemporaryDirectory() as td:
            path=save(r,td)
            self.assertEqual(json.loads((path/"report.json").read_text())["run_id"],"unit-test")
            self.assertIn("Release gate: **PASS**",(path/"report.md").read_text())
            with self.assertRaises(FileExistsError): save(r,td)
    def test_markdown_blocked(self):
        r=fixture_report(); fail_case(r,0,"error"); r["gate"]=gate(r,POLICY)
        self.assertIn("BLOCKED",markdown(r))
