"""Run all cases through a pipeline configuration and turn the answers into four numbers."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from checks import correct, refused, unsupported
from pipeline import FRIENDLY, HERE, STRICT, Config, MissingRecording, Pipeline

from raglab.corpus import load_questions

CONFIGS = {
    "main": Config(),
    "no-keyword": Config(keyword=0),
    "friendly-prompt": Config(prompt=FRIENDLY),
    "edited-prompt": Config(prompt=STRICT + " Use British spelling."),  # never recorded
}
UNANSWERABLE = 10


@dataclass
class Report:
    scores: dict[str, float] = field(default_factory=dict)
    problems: dict[str, list[str]] = field(default_factory=dict)
    missing: int = 0


def load_cases() -> list[dict]:
    labels = {q["question"]: q for q in load_questions()}
    cases = json.loads((HERE / "cases.json").read_text("utf-8"))
    answerable = [labels[c["question"]] | {"facts": c["facts"]} for c in cases]
    return answerable + load_questions("none")[:UNANSWERABLE]


def evaluate(pipeline: Pipeline, config: Config) -> Report:
    report = Report()
    results = {"retrieved": [], "correct": [], "grounded": [], "refused": []}
    for case in load_cases():
        question = case["question"]
        try:
            passages, answer = pipeline.answer(question, config)
        except MissingRecording:
            report.missing += 1
            continue
        extra = unsupported(answer, question, [p.text for p in passages])
        checks = {"grounded": not extra}
        if case["type"] == "none":
            checks["refused"] = refused(answer)
        else:
            checks["retrieved"] = any(p.covers(case) for p in passages)
            checks["correct"] = correct(answer, case["facts"])
        for name, passed in checks.items():
            results[name].append(passed)
            if not passed:
                detail = f"{sorted(extra)} in: " if name == "grounded" else ""
                text = f"{question} -> {detail}{' '.join(answer.split())}"
                report.problems.setdefault(name, []).append(text)
    if not report.missing:
        report.scores = {name: sum(r) / len(r) for name, r in results.items()}
    return report


def agreement(pipeline: Pipeline) -> tuple[int, int]:
    """How often the string rule for `correct` agrees with labels made by reading the answers."""
    labels = json.loads((HERE / "labels.json").read_text("utf-8"))
    same = [
        correct(pipeline.answer(case["question"], CONFIGS[name])[1], case["facts"])
        == (case["id"] in right)
        for name, right in labels.items()
        for case in load_cases()
        if case["type"] != "none"
    ]
    return sum(same), len(same)
