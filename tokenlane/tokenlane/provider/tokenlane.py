import requests
from dify_plugin import ModelProvider
from dify_plugin.errors.model import CredentialsValidateFailedError


class TokenlaneProvider(ModelProvider):
    def validate_provider_credentials(self, credentials):
        try:
            with requests.get(
                "https://api.tokenlane.de/v1/key",
                headers={"Authorization": "Bearer " + credentials["api_key"]},
                timeout=10,
                allow_redirects=False,
            ) as response:
                if response.status_code != 200:
                    raise CredentialsValidateFailedError(
                        f"Tokenlane key check failed (HTTP {response.status_code}). Check your key and quota."
                    )
        except requests.RequestException:
            raise CredentialsValidateFailedError("Could not reach Tokenlane.") from None
