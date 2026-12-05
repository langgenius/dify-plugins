"""Credential validator for Sayod 111 Radar API inside Dify."""
import requests
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class Sayod111Provider(ToolProvider):
    def _validate_credentials(self, credentials: dict) -> None:
        key = str(credentials.get("api_key") or "").strip()
        if not key:
            return
        resp = requests.get(
            "https://api.sayod111.com/v1/me",
            headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
            timeout=15,
            allow_redirects=False,
        )
        if resp.status_code != 200:
            raise ToolProviderCredentialValidationError("Credential check failed (HTTP %s)." % resp.status_code)
