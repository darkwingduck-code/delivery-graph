from delivery_graph.models import Policy
from delivery_graph.workflow import build_graph


class Planner:
    def plan(self, objective, criteria):
        return {"plan": "implement safely", "planned_files": ["src/app.py"], "estimated_tokens": 500}


def test_dry_run_reaches_validated_without_publishing() -> None:
    graph = build_graph(Planner(), lambda state: "patch", lambda state: True, lambda state: "url", Policy())
    result = graph.invoke({
        "task_id": "T-1",
        "repository": "owner/repo",
        "objective": "Add a tested feature",
        "acceptance_criteria": ["tests pass"],
        "approval": "approved",
        "audit": [],
        "status": "received",
    })
    assert result["status"] == "validated"
    assert result["checks_passed"] is True
    assert "dry-run" in result["audit"]


class FailingPlanner:
    def plan(self, objective, criteria):
        raise ValueError("response contained a secret that must not reach the audit log")


def test_planning_failure_blocks_with_a_sanitized_audit_event() -> None:
    graph = build_graph(
        FailingPlanner(),
        lambda state: "patch",
        lambda state: True,
        lambda state: "url",
        Policy(),
    )

    result = graph.invoke({
        "task_id": "T-2",
        "repository": "owner/repo",
        "objective": "Add a tested feature",
        "acceptance_criteria": ["tests pass"],
        "approval": "approved",
        "audit": [],
        "status": "received",
    })

    assert result["status"] == "blocked"
    assert result["audit"] == ["planning-failed:ValueError"]
