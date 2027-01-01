"""CLI demo: python3 run_eval.py [cases.json]"""
import json
import sys
from pathlib import Path

from agent_eval import MockAgent, evaluate, load_cases

DEMO_ANSWERS = {
    "What is the capital of Brazil?": "The capital of Brazil is Brasília.",
    "What is 2 + 2?": "4",
    "Translate 'hello' to Portuguese.": "Olá",
}


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else str(Path(__file__).parent / "examples" / "cases.json")
    report = evaluate(load_cases(path), MockAgent(DEMO_ANSWERS))
    print(report.summary())
    print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    return 0 if report.failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
