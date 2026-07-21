import json

import pytest
from pydantic import ValidationError

from delivery_graph.adapters.bedrock import BedrockPlanner


class FakeBedrockClient:
    def __init__(self, payload: str) -> None:
        self.payload = payload
        self.request = None

    def converse(self, **kwargs):
        self.request = kwargs
        return {"output": {"message": {"content": [{"text": self.payload}]}}}


def test_bedrock_planner_returns_validated_normalized_plan() -> None:
    client = FakeBedrockClient(json.dumps({
        "plan": "  implement safely  ",
        "planned_files": ["src\\app.py", "src/app.py"],
        "estimated_tokens": 500,
    }))

    result = BedrockPlanner("model-id", client).plan("objective", ["tests pass"])

    assert result == {
        "plan": "implement safely",
        "planned_files": ["src/app.py"],
        "estimated_tokens": 500,
    }
    assert client.request["modelId"] == "model-id"


@pytest.mark.parametrize("payload", [
    {"plan": "", "planned_files": [], "estimated_tokens": 1},
    {"plan": "work", "planned_files": ["../secret"], "estimated_tokens": 1},
    {"plan": "work", "planned_files": [], "estimated_tokens": -1},
    {"plan": "work", "planned_files": [], "estimated_tokens": 1, "unexpected": True},
])
def test_bedrock_planner_rejects_unsafe_or_malformed_plans(payload) -> None:
    client = FakeBedrockClient(json.dumps(payload))

    with pytest.raises(ValidationError):
        BedrockPlanner("model-id", client).plan("objective", ["tests pass"])
