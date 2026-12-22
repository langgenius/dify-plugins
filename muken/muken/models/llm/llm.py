import requests
from dify_plugin.errors.model import (
    CredentialsValidateFailedError,
    InvokeAuthorizationError,
    InvokeBadRequestError,
    InvokeError,
    InvokeRateLimitError,
    InvokeServerUnavailableError,
)
from dify_plugin.interfaces.model.openai_compatible.llm import (
    OAICompatLargeLanguageModel,
)

API = "https://api.muken.ai/v1"


def _policy_ids(credentials: dict) -> list[str]:
    raw = (credentials.get("policy_ids") or "").strip()
    if not raw:
        return []
    ids = [item.strip() for item in raw.split(",")]
    if not all(ids):
        raise ValueError("Remove empty entries from the Muken policy IDs.")
    return list(dict.fromkeys(ids))


def _api_key(credentials: dict) -> str:
    key = (credentials.get("api_key") or "").strip()
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        raise ValueError("Enter a valid Muken project API key.")
    return key


def _safe_stream(chunks):
    try:
        yield from chunks
    except (InvokeError, requests.RequestException, ValueError):
        # Upstream error events can include request data.
        raise InvokeError("Muken could not complete the response stream.") from None


class MukenLLM(OAICompatLargeLanguageModel):
    def validate_credentials(self, model: str, credentials: dict) -> None:
        try:
            key = _api_key(credentials)
            _policy_ids(credentials)
        except ValueError as exc:
            raise CredentialsValidateFailedError(str(exc)) from None

        try:
            with requests.get(
                f"{API}/models",
                headers={"Authorization": f"Bearer {key}"},
                timeout=(5, 15),
                allow_redirects=False,
            ) as response:
                if response.status_code != 200:
                    raise CredentialsValidateFailedError(
                        f"Muken model lookup failed (HTTP {response.status_code})."
                    )
                available = {entry["id"] for entry in response.json()["data"]}
        except (requests.RequestException, ValueError, KeyError, TypeError):
            raise CredentialsValidateFailedError(
                "Could not read the Muken model list."
            ) from None
        accessible = available & {entry.model for entry in self.predefined_models()}
        if not accessible or (model and model not in accessible):
            raise CredentialsValidateFailedError(
                "The key cannot access the requested Muken models."
            )

    def _invoke(
        self,
        model,
        credentials,
        prompt_messages,
        model_parameters,
        tools=None,
        stop=None,
        stream=True,
        user=None,
    ):
        if model not in {entry.model for entry in self.predefined_models()}:
            raise InvokeBadRequestError("Select a listed Muken model.")
        try:
            key = _api_key(credentials)
            policies = _policy_ids(credentials)
        except ValueError as exc:
            raise InvokeBadRequestError(str(exc)) from None

        params = model_parameters.copy()
        if not (params.get("prompt_cache_key") or "").strip():
            params.pop("prompt_cache_key", None)
        strength = params.pop("fallback_strength", None)
        if params.get("fallback_on_refusal") and strength is not None:
            params["fallback_on_refusal"] = {
                "enabled": True,
                "abliteration_strength": strength,
            }
        if policies:
            params["policy_ids"] = policies
        if stream:
            params["stream_options"] = {"include_usage": True}

        # Pass only the explicit prompt_cache_key, never Dify's end-user identifier.
        try:
            result = super()._invoke(
                model=model,
                credentials={
                    "api_key": key,
                    "endpoint_url": API,
                    "mode": "chat",
                    "function_calling_type": "tool_call",
                },
                prompt_messages=prompt_messages,
                model_parameters=params,
                tools=tools,
                stop=stop,
                stream=stream,
            )
        except InvokeError as exc:
            # The SDK appends the raw response body after the HTTP status.
            status = (
                str(exc)
                .partition(":")[0]
                .removeprefix("API request failed with status code ")
            )
            if status in {"401", "403"}:
                raise InvokeAuthorizationError(
                    "Check the Muken project key and access."
                ) from None
            if status == "429":
                raise InvokeRateLimitError("Muken rate limit reached.") from None
            if status == "503" and '"model_warming"' in str(exc):
                raise InvokeServerUnavailableError(
                    "Muken is starting the model. Try again in a few minutes."
                ) from None
            if status.isdigit() and len(status) == 3:
                raise InvokeError(f"Muken request failed (HTTP {status}).") from None
            raise InvokeError("Invalid Muken response.") from None
        except (requests.RequestException, ValueError, KeyError, TypeError, IndexError):
            raise InvokeServerUnavailableError(
                "Could not read the Muken response."
            ) from None
        return _safe_stream(result) if stream else result
