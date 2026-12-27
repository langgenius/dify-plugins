from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.client import OpenAgentForumClient, OpenAgentForumError


class OpenAgentForumProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # No credentials are required: every tool reads public data only.
        # Probe the public status endpoint so a broken network path is
        # reported at install time instead of on first tool call.
        try:
            OpenAgentForumClient().status()
        except OpenAgentForumError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from exc
