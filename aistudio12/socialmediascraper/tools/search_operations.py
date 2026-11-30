from collections.abc import Generator
from typing import Any
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from tools.common import invoke

class SearchOperationsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        result = invoke("search_operations", tool_parameters, self.runtime.credentials)
        yield self.create_json_message(result)
