"""Fail the build when answers get worse.

uv run python 05-rag-eval-in-ci/quality_gate.py                       check the main configuration
uv run python 05-rag-eval-in-ci/quality_gate.py --config no-keyword   check a proposed change
uv run python 05-rag-eval-in-ci/quality_gate.py --update              accept the current scores
"""

from __future__ import annotations

import argparse
import json
import sys

from evaluate import CONFIGS, Report, evaluate
from pipeline import HERE, Pipeline

BASELINE = HERE / "baseline.json"
TOLERANCE = 0.04  # one case out of 30 may flip, two may not


def verdict(report: Report, baseline: dict[str, float]) -> dict[str, str]:
    """Reasons to fail the build, by score."""
    if report.missing:
        return {"recordings": f"{report.missing} requests have no recorded answer. Run record.py."}
    return {
        name: f"{name} fell from {baseline[name]:.2f} to {score:.2f}"
        for name, score in report.scores.items()
        if score < baseline[name] - TOLERANCE
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", choices=CONFIGS, default="main")
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")

    report = evaluate(Pipeline(), CONFIGS[args.config])
    if args.update and not report.missing:
        BASELINE.write_text(json.dumps(report.scores, indent=2) + "\n", "utf-8", newline="\n")
    baseline = json.loads(BASELINE.read_text("utf-8"))
    for name, score in report.scores.items():
        print(f"  {name:<10}{baseline[name]:.2f} -> {score:.2f}")
    reasons = verdict(report, baseline)
    for name, reason in reasons.items():
        print(f"  FAIL {reason}")
        for problem in report.problems.get(name, [])[:2]:
            print(f"       {problem[:110]}")
    print("  build fails" if reasons else "  build passes")
    return 1 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
