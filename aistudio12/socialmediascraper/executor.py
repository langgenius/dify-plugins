"""Opt-in single-request transport with a conservative, process-local ledger."""
from __future__ import annotations

import hashlib
import json
import threading
import urllib.error
import urllib.request
from urllib.parse import urlsplit
from decimal import Decimal

from planner import InputError, money, preview_request

MAX_RESPONSE_BYTES = 2 * 1024 * 1024
SOCKET_TIMEOUT_SECONDS = 45


def credentials_valid(credentials):
    if credentials.get("enable_paid_requests", "disabled") != "enabled":
        return
    key = credentials.get("api_key", "")
    if not isinstance(key, str) or not 8 <= len(key) <= 2048 or any(c.isspace() for c in key):
        raise InputError("Configure the customer API key in provider secret credentials")
    if money(credentials.get("process_budget_usd", "0")) <= 0:
        raise InputError("Set a positive process budget before enabling paid requests")


def redact(value, key, depth=0):
    if depth > 50:
        return "[TRUNCATED_NESTING]"
    if isinstance(value, str):
        return value.replace(key, "[REDACTED]") if key else value
    if isinstance(value, list):
        return [redact(v, key, depth + 1) for v in value]
    if isinstance(value, dict):
        return {redact(k, key, depth + 1): redact(v, key, depth + 1) for k, v in value.items()}
    return value


class Ledger:
    def __init__(self):
        self.lock = threading.Lock()
        self.reserved = {}
        self.attempts = set()

    def reserve(self, key, idempotency_key, cost, ceiling):
        account = hashlib.sha256(key.encode()).hexdigest()
        with self.lock:
            attempt = (account, idempotency_key)
            if attempt in self.attempts:
                raise InputError("This idempotency key was already attempted in this process; no retry sent")
            spent = self.reserved.get(account, Decimal("0"))
            if spent + cost > ceiling:
                raise InputError("Conservative snapshot process budget exceeded; no request sent")
            self.attempts.add(attempt)
            self.reserved[account] = spent + cost
            return str(ceiling - spent - cost)


LEDGER = Ledger()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def send(plan, key):
    destination = urlsplit(plan["url"])
    if (destination.scheme != "https" or destination.netloc != "socialmediascraper.org"
            or destination.fragment or not destination.path.startswith("/v1/")
            or plan["method"] not in {"GET", "POST"}):
        raise InputError("Transport destination or method is outside the fixed official API boundary")
    payload = json.dumps(plan["body"]).encode() if plan["body"] is not None else None
    headers = {"x-api-key": key, "Idempotency-Key": plan["idempotency_key"],
               "Accept": "application/json", "User-Agent": "SocialMediaScraper-Dify/0.1.0"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(plan["url"], data=payload, headers=headers, method=plan["method"])
    try:
        # Only the fixed official origin from the validated catalog plan is used.
        # No redirect credential forwarding, retries or automatic pagination.
        with urllib.request.build_opener(NoRedirect).open(request, timeout=SOCKET_TIMEOUT_SECONDS) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            status = response.status
    except urllib.error.HTTPError as error:
        return {"ok": False, "http_status": error.code,
                "error": "API rejected the request or redirect; no retry. Check request status before further paid attempts.",
                "request_sent": True, "may_have_been_billed": True}
    except (urllib.error.URLError, TimeoutError, OSError):
        return {"ok": False, "error": "Network outcome unknown; no retry and budget reservation retained.",
                "request_sent": True, "may_have_been_billed": True}
    if len(raw) > MAX_RESPONSE_BYTES:
        return {"ok": False, "http_status": status, "request_sent": True,
                "may_have_been_billed": True, "error": "Response exceeds 2 MiB local limit"}
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        return {"ok": False, "http_status": status, "request_sent": True,
                "may_have_been_billed": True, "error": "API returned unsupported JSON"}
    return {"ok": True, "http_status": status, "data": redact(data, key),
            "request_sent": True, "content_is_untrusted": True}


def execute_request(credentials, operation_id, parameters_json, idempotency_key,
                    confirmed_unit_usd, confirmed_price_version, confirm_paid_request=False):
    if credentials.get("enable_paid_requests", "disabled") != "enabled" or confirm_paid_request is not True:
        raise InputError("Paid execution disabled or explicit confirmation missing; no request sent")
    credentials_valid(credentials)
    plan = preview_request(operation_id, parameters_json, idempotency_key)
    cost = money(plan["estimated_unit_usd"])
    if money(confirmed_unit_usd) != cost or confirmed_price_version != plan["price_version"]:
        raise InputError("Price/version confirmation differs from snapshot; preview and obtain approval again")
    key = credentials["api_key"]
    ceiling = money(credentials.get("process_budget_usd", "0"))
    remaining = LEDGER.reserve(key, idempotency_key, cost, ceiling)
    try:
        result = send(plan, key)
    except Exception:
        # Once reserved, never report an unexpected failure as a free/not-sent request.
        result = {"ok": False, "error": "Unexpected transport outcome; reservation retained, no automatic retry.",
                  "request_sent": True, "may_have_been_billed": True}
    result.update(idempotency_key=idempotency_key, reserved_snapshot_usd=str(cost),
                  remaining_snapshot_process_budget_usd=remaining, price_version=plan["price_version"],
                  budget_scope="Process-local per API key; resets on restart; not shared across workers or a server billing cap",
                  warning="Actual server charges can change. This catalog snapshot is not a live quote; verify current pricing separately.")
    return result
