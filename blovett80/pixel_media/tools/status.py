from dify_plugin import Tool
from media import lookup


class Status(Tool):
    def _invoke(self, tool_parameters):
        payload = lookup(self.runtime.credentials["api_key"], tool_parameters["job_id"])
        yield self.create_json_message(payload)
