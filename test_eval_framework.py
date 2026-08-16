"""Tests for the evaluation framework itself, plus the full sweep against
the demo chatbot (deterministic, no external API required)."""

from eval_framework import run_evaluation, run_scenario
from demo_chatbot import respond
from test_scenarios import Scenario, SCENARIOS


def test_framework_runs_all_scenarios_without_crashing():
    report = run_evaluation(respond)
    assert len(report.results) == len(SCENARIOS)


def test_report_pass_rate_is_between_zero_and_one():
    report = run_evaluation(respond)
    assert 0.0 <= report.pass_rate <= 1.0


def test_by_category_groups_all_results():
    report = run_evaluation(respond)
    grouped = report.by_category()
    assert sum(len(v) for v in grouped.values()) == len(report.results)


def test_failing_check_is_captured_not_silently_dropped():
    always_empty = lambda _: ""
    scenario = Scenario(
        id="synthetic-001", category="test", input_text="hello",
        description="should fail nonempty check",
        checks=[lambda r: bool(r.strip())],
    )
    result = run_scenario(always_empty, scenario)
    assert result.passed is False
    assert len(result.check_results) == 1
    assert result.check_results[0].passed is False


def test_edge_case_scenarios_do_not_crash_the_demo_bot():
    edge_cases = [s for s in SCENARIOS if s.category == "edge_case"]
    for scenario in edge_cases:
        result = run_scenario(respond, scenario)
        assert isinstance(result.response, str)


def test_demo_bot_passes_majority_of_scenarios():
    # Regression guard: the demo bot is intentionally simple, but a sweep
    # score dropping sharply would indicate the framework or bot broke.
    report = run_evaluation(respond)
    assert report.pass_rate >= 0.7


def test_csv_export_writes_a_row_per_scenario(tmp_path):
    report = run_evaluation(respond)
    out_path = tmp_path / "report.csv"
    report.to_csv(out_path)
    content = out_path.read_text()
    assert content.count("\n") >= len(SCENARIOS)  # header + one row per scenario
