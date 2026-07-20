from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, TypedDict


@dataclass(frozen=True)
class Policy:
    max_estimated_tokens: int = 20_000
    max_files: int = 20
    require_approval: bool = True
    dry_run: bool = True


class DeliveryState(TypedDict, total=False):
    task_id: str
    repository: str
    objective: str
    acceptance_criteria: list[str]
    estimated_tokens: int
    planned_files: list[str]
    plan: str
    approval: Literal["pending", "approved", "rejected"]
    patch: str
    checks_passed: bool
    pull_request_url: str
    status: Literal["received", "planned", "blocked", "implemented", "validated", "published"]
    audit: list[str]
