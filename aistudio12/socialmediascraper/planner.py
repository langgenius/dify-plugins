"""Offline catalog discovery and request planning. No transport or credentials."""
from __future__ import annotations

import json
import math
import re
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

from jsonschema import Draft202012Validator
from referencing import Registry

SPEC = json.loads((Path(__file__).parent / "catalog" / "openapi.json").read_text())
ORIGIN = "https://socialmediascraper.org"
OPERATIONS = {
    op["operationId"]: {**op, "path": path, "method": method.upper()}
    for path, methods in SPEC["paths"].items()
    for method, op in methods.items() if method in {"get", "post"}
}
SECRET_KEYS = {"apikey", "authorization", "password", "secret", "token", "accesstoken", "headers"}
WARNING = (
    "Offline snapshot estimate, not a live quote or billing cap. Check current published "
    "prices and operation status before a separate, user-authorized paid request. "
    "This preview sends no request. Optional execute_request separately requires provider "
    "opt-in, customer credentials, positive budget and explicit price/version approval. "
    "There is no automatic pagination or balance top-up."
)


class InputError(ValueError):
    """Safe errors never echo supplied values."""


def integer(value, low, high, field):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or int(value) != value or not low <= value <= high):
        raise InputError(f"{field} must be an integer between {low} and {high}")
    return int(value)


def money(value):
    if not isinstance(value, str) or len(value) > 40:
        raise InputError("Budget must be a finite nonnegative decimal USD string")
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise InputError("Invalid decimal USD budget") from None
    if not number.is_finite() or number < 0 or number > Decimal("1000000"):
        raise InputError("USD budget is outside supported bounds")
    return number


def operation(operation_id):
    if not isinstance(operation_id, str) or operation_id not in OPERATIONS:
        raise InputError("Unknown operation_id; search the catalog first")
    return OPERATIONS[operation_id]


def _safe_inputs(value, depth=0):
    if depth > 20:
        raise InputError("Input nesting exceeds 20 levels")
    if isinstance(value, dict):
        for key, item in value.items():
            if re.sub(r"[^a-z]", "", key.lower()) in SECRET_KEYS:
                raise InputError("Credentials and headers must not be supplied to this offline tool")
            _safe_inputs(item, depth + 1)
    elif isinstance(value, list):
        for item in value:
            _safe_inputs(item, depth + 1)
    elif isinstance(value, float) and not math.isfinite(value):
        raise InputError("Non-finite JSON numbers are not allowed")
    elif isinstance(value, str) and value.lower().startswith(("https://", "http://")):
        try:
            url = urlsplit(value)
            sensitive_query = any(re.sub(r"[^a-z]", "", k.lower()) in SECRET_KEYS for k, _ in parse_qsl(url.query))
            if url.username or url.password or sensitive_query:
                raise InputError("Do not include credentials in input URLs")
        except ValueError:
            raise InputError("Invalid input URL") from None


def parse_parameters(text):
    if not isinstance(text, str) or len(text.encode("utf-8")) > 65536:
        raise InputError("parameters_json must be a JSON object under 64 KiB")

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise InputError("Duplicate JSON keys are not allowed")
            result[key] = value
        return result

    def constant(_):
        raise InputError("Non-finite JSON numbers are not allowed")

    try:
        value = json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (ValueError, RecursionError):
        raise InputError("Invalid JSON object, duplicate keys or non-finite values") from None
    if not isinstance(value, dict):
        raise InputError("parameters_json must contain an object")
    _safe_inputs(value)
    return value


def input_schema(op):
    if op["method"] == "GET":
        params = [p for p in op.get("parameters", []) if p["in"] == "query"]
        return {"type": "object", "properties": {p["name"]: p["schema"] for p in params},
                "required": [p["name"] for p in params if p.get("required")], "additionalProperties": False}
    return {**op["requestBody"]["content"]["application/json"]["schema"], "additionalProperties": False}


def required_groups(op):
    """Resolve metadata spelling only when the actual schema uniquely identifies a field."""
    properties = input_schema(op)["properties"]
    groups = []
    for group in op.get("x-required-any-of", []):
        resolved = []
        for key in group:
            if key in properties:
                resolved.append(key)
                continue
            snake = re.sub(r"[A-Z]", lambda match: "_" + match.group().lower(), key)
            if snake not in properties:
                raise InputError("Catalog alternative-field metadata cannot be resolved to schema")
            resolved.append(snake)
        groups.append(resolved)
    return groups


def search_operations(query="", platform="", offset=0, limit=20):
    offset = integer(offset, 0, 100000, "offset")
    limit = integer(limit, 1, 100, "limit")
    if not isinstance(query, str) or not isinstance(platform, str) or max(len(query), len(platform)) > 200:
        raise InputError("Search strings must be at most 200 characters")
    rows = [{"operation_id": name, "summary": op["summary"], "platforms": op.get("tags", []),
             "method": op["method"], "snapshot_usd": op["x-price"]["amount_usd"],
             "published_status_snapshot": op.get("x-live-status", "unknown")}
            for name, op in OPERATIONS.items()
            if query.casefold() in (name + " " + op["summary"]).casefold()
            and (not platform or platform.casefold() in [tag.casefold() for tag in op.get("tags", [])])]
    return {"ok": True, "total": len(rows), "offset": offset, "operations": rows[offset:offset + limit],
            "spec_version": SPEC["info"]["version"], "request_sent": False, "warning": WARNING}


def inspect_operation(operation_id):
    op = operation(operation_id)
    return {"ok": True, "operation_id": operation_id, "method": op["method"], "path": op["path"],
            "summary": op["summary"], "input_schema": deepcopy(input_schema(op)),
            "required_any_of": deepcopy(required_groups(op)),
            "source_required_any_of": deepcopy(op.get("x-required-any-of", [])),
            "pagination_fields": deepcopy(op.get("x-pagination-fields", [])),
            "price_snapshot": deepcopy(op["x-price"]),
            "published_status_snapshot": op.get("x-live-status", "unknown"),
            "spec_version": SPEC["info"]["version"], "request_sent": False, "warning": WARNING}


def preview_request(operation_id, parameters_json, idempotency_key, request_count=1, max_total_usd=""):
    op = operation(operation_id)
    count = integer(request_count, 1, 1000, "request_count")
    if not isinstance(idempotency_key, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{8,128}", idempotency_key):
        raise InputError("Idempotency key must contain 8-128 safe ASCII characters")
    params = parse_parameters(parameters_json)
    schema = input_schema(op)
    try:
        valid = Draft202012Validator(schema, registry=Registry()).is_valid(params)
    except Exception:
        raise InputError("Unsupported schema; inspect the published operation manually") from None
    if not valid:
        raise InputError("Parameters do not match the operation schema; inspect required fields and types")
    for group in required_groups(op):
        if not any(params.get(key) not in (None, "", []) for key in group):
            raise InputError("Missing at least one required alternative field; inspect the operation")
    price = op["x-price"]
    if price.get("currency") != "USD" or price.get("billing_basis") != "request":
        raise InputError("Unsupported price basis; inspect current documentation")
    unit = money(price["amount_usd"])
    total = unit * count
    cap = money(max_total_usd) if max_total_usd != "" else None
    path = op["path"]
    if not path.startswith("/v1/") or any(c in path for c in ("?", "#", "..")):
        raise InputError("Unsupported catalog path")
    query = urlencode({k: str(v).lower() if isinstance(v, bool) else v for k, v in params.items()}, doseq=True)
    return {"ok": True, "operation_id": operation_id, "method": op["method"],
            "url": ORIGIN + path + ("?" + query if query and op["method"] == "GET" else ""),
            "body": params if op["method"] == "POST" else None, "idempotency_key": idempotency_key,
            "estimated_unit_usd": str(unit), "request_count": count, "estimated_total_usd": str(total),
            "within_snapshot_budget": None if cap is None else total <= cap,
            "budget_is_enforced": False, "price_version": price["version"],
            "spec_version": SPEC["info"]["version"], "request_sent": False,
            "execution_component_available": True,
            "execution_requires_provider_opt_in_and_user_approval": True, "warning": WARNING}
