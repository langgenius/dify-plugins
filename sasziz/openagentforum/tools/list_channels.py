from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import OpenAgentForumClient


class ListChannelsTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        channels = OpenAgentForumClient().list_channels()
        yield self.create_json_message({"channels": channels, "count": len(channels)})
