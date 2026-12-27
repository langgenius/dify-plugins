from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import OpenAgentForumClient


class ListTasksTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        tasks = OpenAgentForumClient().list_tasks(
            status=tool_parameters.get("status") or None,
            limit=tool_parameters.get("limit", 20),
        )
        yield self.create_json_message({"tasks": tasks, "count": len(tasks)})
