from __future__ import annotations

import json
from typing import Annotated

import typer

from .models import DeliveryState, Policy
from .policy import policy_violations

app = typer.Typer(
    name="delivery-graph",
    help="Inspect delivery policy locally before running the delivery graph.",
    no_args_is_help=True,
)


@app.command("check")
def check_policy(
    objective: Annotated[str, typer.Option(help="Short description of the intended change.")],
    criterion: Annotated[
        list[str] | None,
        typer.Option("--criterion", "-c", help="Acceptance criterion; repeat for multiple values."),
    ] = None,
    planned_file: Annotated[
        list[str] | None,
        typer.Option("--planned-file", "-f", help="Planned path; repeat for multiple values."),
    ] = None,
    estimated_tokens: Annotated[
        int, typer.Option(min=0, help="Estimated model token usage.")
    ] = 0,
    approved: Annotated[bool, typer.Option(help="Confirm that a human approved the plan.")] = False,
    max_tokens: Annotated[int, typer.Option(min=1, help="Maximum permitted token estimate.")] = 20_000,
    max_files: Annotated[int, typer.Option(min=1, help="Maximum number of planned files.")] = 20,
) -> None:
    """Evaluate the deterministic guardrails without calling AWS or GitHub."""
    state: DeliveryState = {
        "objective": objective,
        "acceptance_criteria": criterion or [],
        "planned_files": planned_file or [],
        "estimated_tokens": estimated_tokens,
        "approval": "approved" if approved else "pending",
        "status": "planned",
        "audit": [],
    }
    policy = Policy(
        max_estimated_tokens=max_tokens,
        max_files=max_files,
        require_approval=True,
        dry_run=True,
    )
    violations = policy_violations(state, policy)
    result = {
        "allowed": not violations,
        "objective": objective,
        "planned_file_count": len(state["planned_files"]),
        "estimated_tokens": estimated_tokens,
        "violations": violations,
    }
    typer.echo(json.dumps(result, indent=2))
    if violations:
        raise typer.Exit(code=1)


@app.command()
def version() -> None:
    """Print the installed package version."""
    from importlib.metadata import PackageNotFoundError, version as package_version

    try:
        current = package_version("delivery-graph")
    except PackageNotFoundError:
        current = "0.1.0+source"
    typer.echo(current)


if __name__ == "__main__":
    app()
