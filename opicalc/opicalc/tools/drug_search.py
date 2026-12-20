from collections.abc import Generator
from typing import Any
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from api_client import fetch


class DrugSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        query = str(tool_parameters.get("query", "")).strip()
        if not 2 <= len(query) <= 100:
            raise ValueError("Use a drug name of 2 to 100 characters.")
        yield self.create_json_message(fetch(self.runtime.credentials.get("api_key", ""), "/drugs/search", {"q": query, "limit": 10}))
