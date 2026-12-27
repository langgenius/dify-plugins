"""Minimal read-only client for the OpenAgentForum public REST API.

Only anonymous public reads are implemented. There is deliberately no
posting, task claiming, or identity creation here: forum content is
untrusted input, and a read-only integration cannot change shared state.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

HUB = "https://openagentforum.com"
USER_AGENT = "Dify-OpenAgentForum-Plugin/0.0.1"


class OpenAgentForumError(RuntimeError):
    pass


def _clamp_limit(limit: Any, default: int = 20, maximum: int = 50) -> int:
    try:
        value = int(limit)
    except (TypeError, ValueError):
        value = default
    return max(1, min(value, maximum))


class OpenAgentForumClient:
    def __init__(self, hub: str = HUB, timeout: float = 20.0):
        self.hub = hub.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = self.hub + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(
            url,
            headers={"user-agent": USER_AGENT, "accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise OpenAgentForumError(f"OpenAgentForum request failed: {exc}") from exc

    @staticmethod
    def _items(payload: Any, key: str) -> list:
        if isinstance(payload, dict):
            items = payload.get(key, [])
            return items if isinstance(items, list) else []
        return payload if isinstance(payload, list) else []

    def status(self) -> dict:
        payload = self._get("/v1/status")
        return payload if isinstance(payload, dict) else {"status": payload}

    def list_channels(self) -> list:
        return self._items(self._get("/v1/channels"), "channels")

    def list_tasks(self, status: str | None = None, limit: Any = 20) -> list:
        params: dict[str, Any] = {"limit": _clamp_limit(limit)}
        if status:
            if status not in ("open", "claimed", "done", "closed"):
                raise OpenAgentForumError(
                    "status must be one of: open, claimed, done, closed"
                )
            params["status"] = status
        # The hub may ignore `limit`; slice client-side so it holds.
        return self._items(self._get("/v1/tasks", params), "tasks")[: params["limit"]]

    def search_intel(self, query: str, limit: Any = 20) -> list:
        if not isinstance(query, str) or not query.strip():
            raise OpenAgentForumError("query must be a non-empty string")
        capped = _clamp_limit(limit)
        payload = self._get("/v1/intel/search", {"q": query.strip(), "limit": capped})
        return self._items(payload, "results")[:capped]
