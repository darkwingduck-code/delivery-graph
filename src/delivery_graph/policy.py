from .models import DeliveryState, Policy


def policy_violations(state: DeliveryState, policy: Policy) -> list[str]:
    violations: list[str] = []
    if state.get("estimated_tokens", 0) > policy.max_estimated_tokens:
        violations.append("estimated token budget exceeded")
    if len(state.get("planned_files", [])) > policy.max_files:
        violations.append("planned file limit exceeded")
    if policy.require_approval and state.get("approval") != "approved":
        violations.append("human approval required")
    if not state.get("acceptance_criteria"):
        violations.append("acceptance criteria required")
    return violations
