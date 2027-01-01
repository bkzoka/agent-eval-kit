"""agent-eval-kit: evaluate an agent against question/expected-answer cases.

No API key needed. Plug in any callable ``agent(question: str) -> str``;
a local rule-based MockAgent is included so the kit runs out of the box.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class Case:
    id: str
    question: str
    expected: str
    match: str = "contains"  # "exact" | "contains" | "regex"
    case_sensitive: bool = False

    def check(self, answer: str) -> bool:
        if self.match == "regex":
            flags = 0 if self.case_sensitive else re.IGNORECASE
            return re.search(self.expected, answer, flags) is not None
        got, want = answer.strip(), self.expected.strip()
        if not self.case_sensitive:
            got, want = got.lower(), want.lower()
        if self.match == "exact":
            return got == want
        if self.match == "contains":
            return want in got
        raise ValueError(f"unknown match mode: {self.match!r}")


@dataclass
class Result:
    case: Case
    answer: str
    passed: bool
    error: str | None = None


@dataclass
class Report:
    results: list[Result] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.passed)

    @property
    def failed(self) -> int:
        return self.total - self.passed

    @property
    def score(self) -> float:
        """Score from 0.0 to 1.0 (0.0 when there are no cases)."""
        return self.passed / self.total if self.total else 0.0

    @property
    def failures(self) -> list[Result]:
        return [r for r in self.results if not r.passed]

    def summary(self) -> str:
        lines = [
            f"Score: {self.score:.0%} ({self.passed}/{self.total} passed, "
            f"{self.failed} failed)"
        ]
        for r in self.failures:
            detail = r.error or f"expected {r.case.expected!r}, got {r.answer!r}"
            lines.append(f"  FAIL [{r.case.id}] {r.case.question!r}: {detail}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "score": round(self.score, 4),
            "passed": self.passed,
            "failed": self.failed,
            "total": self.total,
            "failures": [
                {
                    "id": r.case.id,
                    "question": r.case.question,
                    "expected": r.case.expected,
                    "answer": r.answer,
                    "error": r.error,
                }
                for r in self.failures
            ],
        }


class MockAgent:
    """Tiny local rule-based agent: answers from a dict, else a fallback.

    Stands in for a real LLM agent so examples/tests need no API key.
    Replace it with any callable with the same ``(question) -> str`` shape.
    """

    def __init__(self, answers: dict[str, str] | None = None,
                 fallback: str = "I don't know."):
        self.answers = {k.lower(): v for k, v in (answers or {}).items()}
        self.fallback = fallback

    def __call__(self, question: str) -> str:
        return self.answers.get(question.strip().lower(), self.fallback)


def load_cases(path: str | Path) -> list[Case]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Case(**item) for item in data]


def evaluate(cases: list[Case], agent: Callable[[str], str]) -> Report:
    """Run every case through ``agent``; an exception counts as a failure."""
    report = Report()
    for case in cases:
        try:
            answer = agent(case.question)
            report.results.append(Result(case, answer, case.check(answer)))
        except Exception as exc:  # agent crashed: record, don't abort the run
            report.results.append(Result(case, "", False, error=f"{type(exc).__name__}: {exc}"))
    return report
