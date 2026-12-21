from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from client import Problem, validate_key


class ProLevelMaxProvider(ToolProvider):
    def _validate_credentials(self, credentials):
        try:
            validate_key(credentials.get("api_key"))
        except Problem as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
