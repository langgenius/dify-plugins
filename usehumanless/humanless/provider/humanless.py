from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
from inbox import call


class HumanlessProvider(ToolProvider):
    def _validate_credentials(self, credentials):
        try:
            call(credentials["api_key"], "GET", "/identities?limit=1")
        except ValueError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
