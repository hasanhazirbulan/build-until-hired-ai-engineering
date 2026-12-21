"""Isolated worker, timeout handling, and per-case evidence."""
from datetime import datetime, timezone
import multiprocessing as mp
import time
from uuid import uuid4

from ai_engineering.prooflab.adapters import Unavailable, evaluate
from ai_engineering.prooflab.benchmark import metric_names


def worker(pipe, model):
    try:
        while True:
            case = pipe.recv()
            if case is None:
                break
            try:
                checks, actual = evaluate(case, model)
                pipe.send(("ok", checks, actual))
            except Unavailable as exc:
                pipe.send(("unavailable", {}, {"error": str(exc)}))
            except Exception as exc:
                pipe.send(("error", {}, {"error": type(exc).__name__}))
    except (EOFError, BrokenPipeError):
        pass
    finally:
        pipe.close()


class IsolatedWorker:
    def __init__(self, model=None, target=worker):
        self.model, self.target = model, target
        self.process = self.pipe = None

    def start(self):
        ctx = mp.get_context("spawn")
        self.pipe, child = ctx.Pipe()
        self.process = ctx.Process(target=self.target, args=(child, self.model))
        self.process.start()
        child.close()

    def close(self):
        if self.process:
            if self.process.is_alive():
                try:
                    self.pipe.send(None)
                except (OSError, EOFError):
                    pass
                self.process.join(0.5)
            if self.process.is_alive():
                self.process.terminate()
                self.process.join(1)
            if self.process.is_alive():
                self.process.kill()
                self.process.join()
            self.process.close()
            self.pipe.close()
            self.process = self.pipe = None

    def call(self, case, timeout):
        if self.process is None:
            self.start()
        try:
            self.pipe.send(case)
            if self.pipe.poll(timeout):
                return self.pipe.recv()
            self.close()
            return "timeout", {}, {"error": "Case deadline exceeded"}
        except (EOFError, OSError):
            self.close()
            return "error", {}, {"error": "Worker disconnected"}


def evaluate_cases(cases, digest, *, model=None, timeout=15, executor=None):
    if not 0 < timeout <= 300:
        raise ValueError("Timeout must be in (0, 300] seconds.")
    executor = executor or IsolatedWorker(model)
    rows = []
    try:
        for case in cases:
            start = time.perf_counter()
            status, checks, actual = executor.call(case, timeout)
            names = metric_names(case)
            valid_checks = isinstance(checks, dict) and set(checks) == set(names) and all(type(v) is bool for v in checks.values())
            if status != "ok" or not valid_checks:
                checks = dict.fromkeys(names, False)
                if status == "ok" or status not in {"error", "timeout", "unavailable"}:
                    status = "error"
                    actual = {"error": "Adapter returned missing or malformed checks."}
            elif status == "ok":
                status = "passed" if all(checks.values()) else "failed"
            rows.append({"id": case.id, "suite": case.suite, "critical": case.critical,
                         "status": status, "checks": checks, "actual": actual,
                         "latency_ms": round(1000 * (time.perf_counter() - start), 3)})
    finally:
        executor.close()
    return {"report_version": "1.0", "run_id": uuid4().hex,
            "created_at": datetime.now(timezone.utc).isoformat(), "benchmark_sha256": digest,
            "backend": f"ollama:{model}" if model else "offline",
            "timeout_seconds": timeout, "cases": rows}
