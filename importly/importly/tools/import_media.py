from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import ImportlyClient


class ImportMediaTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ImportlyClient(self.runtime.credentials.get("importly_api_key", ""))
        audio_only = bool(tool_parameters.get("audio_only"))
        job = client.start(
            "/import",
            {
                "url": tool_parameters["url"],
                "includeVideo": not audio_only,
                "videoQuality": None if audio_only else tool_parameters.get("video_quality"),
                "compatibleCodecs": tool_parameters.get("compatible_codecs"),
                "maxCostDollars": tool_parameters.get("max_cost_dollars"),
            },
        )
        job = client.wait_for("/import/status", job, max_seconds=240)
        result = job.get("result") or {}
        if job.get("status") == "completed" and isinstance(result, dict) and result.get("mediaUrl"):
            yield self.create_link_message(result["mediaUrl"])
        yield self.create_json_message(job)
