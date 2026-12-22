"""Delivery receipts for staging email tests."""
from datetime import datetime
from uuid import UUID

import requests


def delivery(key, identity_id, since_ms):
    try:
        inbox = str(UUID(str(identity_id)))
        if isinstance(since_ms, bool) or not str(since_ms).isdigit():
            raise ValueError
        since = int(since_ms)
        if not 1_000_000_000_000 <= since < 10_000_000_000_000:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError("Expected an inbox UUID and a 13-digit Unix timestamp in milliseconds.") from None
    if not key:
        raise ValueError("Configure HUMANLESS_API_KEY for this agent.")
    try:
        res = requests.get(
            f"https://api.usehumanless.com/v1/identities/{inbox}/wait",
            params={"since": since, "channel": "email", "timeout": 10},
            headers={"Authorization": f"Bearer {key}"},
            timeout=(5, 15), allow_redirects=False,
        )
    except requests.RequestException:
        raise ValueError("Could not reach Humanless.") from None
    if res.status_code == 408:
        return {"status": "timeout"}
    if res.status_code == 202:
        return {"status": "approval_pending"}
    if res.status_code != 200:
        raise ValueError(f"Humanless returned HTTP {res.status_code}.")
    try:
        msg = res.json()
        if msg["channel"] != "email":
            raise ValueError
        stamp = datetime.fromisoformat(msg["received_at"].replace("Z", "+00:00"))
        if stamp.tzinfo is None or round(stamp.timestamp() * 1000) < since:
            raise ValueError
    except (ValueError, KeyError, AttributeError, TypeError):
        raise ValueError("Invalid delivery receipt.") from None
    return {"status": "received", "received_at": stamp.isoformat()}


def call(key, method, route, **kwargs):
    try:
        res = requests.request(method, "https://api.usehumanless.com/v1" + route,
                               headers={"Authorization": f"Bearer {key}"},
                               timeout=(5, 15), allow_redirects=False, **kwargs)
    except requests.RequestException:
        raise ValueError("Could not reach Humanless.") from None
    if res.status_code not in (200, 201):
        raise ValueError(f"Humanless returned HTTP {res.status_code}.")
    return res


def create(key):
    res = call(key, "POST", "/identities", json={"channels": ["email"], "ttl_seconds": 3600})
    try:
        data = res.json()
        email = data["email"]
        if not isinstance(email, str) or "@" not in email:
            raise ValueError
        return {"identity_id": str(UUID(data["identity_id"])), "email": email,
                "expires_at": data["expires_at"]}
    except (ValueError, KeyError, TypeError, AttributeError):
        raise ValueError("Invalid inbox response.") from None
