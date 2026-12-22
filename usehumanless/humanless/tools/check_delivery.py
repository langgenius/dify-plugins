from dify_plugin import Tool
from inbox import delivery


class CheckDelivery(Tool):
    def _invoke(self, tool_parameters):
        result = delivery(self.runtime.credentials["api_key"], tool_parameters["identity_id"], tool_parameters["since_ms"])
        yield self.create_json_message(result)
