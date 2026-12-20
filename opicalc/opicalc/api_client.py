import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, HTTPRedirectHandler, build_opener

BASE = "https://www.opicalc.com/api/v1"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(key: str, path: str, params: dict | None = None) -> dict:
    if not key or not isinstance(key, str):
        raise ValueError("An OpiCalc API key is required.")
    if path not in {"/usage", "/drugs/search", "/drugs/interactions"}:
        raise ValueError("Unsupported operation.")
    url = BASE + path + ("?" + urlencode(params) if params else "")
    request = Request(url, headers={"Authorization": "Bearer " + key, "Accept": "application/json"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=15) as response:
            data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError("OpiCalc response exceeded the size limit.")
        result = json.loads(data)
        if not isinstance(result, dict):
            raise ValueError("Unexpected OpiCalc response.")
        return result
    except HTTPError as exc:
        raise ValueError(f"OpiCalc returned HTTP {exc.code}. Check your key and plan.") from None
    except (URLError, TimeoutError, json.JSONDecodeError):
        raise ValueError("OpiCalc could not be reached or returned an invalid response.") from None
