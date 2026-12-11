from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import ImportlyClient


class GetMetadataTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ImportlyClient(self.runtime.credentials.get("importly_api_key", ""))
        full = bool(tool_parameters.get("full"))
        path = "/metadata" if full else "/metadata/basic"
        job = client.start(path, {"url": tool_parameters["url"]})
        job = client.wait_for(path + "/status", job, max_seconds=90)
        yield self.create_json_message(job)
