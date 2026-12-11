from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.client import ImportlyClient, ImportlyError


class ImportlyProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # GET /balance is free, so checking the key costs nothing.
        try:
            ImportlyClient(credentials.get("importly_api_key", "")).balance()
        except ImportlyError as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
