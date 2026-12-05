import re

from dify_plugin import Tool
import requests


def run_audit(domain: str, mode: str = "shopify", api_key: str = "") -> dict:
    domain = domain.strip().lower()
    mode = mode.strip().lower()
    if len(domain) > 253 or not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", domain):
        raise ValueError("Enter a business hostname without a URL path.")
    if mode not in {"shopify", "trust", "dmarc"}:
        raise ValueError("Choose a supported record type.")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key.strip()}"
    resp = requests.post(
        "https://api.sayod111.com/v1/public/live-audit",
        json={"cached_only": True, "domain": domain, "mode": mode},
        headers=headers,
        timeout=25,
        allow_redirects=False,
    )
    if resp.status_code == 404:
        return {"ok": False, "domain": domain, "mode": mode, "error": "cached_record_not_found"}
    if resp.status_code != 200:
        raise ValueError(f"Cached lookup returned HTTP {resp.status_code}.")
    return resp.json()

class AuditDomainTool(Tool):
    def _invoke(self, tool_parameters: dict):
        data = run_audit(tool_parameters["domain"], tool_parameters.get("mode", "shopify"),
                         self.runtime.credentials.get("api_key", ""))
        yield self.create_json_message(data)
