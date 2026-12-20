from collections.abc import Generator
from typing import Any
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from api_client import fetch


class InteractionLookupTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        first = str(tool_parameters.get("drug1", "")).strip()
        second = str(tool_parameters.get("drug2", "")).strip()
        if not 1 <= len(first) <= 100 or not 1 <= len(second) <= 100:
            raise ValueError("Provide two drug names, each at most 100 characters.")
        yield self.create_json_message(fetch(self.runtime.credentials.get("api_key", ""), "/drugs/interactions", {"drug1": first, "drug2": second}))
