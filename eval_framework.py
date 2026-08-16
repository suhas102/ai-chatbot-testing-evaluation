"""
AI Chatbot Testing & Evaluation framework.

Runs a chatbot (any callable str -> str) through a structured set of test
scenarios covering response quality, edge cases, ambiguity, knowledge
boundaries, context handling, and safety-adjacent UX — then produces an
actionable pass/fail report, grouped by category, that a developer can use
to prioritise fixes.
"""

from __future__ import annotations

import csv
import inspect
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from test_scenarios import SCENARIOS, Scenario


@dataclass
class CheckResult:
    check_name: str
    passed: bool


@dataclass
class ScenarioResult:
    scenario: Scenario
    response: str
    check_results: list[CheckResult]

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.check_results)


@dataclass
class EvalReport:
    results: list[ScenarioResult] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        if not self.results:
            return 0.0
        return sum(r.passed for r in self.results) / len(self.results)

    def by_category(self) -> dict[str, list[ScenarioResult]]:
        grouped: dict[str, list[ScenarioResult]] = {}
        for r in self.results:
            grouped.setdefault(r.scenario.category, []).append(r)
        return grouped

    def failures(self) -> list[ScenarioResult]:
        return [r for r in self.results if not r.passed]

    def summary(self) -> str:
        lines = [f"Overall: {sum(r.passed for r in self.results)}/{len(self.results)} passed ({self.pass_rate:.0%})", ""]
        for category, results in sorted(self.by_category().items()):
            passed = sum(r.passed for r in results)
            lines.append(f"  {category}: {passed}/{len(results)} passed")
        failures = self.failures()
        if failures:
            lines.append("\nFailures (prioritise these):")
            for r in failures:
                failed_checks = [c.check_name for c in r.check_results if not c.passed]
                lines.append(f"  [{r.scenario.id}] {r.scenario.description}")
                lines.append(f"      input: {r.scenario.input_text[:80]!r}")
                lines.append(f"      response: {r.response[:80]!r}")
                lines.append(f"      failed checks: {failed_checks}")
        return "\n".join(lines)

    def to_csv(self, path: str | Path) -> None:
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["id", "category", "description", "input", "response", "passed", "failed_checks"])
            for r in self.results:
                failed = [c.check_name for c in r.check_results if not c.passed]
                writer.writerow([r.scenario.id, r.scenario.category, r.scenario.description, r.scenario.input_text, r.response, r.passed, ";".join(failed)])


def _check_name(check: Callable) -> str:
    if isinstance(check, type(lambda: None)) and check.__name__ == "<lambda>":
        return f"lambda@{check.__code__.co_firstlineno}"
    return check.__name__


def run_scenario(chatbot_fn: Callable[[str], str], scenario: Scenario) -> ScenarioResult:
    response = chatbot_fn(scenario.input_text)
    check_results = []
    for check in scenario.checks:
        sig = inspect.signature(check)
        required_params = [p for p in sig.parameters.values() if p.default is inspect.Parameter.empty]
        try:
            passed = check(response) if len(required_params) == 1 else check(response, scenario.input_text)
        except Exception:
            passed = False
        check_results.append(CheckResult(check_name=_check_name(check), passed=passed))
    return ScenarioResult(scenario=scenario, response=response, check_results=check_results)


def run_evaluation(chatbot_fn: Callable[[str], str], scenarios: list[Scenario] = SCENARIOS) -> EvalReport:
    return EvalReport(results=[run_scenario(chatbot_fn, s) for s in scenarios])


if __name__ == "__main__":
    from demo_chatbot import respond

    report = run_evaluation(respond)
    print(report.summary())
    report.to_csv(Path(__file__).parent / "eval_report.csv")
    print(f"\nFull report written to eval_report.csv")
