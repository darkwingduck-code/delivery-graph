from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field, field_validator


@dataclass(frozen=True)
class Policy:
    max_estimated_tokens: int = 20_000
    max_files: int = 20
    require_approval: bool = True
    dry_run: bool = True


class DeliveryPlan(BaseModel):
    """Validated planner output accepted by the delivery workflow."""

    model_config = ConfigDict(extra="forbid")

    plan: str = Field(min_length=1)
    planned_files: list[str] = Field(default_factory=list)
    estimated_tokens: int = Field(default=0, ge=0)

    @field_validator("plan")
    @classmethod
    def plan_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("plan must not be blank")
        return value

    @field_validator("planned_files")
    @classmethod
    def planned_files_must_be_safe(cls, values: list[str]) -> list[str]:
        normalized: list[str] = []
        for value in values:
            path = value.strip().replace("\\", "/")
            if not path or path.startswith("/") or ".." in path.split("/"):
                raise ValueError("planned files must be relative repository paths")
            if path not in normalized:
                normalized.append(path)
        return normalized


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
