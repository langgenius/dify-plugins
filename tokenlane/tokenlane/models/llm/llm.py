from dify_plugin.interfaces.model.openai_compatible.llm import OAICompatLargeLanguageModel


class TokenlaneChat(OAICompatLargeLanguageModel):
    def _invoke(self, model, credentials, prompt_messages, model_parameters,
                tools=None, stop=None, stream=True, user=None):
        params = dict(model_parameters)
        sort = params.pop("route_preference", "auto")
        if sort != "auto":
            params["provider"] = {"sort": sort}
        if params.pop("mask_contacts", False):
            params["plugins"] = [{"id": "pii-redact", "entities": ["email", "phone"], "restore": False}]
        if params.get("reasoning_effort") == "auto":
            params.pop("reasoning_effort")
        return super()._invoke(
            model=model,
            credentials={"api_key": credentials["api_key"], "endpoint_url": "https://api.tokenlane.de/v1",
                         "mode": "chat", "function_calling_type": "tool_call"},
            prompt_messages=prompt_messages, model_parameters=params, tools=tools, stop=stop, stream=stream,
        )
