from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import ImportlyClient


class TranscribeTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ImportlyClient(self.runtime.credentials.get("importly_api_key", ""))
        job = client.start(
            "/transcribe",
            {
                "url": tool_parameters["url"],
                "mode": tool_parameters.get("mode") or "auto",
                "language": tool_parameters.get("language"),
                "maxCostDollars": tool_parameters.get("max_cost_dollars"),
                "wait": 60,
            },
        )
        job = client.wait_for("/transcribe/status", job, max_seconds=180)
        result = job.get("result") or {}
        if job.get("status") == "completed" and isinstance(result, dict) and result.get("text"):
            yield self.create_text_message(result["text"])
        yield self.create_json_message(job)
