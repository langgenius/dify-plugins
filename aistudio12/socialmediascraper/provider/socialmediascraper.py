from typing import Any
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
from executor import credentials_valid
from planner import InputError

class SocialMediaScraperProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # Structural validation only: never incur a data charge while connecting.
        try:
            credentials_valid(credentials)
        except InputError as error:
            raise ToolProviderCredentialValidationError(str(error)) from None
