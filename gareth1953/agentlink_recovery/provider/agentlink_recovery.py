from typing import Any

from dify_plugin import ToolProvider


class AgentLinkProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """The public recovery endpoint requires no credentials."""
