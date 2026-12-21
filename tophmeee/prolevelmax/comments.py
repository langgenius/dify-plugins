from dify_plugin import Tool

from client import Problem, lookup


class ReadComments(Tool):
    def _invoke(self, tool_parameters):
        try:
            result, message = lookup(self.runtime.credentials.get("api_key"), "comments", tool_parameters)
        except Problem as exc:
            result, message = {"status": "error", "message": str(exc)}, str(exc)
        yield self.create_text_message(message)
        yield self.create_json_message(result)
