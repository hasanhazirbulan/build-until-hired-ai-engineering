"""CLI for reproducible offline or optional Ollama evaluations."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

from ai_engineering.prooflab.benchmark import DEFAULT_BENCHMARK, load
from ai_engineering.prooflab.gates import gate, metrics, latency_summary
from ai_engineering.prooflab.reporting import save
from ai_engineering.prooflab.runner import evaluate_cases


def main():
    parser = argparse.ArgumentParser(description="ProofLab: evaluate previous AI projects and gate releases.")
    parser.add_argument("--benchmark", type=Path, default=DEFAULT_BENCHMARK)
    parser.add_argument("--policy", type=Path, default=DEFAULT_BENCHMARK.with_name("gates.json"))
    parser.add_argument("--output", type=Path, default=Path(".prooflab"))
    parser.add_argument("--baseline", type=Path, help="Comparable previous report JSON")
    parser.add_argument("--model", help="Optional local Ollama model (no silent offline fallback)")
    parser.add_argument("--timeout", type=float, default=15, help="Per-case deadline in seconds")
    args = parser.parse_args()
    try:
        cases, digest = load(args.benchmark)
        policy_bytes = args.policy.read_bytes()
        policy = json.loads(policy_bytes)
        baseline = json.loads(args.baseline.read_text()) if args.baseline else None
        report = evaluate_cases(cases, digest, model=args.model, timeout=args.timeout)
        report["metrics"] = metrics(report["cases"])
        report["latency"] = latency_summary(report["cases"])
        report["policy_sha256"] = sha256(policy_bytes).hexdigest()
        report["gate"] = gate(report, policy, baseline)
        target = save(report, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"report": str(target / "report.json"), "gate": report["gate"],
                      "metrics": {name: v["value"] for name, v in report["metrics"].items()}}, indent=2))
    return 0 if report["gate"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
