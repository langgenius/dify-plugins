"""One request per approved page. All network destinations are fixed here."""
import hashlib
import json
import re
import time
from decimal import Decimal
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ENDPOINTS = {
    "whoami": "https://prolevelmax.com/v1/whoami",
    "inspect": "https://prolevelmax.com/v1/inspect",
    "run": "https://prolevelmax.com/v1/run",
}

# Source ID, field for the public query or ID, and immutable source settings.
SOURCES = {
    ("search", "reddit"): ("procli_reddit_d", "query", {"search_type": "post", "allow_nsfw": "0", "need_format": True}),
    ("search", "youtube"): ("procli_youtube_t", "search_query", {"language_code": "en", "country_code": "us", "order_by": "this_month"}),
    ("search", "tiktok"): ("procli_tiktok_aq", "keyword", {}),
    ("comments", "reddit"): ("procli_reddit_b", "post_id", {"sort_type": "CONFIDENCE", "need_format": True}),
    ("comments", "youtube"): ("procli_youtube_z", "video_id", {"language_code": "en", "country_code": "US", "need_format": True}),
    ("comments", "tiktok"): ("procli_tiktok_dk", "aweme_id", {}),
}
IDS = {"reddit": r"[a-zA-Z0-9]{3,12}", "youtube": r"[-_a-zA-Z0-9]{11}", "tiktok": r"[0-9]{15,22}"}
CHECK = " Check run history before retrying. A partial charge is possible."


class Problem(Exception):
    """Errors safe to expose to the workflow."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(key, operation, payload=None):
    if not isinstance(key, str) or not re.fullmatch(r"[!-~]{1,512}", key):
        raise Problem("Enter a valid ProLevelMax API key in the provider credentials.")
    data = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode() if payload is not None else None
    if data and key.encode() in data:
        raise Problem("Remove credentials from the input.")
    suffix = CHECK if operation == "run" else ""
    try:
        req = Request(ENDPOINTS[operation], data=data, headers={
            "Authorization": "Bearer " + key,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "ProLevelMax-Dify/0.0.1",
        })
        with build_opener(NoRedirect()).open(req, timeout=90 if operation == "run" else 15) as response:
            raw = response.read(8_000_001)
            if response.status != 200 or len(raw) > 8_000_000:
                raise Problem("No complete synchronous response." + suffix)
        body = json.loads(raw, parse_constant=lambda _: None)
        if not isinstance(body, dict) or body.get("error") or key in json.dumps(body, ensure_ascii=False):
            raise Problem("Invalid or unsafe response from ProLevelMax." + suffix)
        return body
    except HTTPError as exc:
        exc.close()
        if exc.code in (401, 403):
            raise Problem("ProLevelMax rejected the API key. Verify its permissions." + suffix) from None
        raise Problem(f"ProLevelMax returned HTTP {exc.code}." + suffix) from None
    except Problem:
        raise
    except Exception:
        raise Problem("ProLevelMax did not return a readable response." + suffix) from None


def validate_key(key):
    account = request(key, "whoami")
    if not account.get("keyId") and not account.get("keyPrefix"):
        raise Problem("Could not confirm this ProLevelMax API key.")


def build_query(action, params):
    platform = params.get("platform")
    if not isinstance(platform, str) or (action, platform) not in SOURCES:
        raise Problem("Select Reddit, YouTube or TikTok.")
    source, field, options = SOURCES[action, platform]
    value = params.get("query" if action == "search" else "content_id")
    if not isinstance(value, str) or not value.strip() or len(value) > 200 or not value.isprintable():
        raise Problem("Enter 1 to 200 printable characters.")
    value = value.strip()
    if action == "comments":
        if not re.fullmatch(IDS[platform], value):
            raise Problem("Use a plain post or video ID for this platform, without a link or prefix.")
    elif re.search(r"://|www\.|(?:bearer|password|cookie|authorization|api[_ -]?key)\s*[:= ]", value, re.I):
        raise Problem("Use public search words without links or credentials.")
    return {"scraper": source, "input": {field: value, **options}}


def usd(obj, field):
    if not isinstance(obj, dict) or obj.get("currency") != "USD":
        return None
    x = obj.get(field)
    if type(x) not in (int, float):
        return None
    num = Decimal(str(x))
    if not num.is_finite() or num < 0 or num > 1_000_000:
        return None
    return num


def approval_code(payload, amount, issued):
    # A consistency reference, not a payment credential or a single-use token.
    scope = json.dumps([payload, str(amount.normalize()), issued], sort_keys=True)
    return f"{issued}-" + hashlib.sha256(scope.encode()).hexdigest()[:16]


def public_items(rows):
    # Exclude the API envelope, pagination tokens and non-public links.
    def safe(value, depth=0):
        if depth > 12:
            return None
        if isinstance(value, dict):
            return {k: safe(v, depth + 1) for k, v in value.items()
                    if not re.search(r"cookie|token|authorization|password|credential|secret|wallet|api_key|download", k, re.I)}
        if isinstance(value, list):
            return [safe(item, depth + 1) for item in value]
        if isinstance(value, str) and re.search(r"[?&](?:key|token|signature|x-amz-signature)=", value, re.I):
            return None
        return value

    shown = []
    size = 0
    for item in rows:
        clean = safe(item)
        size += len(json.dumps(clean).encode())
        if size > 220_000:
            break
        shown.append(clean)
    return shown


def lookup(key, action, params):
    payload = build_query(action, params)
    approved = params.get("approval") or ""
    cap = params.get("max_usd")
    if cap is None:
        cap = ""
    if not isinstance(approved, str) or not isinstance(cap, str):
        raise Problem("Enter the approval code and USD limit as text.")
    approved, cap = approved.strip(), cap.strip()
    if bool(approved) != bool(cap):
        raise Problem("Leave both approval fields blank for a preview or provide both after approval.")
    if approved:
        if not re.fullmatch(r"[0-9]{10}-[0-9a-f]{16}", approved) or not re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,6})?", cap):
            raise Problem("Use the exact preview code and a plain nonnegative USD amount with at most six decimals.")
        issued = int(approved.split("-")[0])
        if not 0 <= time.time() - issued < 600:
            raise Problem("Approval expired. Clear both approval fields and preview again.")

    info = request(key, "inspect", payload)
    quote = info.get("quote")
    amount = usd(quote, "maxCharge")
    if (info.get("scraper") != payload["scraper"] or info.get("verdict") == "not_recommended"
            or amount is None or quote.get("balanceTooLow") or quote.get("reducedByBalance")):
        raise Problem("Source, balance or USD quote unavailable. No data run started.")

    base = {"source": payload["scraper"], "max_usd": float(amount), "scope": "one page"}
    if not approved:
        ref = approval_code(payload, amount, int(time.time()))
        return {**base, "status": "preview", "approval_code": ref, "input": payload["input"]}, (
            f"Preview only. {base['source']}, one page, quoted maximum USD {amount:f}. "
            f"No data run started. Approval code valid for 10 minutes: {ref}"
        )

    if (amount > Decimal(cap) or approved != approval_code(payload, amount, issued)
            or not 0 <= time.time() - issued < 600):
        raise Problem("Request, price, time window or budget mismatch. No run started. Preview again.")

    result = request(key, "run", payload)
    rows = result.get("items")
    if not isinstance(rows, list):
        raise Problem("No completed result page." + CHECK)
    shown = public_items(rows)
    actual = usd(result.get("cost"), "amount")
    cost = f"USD {actual:f}" if actual is not None else "unavailable, check run history"
    out = {**base, "status": "completed", "cost_usd": float(actual) if actual is not None else None,
           "received": len(rows), "shown": len(shown), "items": shown}
    if isinstance(result.get("runId"), str):
        out["run_id"] = result["runId"]
    if result.get("routedFrom"):
        out["routed_from"] = result["routedFrom"]
    if result.get("capped"):
        out["source_cap"] = result["capped"]
    return out, f"Received {len(rows)} records. Included {len(shown)} in JSON. Charge: {cost}."
