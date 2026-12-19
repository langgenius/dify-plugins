from dify_plugin import Tool
from media import submit


class Generate(Tool):
    def _invoke(self, tool_parameters):
        payload = submit(self.runtime.credentials["api_key"], **tool_parameters)
        yield self.create_json_message(payload)
