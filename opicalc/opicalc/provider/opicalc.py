from typing import Any
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
from api_client import fetch


class OpiCalcProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            fetch(credentials.get("api_key", ""), "/usage")
        except ValueError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
