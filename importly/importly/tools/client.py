import time
from typing import Any

import requests

BASE_URL = "https://api.importly.io"
REQUEST_TIMEOUT = 70  # /transcribe with wait can hold the request for up to 60s
POLL_INTERVAL = 3


class ImportlyError(Exception):
    pass


class ImportlyClient:
    def __init__(self, api_key: str):
        if not api_key:
            raise ImportlyError("Importly API key is missing.")
        self.headers = {"Authorization": f"Bearer {api_key}", "User-Agent": "importly-dify-plugin/0.0.1"}

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        try:
            response = requests.request(method, BASE_URL + path, headers=self.headers, timeout=REQUEST_TIMEOUT, **kwargs)
        except requests.RequestException as e:
            raise ImportlyError(f"Could not reach Importly: {e.__class__.__name__}") from e
        try:
            body = response.json()
        except ValueError:
            body = {}
        if response.status_code >= 400 or body.get("success") is False:
            code = body.get("code") or response.status_code
            message = body.get("error") or body.get("message") or "Request failed"
            raise ImportlyError(f"Importly error {code}: {message}")
        return body.get("data", body)

    def balance(self) -> dict[str, Any]:
        return self._request("GET", "/balance")

    def start(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", path, json={k: v for k, v in payload.items() if v not in (None, "")})

    def wait_for(self, status_path: str, job: dict[str, Any], max_seconds: int) -> dict[str, Any]:
        """Poll a job until it completes or fails, or until max_seconds pass."""
        deadline = time.monotonic() + max_seconds
        while job.get("status") not in ("completed", "failed") and time.monotonic() < deadline:
            time.sleep(POLL_INTERVAL)
            job = self._request("GET", status_path, params={"id": job["jobId"]})
        return job
