from __future__ import annotations

from collections.abc import Callable
from typing import Any, Literal

from langgraph.graph import END, START, StateGraph

from .models import DeliveryState, Policy
from .policy import policy_violations


def build_graph(
    planner: Any,
    implementer: Callable[[DeliveryState], str],
    validator: Callable[[DeliveryState], bool],
    publisher: Callable[[DeliveryState], str],
    policy: Policy,
):
    def plan(state: DeliveryState) -> DeliveryState:
        try:
            result = planner.plan(state["objective"], state["acceptance_criteria"])
        except Exception as error:  # planner is an external-system boundary
            return {
                "status": "blocked",
                "audit": [*state.get("audit", []), f"planning-failed:{type(error).__name__}"],
            }
        return {
            "plan": result["plan"],
            "planned_files": result.get("planned_files", []),
            "estimated_tokens": result.get("estimated_tokens", 0),
            "status": "planned",
            "audit": [*state.get("audit", []), "plan-created"],
        }

    def gate(state: DeliveryState) -> DeliveryState:
        if state.get("status") == "blocked":
            return {"audit": state.get("audit", [])}
        violations = policy_violations(state, policy)
        if violations:
            return {"status": "blocked", "audit": [*state.get("audit", []), *violations]}
        return {"audit": [*state.get("audit", []), "policy-approved"]}

    def route_gate(state: DeliveryState) -> Literal["implement", "blocked"]:
        return "blocked" if state.get("status") == "blocked" else "implement"

    def implement(state: DeliveryState) -> DeliveryState:
        return {"patch": implementer(state), "status": "implemented"}

    def validate(state: DeliveryState) -> DeliveryState:
        passed = validator(state)
        return {"checks_passed": passed, "status": "validated" if passed else "blocked"}

    def route_validation(state: DeliveryState) -> Literal["publish", "blocked"]:
        return "publish" if state.get("checks_passed") else "blocked"

    def publish(state: DeliveryState) -> DeliveryState:
        if policy.dry_run:
            return {"status": "validated", "audit": [*state.get("audit", []), "dry-run"]}
        return {"pull_request_url": publisher(state), "status": "published"}

    builder = StateGraph(DeliveryState)
    builder.add_node("plan", plan)
    builder.add_node("gate", gate)
    builder.add_node("implement", implement)
    builder.add_node("validate", validate)
    builder.add_node("publish", publish)
    builder.add_node("blocked", lambda state: state)
    builder.add_edge(START, "plan")
    builder.add_edge("plan", "gate")
    builder.add_conditional_edges("gate", route_gate)
    builder.add_edge("implement", "validate")
    builder.add_conditional_edges("validate", route_validation)
    builder.add_edge("publish", END)
    builder.add_edge("blocked", END)
    return builder.compile()
