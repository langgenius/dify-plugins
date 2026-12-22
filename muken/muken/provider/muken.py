from dify_plugin import ModelProvider
from dify_plugin.entities.model import ModelType


class MukenProvider(ModelProvider):
    def validate_provider_credentials(self, credentials: dict) -> None:
        llm = self.get_model_instance(ModelType.LLM)
        # A project key can be restricted to a subset of the catalog.
        llm.validate_credentials(model="", credentials=credentials)
