import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dify_plugin import Tool


class AgentLinkRecoveryTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]):
        try:
            batch = json.loads(tool_parameters["batch"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("Supply a batch as a JSON object.") from None
        if not isinstance(batch, dict) or not isinstance(batch.get("items"), list):
            raise ValueError("Supply a JSON object with an items list.")
        request = Request(
            "https://agentlink.agenttrustgate.com/v1/check-batch-recovery",
            data=json.dumps(batch, allow_nan=False).encode(),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        try:
            with urlopen(request, timeout=20) as response:
                report = json.load(response)
        except HTTPError as error:
            raise ValueError(f"AgentLink returned HTTP {error.code}. Check the batch against the public example.") from None
        except (URLError, TimeoutError, ValueError):
            raise RuntimeError("AgentLink did not return a readable recovery result.") from None
        if not isinstance(report, dict) or not all(isinstance(report.get(k), list) for k in ("skip_ids", "retry_ids", "check_ids")):
            raise RuntimeError("AgentLink returned an unexpected result.")
        yield self.create_json_message(report)
