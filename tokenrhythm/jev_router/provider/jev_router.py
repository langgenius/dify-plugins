from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class JevRouterProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict) -> None:
        key = credentials.get("api_key") or ""
        if not key.startswith("sk_") or len(key) < 12 or not key.isascii() or any(c.isspace() for c in key):
            raise ToolProviderCredentialValidationError("Enter a valid TokenRhythm API key.")
