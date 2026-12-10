import json
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlencode
from uuid import UUID


def lookup_session_status(api_key: str, session_id: UUID) -> str | None:
    """Read one known session and return only its status."""
    if not isinstance(api_key, str) or not api_key.strip() or "\r" in api_key or "\n" in api_key:
        raise ValueError("Enter a valid Didit API key.")

    query = urlencode({"search": str(session_id), "session_kind": "all", "limit": 1})
    connection = HTTPSConnection("verification.didit.me", timeout=10)
    try:
        connection.request("GET", f"/v3/sessions/?{query}", headers={
            "Accept": "application/json",
            "x-api-key": api_key.strip(),
        })
        response = connection.getresponse()
        if response.status in (401, 403):
            raise RuntimeError("Didit denied access. Check your API key and session permissions.")
        if response.status == 429:
            raise RuntimeError("Didit rate limit reached. Try again later.")
        if response.status != 200:
            raise RuntimeError(f"Didit could not complete the session lookup (HTTP {response.status}).")
        payload = json.loads(response.read())
    except (OSError, HTTPException, ValueError):
        raise RuntimeError("Could not read a valid response from Didit.") from None
    finally:
        connection.close()

    results = payload.get("results") if isinstance(payload, dict) else None
    if not isinstance(results, list):
        raise RuntimeError("Didit returned an unexpected session response.")
    for record in results:
        if isinstance(record, dict) and record.get("session_id") == str(session_id):
            status = record.get("status")
            if not isinstance(status, str) or not status.strip():
                raise RuntimeError("Didit returned a session without a valid status.")
            return status
    return None
