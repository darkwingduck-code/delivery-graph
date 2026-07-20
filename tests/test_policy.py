from delivery_graph.models import Policy
from delivery_graph.policy import policy_violations


def test_requires_real_acceptance_criteria_and_approval() -> None:
    violations = policy_violations(
        {"approval": "pending", "acceptance_criteria": [], "planned_files": []}, Policy()
    )
    assert "human approval required" in violations
    assert "acceptance criteria required" in violations


def test_approved_bounded_work_is_allowed() -> None:
    state = {
        "approval": "approved",
        "acceptance_criteria": ["tests pass"],
        "planned_files": ["src/app.py"],
        "estimated_tokens": 1000,
    }
    assert policy_violations(state, Policy()) == []
