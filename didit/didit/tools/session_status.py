from collections.abc import Generator
from typing import Any
from uuid import UUID

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from session_api import lookup_session_status


class DiditSessionStatus(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            session_id = UUID(str(tool_parameters.get("session_id", "")))
        except ValueError:
            raise ValueError("Enter a valid Didit session UUID.") from None

        status = lookup_session_status(self.runtime.credentials["didit_api_key"], session_id)
        if status is None:
            yield self.create_json_message({"found": False})
            return
        yield self.create_json_message({"found": True, "session_id": str(session_id), "status": status})
