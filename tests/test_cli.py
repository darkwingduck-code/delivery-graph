import json

from typer.testing import CliRunner

from delivery_graph.cli import app


runner = CliRunner()


def test_check_allows_an_approved_bounded_plan() -> None:
    result = runner.invoke(app, [
        "check",
        "--objective", "Add a tested CLI",
        "--criterion", "tests pass",
        "--planned-file", "src/delivery_graph/cli.py",
        "--estimated-tokens", "500",
        "--approved",
    ])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["allowed"] is True
    assert payload["violations"] == []


def test_check_blocks_a_plan_without_criteria_or_approval() -> None:
    result = runner.invoke(app, ["check", "--objective", "Unsafe plan"])

    assert result.exit_code == 1
    payload = json.loads(result.stdout)
    assert payload["allowed"] is False
    assert "human approval required" in payload["violations"]
    assert "acceptance criteria required" in payload["violations"]


def test_check_blocks_excessive_token_and_file_budgets() -> None:
    result = runner.invoke(app, [
        "check",
        "--objective", "Oversized plan",
        "--criterion", "tests pass",
        "--approved",
        "--estimated-tokens", "101",
        "--max-tokens", "100",
        "--planned-file", "one.py",
        "--planned-file", "two.py",
        "--max-files", "1",
    ])

    assert result.exit_code == 1
    payload = json.loads(result.stdout)
    assert payload["violations"] == [
        "estimated token budget exceeded",
        "planned file limit exceeded",
    ]
