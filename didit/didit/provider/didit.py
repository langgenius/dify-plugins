from uuid import uuid4

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from session_api import lookup_session_status


class DiditProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict) -> None:
        try:
            lookup_session_status(credentials["didit_api_key"], uuid4())
        except (KeyError, ValueError, RuntimeError) as error:
            raise ToolProviderCredentialValidationError(
                "Check that your Didit API key is valid and can read verification sessions."
            ) from error
