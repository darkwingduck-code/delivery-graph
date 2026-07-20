from __future__ import annotations

import json
from typing import Any


class BedrockPlanner:
    def __init__(self, model_id: str, client: Any) -> None:
        self.model_id = model_id
        self.client = client

    def plan(self, objective: str, criteria: list[str]) -> dict[str, Any]:
        response = self.client.converse(
            modelId=self.model_id,
            system=[{"text": "Return only JSON with plan, planned_files, estimated_tokens."}],
            messages=[{
                "role": "user",
                "content": [{"text": f"Objective: {objective}\nCriteria: {criteria}"}],
            }],
            inferenceConfig={"maxTokens": 2000, "temperature": 0.1},
        )
        text = response["output"]["message"]["content"][0]["text"]
        return json.loads(text)
