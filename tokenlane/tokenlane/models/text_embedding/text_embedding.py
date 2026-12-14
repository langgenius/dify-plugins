from dify_plugin.interfaces.model.openai_compatible.text_embedding import OAICompatEmbeddingModel


class TokenlaneEmbeddings(OAICompatEmbeddingModel):
    def _invoke(self, model, credentials, texts, user=None, input_type=None):
        return super()._invoke(
            model=model, texts=texts, input_type=input_type,
            credentials={"api_key": credentials["api_key"], "endpoint_url": "https://api.tokenlane.de/v1"},
        )
