from collections.abc import Generator
from urllib.parse import urlsplit

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from web_router.exceptions import WebRouterError
from web_router.routing.url_policy import public_only

from tools.client import REQUEST_TIMEOUT, make_router

MAX_CONTENT_LENGTH = 12_000


def _is_public_https(url: str) -> bool:
    if len(url) > 2048 or any(char.isspace() for char in url):
        return False
    try:
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.port not in (None, 443):
            return False
    except ValueError:
        return False
    return public_only(url) is None


class ExtractTool(Tool):
    def _invoke(
        self, tool_parameters: dict
    ) -> Generator[ToolInvokeMessage, None, None]:
        url = tool_parameters.get("url")
        url = url.strip() if isinstance(url, str) else ""
        if not _is_public_https(url):
            raise ValueError("Enter a public HTTPS page URL on the default port.")

        try:
            with make_router() as router:
                response = router.extract(
                    [url], provider="jina", format="markdown", timeout=REQUEST_TIMEOUT
                )
        except WebRouterError:
            raise RuntimeError(
                "Jina Reader could not retrieve the page. Try again later."
            ) from None

        if not response.documents or not response.documents[0].content.strip():
            raise RuntimeError("Jina Reader returned no readable text for this page.")

        page = response.documents[0]
        yield self.create_json_message(
            {
                "provider": response.provider,
                "url": page.url,
                "title": page.title,
                "content": page.content[:MAX_CONTENT_LENGTH],
                "truncated": len(page.content) > MAX_CONTENT_LENGTH,
            }
        )
