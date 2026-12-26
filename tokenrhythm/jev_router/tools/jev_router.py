from dify_plugin import Tool
from jev_router import JevError, decide


class JevRouterTool(Tool):
    def _invoke(self, tool_parameters: dict):
        selected = [s.strip() for s in tool_parameters.get("tiers", "c0,c2").split(",")]
        try:
            result = decide(tool_parameters.get("task"), selected, api_key=self.runtime.credentials.get("api_key", ""))
        except JevError as exc:
            raise ValueError("JEV decision failed. Check access, balance and tiers. " + str(exc)) from None
        yield self.create_text_message(result["tier"])
        yield self.create_json_message(result)
