from dify_plugin import Tool
from inbox import create


class CreateInbox(Tool):
    def _invoke(self, tool_parameters):
        result = create(self.runtime.credentials["api_key"])
        yield self.create_json_message(result)
