from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
from media import validate


class PixelMediaProvider(ToolProvider):
    def _validate_credentials(self, credentials):
        try:
            validate(credentials["api_key"])
        except Exception:
            raise ToolProviderCredentialValidationError(
                "Unable to verify key. Check provider and connectivity."
            ) from None
